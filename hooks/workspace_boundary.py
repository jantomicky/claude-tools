#!/usr/bin/env python3
r"""PreToolUse: deny secrets, and make the user confirm any other tool call that reaches outside the workspace.

Inside: the project root, the folder above it (unless that is the home folder, an ancestor of it, a protected or
system folder), the session cwd, `permissions.additionalDirectories`, `CLAUDE_WORKSPACE_ROOTS`, temp folders and
the Claude config folder. A protected home folder nested in a root stays outside, so a session started in the home
folder still asks for `~/Documents`.

Secrets are denied whatever the workspace is and whoever asked, because the request can come from a planted file:
SSH and GPG keys, keychains, browser, Mail and Messages data, shell history, CLI token files, and the commands that
print them.

File tools ask for every other outside path. Bash asks only for the home folder and for system data on this machine:
a path that exists, or one the call could create. Bash reads the command as the shell does, by three rules:

1. A path is a shell word: an unquoted word, or a whole quoted one. Text inside a longer string, a heredoc body or a
   pattern is data. `~` expands only unquoted at the start of a word, `$HOME` also inside double quotes. The root
   folder counts only when not quoted. `echo` and `printf` print their words; they do not open them.
2. Code the command runs here is read too: `sh -c`, `eval`, a heredoc fed to a shell or a file written by one and run
   later as shell words; `python -c`, `php -r`, `node -e` and their heredocs or files by the string literals that
   are a whole path. Command substitutions are commands.
3. What runs in a container or on another host (`docker exec`, `docker run`, `kubectl exec`, `ssh`) stays quiet,
   apart from the flags that name local paths. Redirections are always local.

Relative paths resolve against the folder the last `cd` moved to, and a variable assigned earlier or by a `for` list
stands for its value at the start of a word. A binary called by absolute path stays quiet. Bash also asks for
commands that leave the workspace without naming a path: root, other apps, global installs.

The hook never answers "allow": an inside path falls through to the normal permission flow.
"""
import json
import os
import re
import sys
import tempfile

HOME = os.path.realpath(os.path.expanduser("~"))
CONFIG = os.path.realpath(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(HOME, ".claude"))
PROTECTED = tuple(
    os.path.realpath(os.path.join(HOME, name))
    for name in (".ssh", ".gnupg", ".aws", ".kube", ".docker", ".config", ".netrc",
                 "Library", "Documents", "Downloads", "Desktop")
)
SYSTEM = ("/etc", "/var", "/private", "/Library", "/System", "/Volumes", "/Users", "/home", "/root", "/mnt",
          "/media", "/boot")
SECRET_PATHS = re.compile(
    "(?:"
    + re.escape(HOME)
    + "/(?:"
    + "|".join((
        r"\.ssh(?!/(?:config|known_hosts|authorized_keys)\b|/[\w.@-]+\.pub\b)\b",
        r"\.gnupg\b",
        r"Library/(?:Keychains|Mail|Messages|Safari|Cookies|Containers/com\.apple\.(?:mail|Safari|MobileSMS))\b",
        r"Library/Application Support/(?:Google/Chrome|Chromium|BraveSoftware|Microsoft Edge|Arc|Vivaldi|Firefox"
        r"|com\.operasoftware)",
        r"\.mozilla\b|\.config/(?:google-chrome|chromium|BraveSoftware|microsoft-edge)\b",
        r"\.[\w-]*history\b|\.histfile\b|\.zsh_sessions\b|\.local/share/fish/fish_history\b",
        r"\.aws/(?:credentials|sso)\b|\.netrc\b|\.npmrc\b|\.pypirc\b|\.git-credentials\b",
        r"\.docker/config\.json\b|\.kube/config\b|\.azure\b|\.terraform\.d/credentials",
        r"\.config/(?:gh/hosts\.yml|gcloud|composer/auth\.json)\b|\.composer/auth\.json\b",
    ))
    + ")|"
    + re.escape(CONFIG)
    + r"/\.credentials\.json\b|(?<![\w.-])/Library/Keychains\b)[^\s'\"]*"
)
PATH_KEYS = ("file_path", "notebook_path", "path")
GLOB_CHARS = re.compile(r"[*?\[{]")
TILDE_PATH = re.compile(r"(?<![\w/.~$-])~(?=/)")
COMMAND_START = r"(?:^|[;&|(`\n]|\$\()\s*(?:\w+=\S*\s+)*"
WORD_END = " \t\n;&|()<>"
REDIRECT = re.compile(r"\d*(?:<<<|<<-?|&>>?|>>|>&|<&|>\||<>|[<>])")
OPERATOR = re.compile(r";;&?|;&|&&|\|\||\|&|[;&|()]")
VARIABLE = re.compile(r"\$\{(\w+)[^}]*\}|\$(\w+)")
ASSIGNMENT = re.compile(r"(\w+)=(.*)", re.DOTALL)
PIECES = re.compile(r"[=:,]")
SUBSTITUTION = "$(…)"
CODE_LITERAL = re.compile(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"")
WHOLE_PATH = re.compile(r"(?:~|\.\.?)?(?:/[\w.@%+-]+)+/?")
KEYWORDS = {"!", "{", "}", "do", "done", "then", "else", "elif", "fi", "if", "while", "until", "time"}
WRAPPERS = {"env", "exec", "command", "nohup", "nice", "xargs"}
TEXT_COMMANDS = {"echo", "printf"}
SHELLS = {"sh", "bash", "zsh", "dash", "ksh"}
INTERPRETERS = {"python": "c", "php": "r", "node": "ep", "perl": "eE", "ruby": "e"}
REMOTE = {name: {"exec", "run"} for name in ("docker", "podman", "nerdctl", "docker-compose", "podman-compose")}
REMOTE.update(kubectl={"exec"}, ssh=set())
LOCAL_FLAGS = {"-v", "--volume", "--mount", "--env-file", "--cidfile", "-i", "-F"}
MAX_DEPTH = 8


def commands(*labelled):
    return tuple((label, re.compile(COMMAND_START + "(?:" + pattern + ")")) for label, pattern in labelled)


SECRET_COMMANDS = commands(
    ("keychain (security)", r"security\s+\w"),
    ("CLI token", r"gh\s+auth\s+token\b|gcloud\s+auth\s+print-[\w-]*token\b|aws\s+configure\s+export-credentials\b"),
)
OUTSIDE_COMMANDS = commands(
    ("root (sudo)", r"sudo\b"),
    ("another app", r"(?:osascript|automator)\b|shortcuts\s+run\b"),
    (
        "global install",
        r"(?:npm|pnpm|bun)\b[^;&|]*\s(?:-g|--global)\b|(?:yarn|composer)\s+global\b"
        r"|brew\s+(?:install|uninstall|reinstall|upgrade|tap|link)\b|(?:pipx|cargo|gem|go)\s+install\b"
        r"|uv\s+tool\s+install\b|pip3?\s+install\b[^;&|]*\s--user\b",
    ),
)
MAX_REPORTED = 3


def resolve(path, cwd):
    return os.path.realpath(os.path.join(cwd, os.path.expanduser(path.replace("${HOME}", HOME).replace("$HOME", HOME))))


def within(path, root):
    return path == root or path.startswith(root.rstrip("/") + "/")


def added_directories(project):
    found = []
    for settings in (
        os.path.join(CONFIG, "settings.json"),
        os.path.join(project, ".claude", "settings.json"),
        os.path.join(project, ".claude", "settings.local.json"),
    ):
        try:
            directories = json.load(open(settings))["permissions"]["additionalDirectories"]
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if isinstance(directories, list):
            found += [directory for directory in directories if isinstance(directory, str)]
    return found + [root for root in os.environ.get("CLAUDE_WORKSPACE_ROOTS", "").split(os.pathsep) if root]


def workspace_roots(cwd):
    """Project root, session cwd, the project's parent folder and the folders the user added, in that order."""
    project = resolve(os.environ.get("CLAUDE_PROJECT_DIR") or cwd, cwd)
    roots = [project, resolve(cwd, cwd)]
    parent = os.path.dirname(project)
    if not (
        within(HOME, parent)
        or any(within(parent, folder) for folder in PROTECTED)
        or parent in {os.path.realpath(folder) for folder in SYSTEM}
    ):
        roots.append(parent)
    roots += [resolve(root, project) for root in added_directories(project)]
    return list(dict.fromkeys(roots))


def always_inside():
    temp = {os.path.realpath(path) for path in ("/tmp", "/var/tmp", tempfile.gettempdir())}
    return [CONFIG, *sorted(temp)]


def inside(path, roots):
    return any(
        within(path, root)
        and not any(folder != root and within(folder, root) and within(path, folder) for folder in PROTECTED)
        for root in roots
    )


def is_program(path):
    return os.path.isfile(path) and os.access(path, os.X_OK) and not any(within(path, f) for f in PROTECTED)


def on_this_machine(path):
    parent = os.path.dirname(path)
    return os.path.lexists(path) or (os.path.isdir(parent) and os.access(parent, os.W_OK))


def bash_outside(path):
    if is_program(path):
        return False
    if path == "/" or within(path, HOME):
        return True
    return any(within(path, os.path.realpath(folder)) for folder in SYSTEM) and on_this_machine(path)


def file_tool_paths(tool_name, tool_input, cwd):
    paths = [resolve(tool_input[key], cwd) for key in PATH_KEYS if isinstance(tool_input.get(key), str)]
    pattern = tool_input.get("pattern" if tool_name == "Glob" else "glob")
    if isinstance(pattern, str):
        base = resolve(tool_input["path"], cwd) if isinstance(tool_input.get("path"), str) else cwd
        static = GLOB_CHARS.split(pattern, maxsplit=1)[0]
        if static:
            paths.append(resolve(static, base))
    return paths


class Word:
    """A shell word: its text with quotes removed, a leading `$NAME` kept for later substitution, and the command
    substitutions it contains. literal: the whole word came from quotes, with nothing expanded."""

    def __init__(self, text, literal, lead, subs):
        self.text, self.literal, self.lead, self.subs = text, literal, lead, subs


def end_of_backtick(s, i):
    while i < len(s) and s[i] != "`":
        i += 2 if s[i] == "\\" else 1
    return min(i + 1, len(s))


def end_of_double(s, i):
    while i < len(s):
        if s[i] == "\\":
            i += 2
        elif s[i] == '"':
            return i + 1
        elif s.startswith("$(", i):
            i = end_of_sub(s, i + 2) + 1
        else:
            i = end_of_backtick(s, i + 1) if s[i] == "`" else i + 1
    return len(s)


def end_of_sub(s, i):
    """Index of the `)` closing the `(` whose body starts at i, or the end of s."""
    depth = 1
    while i < len(s):
        char = s[i]
        if char == "\\":
            i += 2
            continue
        if char == "'":
            i = s.find("'", i + 1)
            if i < 0:
                return len(s)
        elif char == '"':
            i = end_of_double(s, i + 1) - 1
        elif char == "`":
            i = end_of_backtick(s, i + 1) - 1
        depth += (char == "(") - (char == ")")
        if depth == 0:
            return i
        i += 1
    return len(s)


def read_word(s, i):
    text, subs, state = [], [], {"quoted": False, "expanded": False, "lead": None}

    def expansion(i):
        state["expanded"] = True
        if s[i] == "`":
            end = end_of_backtick(s, i + 1)
            subs.append(s[i + 1:end - 1])
            text.append(SUBSTITUTION)
            return end
        if s.startswith("$(", i):
            end = end_of_sub(s, i + 2)
            if not s.startswith("$((", i):
                subs.append(s[i + 2:end])
            text.append(SUBSTITUTION)
            return end + 1
        ref = VARIABLE.match(s, i)
        if not ref:
            text.append("$")
            return i + 1
        name = ref.group(1) or ref.group(2)
        if name == "HOME":
            text.append(HOME)
        elif not text:
            state["lead"] = (name, ref.group(0))
            text.append("\0")
        else:
            text.append(ref.group(0))
        return ref.end()

    while i < len(s):
        char = s[i]
        if char in WORD_END:
            if char not in "<>" or not s.startswith("(", i + 1):
                break
            end = end_of_sub(s, i + 2)
            subs.append(s[i + 2:end])
            text.append(SUBSTITUTION)
            state["expanded"], i = True, end + 1
        elif char == "\\":
            text.append("" if s[i + 1:i + 2] == "\n" else s[i + 1:i + 2])
            state["expanded"], i = True, i + 2
        elif char == "'":
            end = s.find("'", i + 1)
            end = len(s) if end < 0 else end
            text.append(s[i + 1:end])
            state["quoted"], i = True, end + 1
        elif char == '"':
            state["quoted"], i = True, i + 1
            while i < len(s) and s[i] != '"':
                if s[i] == "\\":
                    pair = s[i:i + 2]
                    text.append(pair[1:] if pair[1:] in ("$", "`", '"', "\\", "\n") else pair)
                    i += 2
                elif s[i] in "$`":
                    i = expansion(i)
                else:
                    text.append(s[i])
                    i += 1
            i += 1
        elif char in "$`":
            i = expansion(i)
        elif char == "~" and not text and (i + 1 == len(s) or s[i + 1] == "/" or s[i + 1] in WORD_END):
            text.append(HOME)
            state["expanded"], i = True, i + 1
        else:
            text.append(char)
            state["expanded"], i = True, i + 1
    literal = state["quoted"] and not state["expanded"]
    return Word("".join(text), literal, state["lead"], subs), min(i, len(s))


def read_heredoc(s, i, tag, heredoc):
    lines = []
    while i < len(s):
        end = s.find("\n", i)
        end = len(s) if end < 0 else end
        line, i = s[i:end], end + 1
        if line.strip() == tag:
            break
        lines.append(line)
    heredoc["body"] = "\n".join(lines)
    return min(i, len(s))


def lex(s):
    """Tokens of a command: ("word", Word), ("op", text), ("redirect", text) and ("heredoc", {"body": text})."""
    tokens, pending, i = [], [], 0
    while i < len(s):
        char = s[i]
        redirect = REDIRECT.match(s, i)
        if char == "\n":
            tokens.append(("op", "\n"))
            i += 1
            for tag, heredoc in pending:
                i = read_heredoc(s, i, tag, heredoc)
            pending = []
        elif char in " \t" or s.startswith("\\\n", i):
            i += 1 + (char == "\\")
        elif char == "#":
            end = s.find("\n", i)
            i = len(s) if end < 0 else end
        elif redirect and not s.startswith(("<(", ">("), i):
            i = redirect.end()
            if redirect.group(0).lstrip("0123456789") in ("<<", "<<-"):
                while i < len(s) and s[i] in " \t":
                    i += 1
                tag, i = read_word(s, i)
                heredoc = {"body": ""}
                pending.append((tag.text, heredoc))
                tokens.append(("heredoc", heredoc))
            else:
                tokens.append(("redirect", redirect.group(0)))
        elif char in ";&|()":
            operator = OPERATOR.match(s, i).group(0)
            tokens.append(("op", operator))
            i += len(operator)
        else:
            word, i = read_word(s, i)
            tokens.append(("word", word))
    return tokens


def code_flag(words, letters):
    """The word after the first flag that ends in one of letters (`-c`, `-ne`), or None."""
    for flag, code in zip(words, words[1:]):
        if re.fullmatch(r"-[a-zA-Z]*[%s]" % letters, flag.text):
            return code
    return None


class BashScan:
    """Paths a Bash command reaches on this machine, read by the rules in the module docstring."""

    def __init__(self, cwd):
        self.cwd, self.variables, self.files, self.paths = cwd, {}, {}, []

    def expand(self, word):
        if not word.lead:
            return [word.text]
        name, written = word.lead
        return [word.text.replace("\0", value) for value in self.variables.get(name, [written])]

    def add(self, text, literal=False):
        for piece in PIECES.split(text):
            piece = GLOB_CHARS.split(piece, maxsplit=1)[0]
            if piece == "/":
                if not literal:
                    self.paths.append("/")
            elif "/" in piece or piece == "..":
                self.paths.append(os.path.realpath(os.path.join(self.cwd, piece)))

    def check(self, *words):
        for word in words:
            for text in self.expand(word):
                self.add(text, word.literal)

    def code(self, text):
        for literal in CODE_LITERAL.finditer(text):
            value = literal.group(1) if literal.group(1) is not None else literal.group(2)
            if WHOLE_PATH.fullmatch(value):
                self.paths.append(resolve(value, self.cwd))

    def run_file(self, word, as_shell, depth):
        for text in self.expand(word):
            body = self.files.get(resolve(text, self.cwd))
            if body is not None:
                self.shell(body, depth + 1) if as_shell else self.code(body)

    def shell(self, text, depth=0):
        if depth > MAX_DEPTH:
            return
        command = []
        for token in lex(text) + [("op", "\n")]:
            if token[0] != "op":
                command.append(token)
            elif command:
                self.simple(command, depth)
                command = []

    def simple(self, tokens, depth):
        words, targets, heredocs, redirect = [], [], [], None
        for kind, value in tokens:
            if kind == "redirect":
                redirect = value
            elif kind == "heredoc":
                heredocs.append(value["body"])
            elif redirect:
                (targets if redirect != "<<<" else []).append(value)
                redirect = None
            else:
                words.append(value)
        cwd = self.cwd
        for word in words + targets:
            for sub in word.subs:
                self.shell(sub, depth + 1)
        self.cwd = cwd
        self.check(*targets)
        while words and (ASSIGNMENT.fullmatch(words[0].text) or words[0].text in KEYWORDS):
            assignment = ASSIGNMENT.fullmatch(words.pop(0).text)
            if assignment:
                self.variables[assignment.group(1)] = [assignment.group(2)]
                self.add(assignment.group(2))
        while words and os.path.basename(words[0].text) in WRAPPERS:
            words.pop(0)
            while words and (words[0].text.startswith("-") or ASSIGNMENT.fullmatch(words[0].text)):
                words.pop(0)
        if not words:
            return
        name, args = os.path.basename(words[0].text), words[1:]
        if name == "for" and len(args) > 1 and args[1].text == "in":
            self.variables[args[0].text] = [text for word in args[2:] for text in self.expand(word)]
            return
        if name in ("cat", "tee") and heredocs:
            files = targets + [word for word in args if name == "tee" and not word.text.startswith("-")]
            for word in files:
                for text in self.expand(word):
                    self.files[resolve(text, self.cwd)] = heredocs[-1]
        self.run_file(words[0], True, depth)
        if name in TEXT_COMMANDS:
            return
        if name == "eval":
            self.shell(" ".join(text for word in args for text in self.expand(word)), depth + 1)
            return
        if name in REMOTE:
            verbs = REMOTE[name]
            split = next((index for index, word in enumerate(args) if word.text in verbs), len(args) if verbs else 0)
            self.check(words[0], *args[:split])
            remote = args[split:]
            self.check(*(value for flag, value in zip(remote, remote[1:]) if flag.text in LOCAL_FLAGS))
            for word in remote:
                flag, _, value = word.text.partition("=")
                if value and flag in LOCAL_FLAGS:
                    self.add(value)
            return
        interpreter = re.sub(r"[\d.]+$", "", name)
        if name in SHELLS or interpreter in INTERPRETERS:
            as_shell = name in SHELLS
            code = code_flag(args, "c" if as_shell else INTERPRETERS[interpreter])
            if code:
                self.shell(code.text, depth + 1) if as_shell else self.code(code.text)
            else:
                script = next((word for word in args if not word.text.startswith("-")), None)
                if script:
                    self.run_file(script, as_shell, depth)
                for body in heredocs:
                    self.shell(body, depth + 1) if as_shell else self.code(body)
            self.check(*(word for word in words if word is not code))
            return
        self.check(*words)
        if name == "cd":
            texts = self.expand(args[0]) if args else [HOME]
            if len(texts) == 1 and "$" not in texts[0] and texts[0] != "-":
                self.cwd = resolve(texts[0], self.cwd)


def bash_paths(command, cwd):
    scan = BashScan(cwd)
    scan.shell(command)
    return scan.paths


def classify(payload):
    """Return (secrets, outside): what the call must never touch, and what the user has to confirm."""
    tool_input = payload.get("tool_input") or {}
    cwd = payload.get("cwd") or os.getcwd()
    roots = workspace_roots(cwd) + always_inside()
    if payload.get("tool_name") == "Bash":
        command = str(tool_input.get("command") or "")
        paths = bash_paths(command, cwd)
        text = TILDE_PATH.sub(HOME, command.replace("${HOME}", HOME).replace("$HOME", HOME)).replace("\\ ", " ")
        secrets = [label for label, pattern in SECRET_COMMANDS if pattern.search(command)]
        secrets += [match.group(0) for match in SECRET_PATHS.finditer(text)]
        outside = [label for label, pattern in OUTSIDE_COMMANDS if pattern.search(command)]
        outside += [path for path in paths if bash_outside(path) and not inside(path, roots)]
    else:
        paths = file_tool_paths(payload.get("tool_name"), tool_input, cwd)
        secrets = []
        outside = [path for path in paths if not inside(path, roots)]
    secrets += [path for path in paths if SECRET_PATHS.match(path)]
    return list(dict.fromkeys(secrets)), list(dict.fromkeys(outside))


def listing(found):
    extra = f" and {len(found) - MAX_REPORTED} more" if len(found) > MAX_REPORTED else ""
    return ", ".join(found[:MAX_REPORTED]) + extra


def main():
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(payload, dict):
        return 0
    secrets, outside = classify(payload)
    tool = payload.get("tool_name")
    if secrets:
        decision = "deny"
        reason = (
            f"workspace-boundary: {tool} touches a secret: {listing(secrets)}. Keys, keychains, browser, Mail and "
            "Messages data, shell history and CLI tokens are blocked for every request, an explicit one included. "
            "Do not try another route. If the user needs it, they run the command themselves."
        )
    elif outside:
        decision = "ask"
        reason = (
            f"workspace-boundary: {tool} reaches outside the workspace: {listing(outside)}. "
            "Approve only if you asked for this."
        )
    else:
        return 0
    json.dump(
        {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": decision,
                "permissionDecisionReason": reason,
            }
        },
        sys.stdout,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

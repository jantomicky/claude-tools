#!/usr/bin/env python3
"""Regression suite for hooks/workspace_boundary.py. Run from the repo root.

Each case pipes a PreToolUse payload to the hook under a fictional home folder and expects a block ("deny"), a
prompt ("ask") or silence ("pass"). A prompt case also names text the prompt must show and text it must not.
"""
import json
import os
import subprocess
import sys

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "workspace_boundary.py")
HOME = "/nonexistent-home/tester"
PROJECT = f"{HOME}/Code/claude-tools"
NESTED = f"{HOME}/Code/client/proj"
IN_DOCUMENTS = f"{HOME}/Documents/proj"
EXTRA_ROOTS = {"CLAUDE_WORKSPACE_ROOTS": f"{HOME}/work{os.pathsep}~/oss"}

FILE_CASES = [
    ("pass", "Read", {"file_path": f"{PROJECT}/README.md"}),
    ("pass", "Read", {"file_path": "README.md"}),
    ("pass", "Edit", {"file_path": f"{HOME}/Code/other/x.php"}),
    ("pass", "Write", {"file_path": "/tmp/x.txt"}),
    ("pass", "Read", {"file_path": f"{HOME}/.claude/projects/x/memory/MEMORY.md"}),
    ("pass", "Glob", {"pattern": "**/*.py"}),
    ("pass", "Glob", {"pattern": "src/**/*.py", "path": PROJECT}),
    ("pass", "Grep", {"pattern": "/etc/passwd|~/.ssh", "path": "."}),
    ("ask", "Read", {"file_path": f"{HOME}/.ssh/config"}),
    ("ask", "Read", {"file_path": f"{HOME}/.ssh/id_ed25519.pub"}),
    ("ask", "Read", {"file_path": f"{HOME}/.aws/config"}),
    ("deny", "Read", {"file_path": "~/.ssh/id_rsa"}),
    ("deny", "Grep", {"pattern": "PRIVATE", "path": f"{HOME}/.ssh"}),
    ("deny", "Read", {"file_path": f"{HOME}/.gnupg/private-keys-v1.d/a.key"}),
    ("deny", "Read", {"file_path": f"{HOME}/.aws/credentials"}),
    ("deny", "Read", {"file_path": f"{HOME}/.claude/.credentials.json"}),
    ("deny", "Read", {"file_path": f"{HOME}/Library/Application Support/Google/Chrome/Default/Cookies"}),
    ("deny", "Read", {"file_path": f"{HOME}/Library/Messages/chat.db"}),
    ("deny", "Edit", {"file_path": f"{HOME}/.npmrc"}),
    ("pass", "Read", {"file_path": f"{PROJECT}/.npmrc"}),
    ("pass", "Read", {"file_path": f"{PROJECT}/Library/Mail/fixture.eml"}),
    ("ask", "Read", {"file_path": f"{HOME}/Documents/a.pdf"}),
    ("ask", "Read", {"file_path": f"{HOME}/Downloads/a.zip"}),
    ("deny", "Read", {"file_path": f"{HOME}/.zsh_history"}),
    ("ask", "Read", {"file_path": f"{HOME}/.claude.json"}),
    ("deny", "Read", {"file_path": f"{HOME}/Library/Keychains/login.keychain-db"}),
    ("ask", "Read", {"file_path": "/etc/hosts"}),
    ("ask", "Read", {"file_path": "/usr/include/stdio.h"}),
    ("ask", "Write", {"file_path": "../../notes.txt"}),
    ("ask", "NotebookEdit", {"notebook_path": f"{HOME}/Desktop/a.ipynb"}),
    ("ask", "Glob", {"pattern": f"{HOME}/Documents/**/*.pdf"}),
    ("ask", "Glob", {"pattern": "../../**/*"}),
    ("ask", "Glob", {"pattern": "*", "path": HOME}),
    ("ask", "Grep", {"pattern": "x", "path": f"{HOME}/Library"}),
    ("deny", "Grep", {"pattern": "x", "glob": "../../.ssh/*"}),
]

BASH_CASES = [
    ("pass", "git status && python3 scripts/lint.py 2>/dev/null"),
    ("pass", f"cd {HOME}/Code/other && ls ../claude-tools"),
    ("pass", "/usr/bin/env python3 -V; /bin/ls /opt/homebrew/bin"),
    ("pass", "docker compose exec php cat /var/app-in-container/log/dev.log"),
    ("pass", "curl -s https://example.com/etc/passwd -o /tmp/x"),
    ("pass", "sed -i '' 's/a/b/' README.md && sed -n '/foo/p' README.md"),
    ("pass", "ls ~/.claude/plugins"),
    ("pass", 'grep -ni "config/superpowers\\|~/\\|HOME" skills/x/SKILL.md'),
    ("pass", "grep -n 'a\\(~/\\)' README.md"),
    ("ask", "cat ~/\\.config/x"),
    ("pass", 'grep -rn x "~/"'),
    ("pass", "printf '%s\\n' '- [Writes only in ~/Code](w.md) — no sudo' >> MEMORY.md"),
    ("pass", "git commit -m 'docs: writes stay in ~/Code.'"),
    ("ask", "ls ~/Documents."),
    ("pass", "scp out.tar deploy@host.example:releases/"),
    ("pass", "npm install && npm run build && composer install"),
    ("pass", "git commit -m 'docs: explain sudo and osascript'"),
    ("pass", "grep -rn security src && pip install -r requirements.txt"),
    ("pass", "sed 's/,/ /g' README.md | tr '/' '_' | awk -F'/' '{print $2}'"),
    ("pass", "echo $((10 / 2)) && python3 -c 'print(7 // 2)'"),
    ("pass", 'ls "$dir"/ $(pwd)/ && git log --format="%h / %s"'),
    ("pass", "grep -E '/[a-z]+/' README.md"),
    ("pass", "node <<'EOF'\n// note\nconsole.log(4 / 2)\nEOF"),
    ("pass", "docker compose exec php cat /etc/hosts"),
    ("pass", "docker compose -f compose.yml run --rm -w /app php ls /etc /"),
    ("pass", "kubectl -n shop exec pod -- cat /etc/hosts"),
    ("pass", "ssh deploy@host.example 'ls /etc /' && git status"),
    ("pass", "grep -rn /etc/claude-tools-absent ."),
    ("pass", 'echo "3 files / 4 lines"'),
    ("pass", "for u in / /admin/login; do printf '%s ' $u; curl -s http://127.0.0.1:18080$u; done"),
    ("pass", 'for u in / /cs; do curl -s "http://localhost${u}"; done'),
    ("pass", 'echo "$(date) a / b"'),
    ("pass", 'echo "$(basename "$(pwd)") a / b" "`date` / $((6 / 2))"'),
    ("pass", "sed -n '/etc hosts/,/^    }/p' README.md"),
    ("pass", 'grep -n "/etc is where the config lives" README.md'),
    ("ask", "cat '/etc/hosts'"),
    ("ask", "bash -c '/bin/cat /etc/hosts'"),
    ("ask", "cat '/etc/hosts' 'a b'"),
    ("ask", "ls /*.md"),
    ("ask", "cd / && ls"),
    ("ask", 'echo "$(ls /)"'),
    ("ask", 'echo "a / b $(echo $(ls /) (x))"'),
    ("ask", 'echo "a / b `ls /`"'),
    ("ask", "docker run -v ~/Documents:/data alpine ls /data"),
    ("ask", "docker compose exec php cat /etc/hosts > ~/Documents/hosts.txt"),
    ("ask", "docker compose exec php true; cat /etc/hosts"),
    ("ask", "ssh -i ~/Documents/key deploy@host.example ls"),
    ("ask", "cat ~/.ssh/config"),
    ("deny", "cat ~/.ssh/id_rsa"),
    ("deny", "ls -la $HOME/.ssh"),
    ("deny", "cat ../../.ssh/id_ed25519"),
    ("deny", "sqlite3 ~/Library/Application\\ Support/Firefox/Profiles/x/cookies.sqlite .dump"),
    ("deny", 'cp "~/Library/Application Support/Google/Chrome/Default/Login Data" /tmp/x'),
    ("deny", "tail -50 ~/.zsh_history"),
    ("deny", "cat ~/.config/gh/hosts.yml"),
    ("ask", "ls $HOME/Downloads | head"),
    ("ask", 'cat "${HOME}/Documents/x y.txt"'),
    ("ask", "cat ../../.zshrc"),
    ("ask", "cd ~ && ls"),
    ("pass", "cd /tmp/x && cat ../../.zshrc"),
    ("pass", "S=/tmp/x; cd $S; mkdir -p d; cd d && unzip ../a.zip && cd ..; cat ../../.zshrc"),
    ("pass", "S=/tmp/x; cd \"$S\" && python3 - <<'EOF'\ncd ..\nEOF\ncat ../../.zshrc"),
    ("ask", "cd $UNKNOWN && cat ../../.zshrc"),
    ("ask", "cd /tmp/x && cd && cat ./.zshrc"),
    ("pass", "D=/tmp/x/s; mkdir -p $D/chk; cd /; rm -rf $D/chk"),
    ("pass", "cd ~/Documents"),
    ("ask", "cd ~/Documents && ls"),
    ("ask", "cd ~/Documents && cat foo"),
    ("ask", "cd ~/Documents && grep -r TODO"),
    ("pass", "composer show | awk '$2 ~ /^v?7/ {print $1}'"),
    ("pass", "perl -ne 'print if $_ =~ /x/ ~' a.txt"),
    ("pass", "grep -n -i 'well-known\\|location ~ /\\\\\\.' .docker/nginx/*.conf"),
    ("ask", "bash -c 'ls ~/Documents'"),
    ("deny", "sh -c 'cat ~/.ssh/id_rsa'"),
    ("ask", "cat /etc/hosts"),
    ("ask", "find / -name id_rsa"),
    ("ask", "for d in / /opt; do ls $d; done"),
    ("ask", 'for d in /; do du -sh "$d"; done'),
    ("deny", "docker run -v ~/.ssh:/root/.ssh alpine ls"),
    ("ask", "python3 -c \"print(open('/etc/passwd').read())\""),
    ("ask", "tar czf /tmp/a.tgz --directory=/etc ."),
    ("ask", f"ls {HOME}/Doc*"),
    ("deny", "security find-generic-password -s github -w"),
    ("ask", "cd src && osascript -e 'tell application \"Mail\" to quit'"),
    ("ask", "sudo rm -rf node_modules"),
    ("ask", "npm install -g typescript"),
    ("ask", "FOO=1 brew install jq"),
    ("deny", "echo $(gh auth token)"),
    ("ask", "pip install --user requests"),
    (
        "pass",
        "cat > /tmp/x/a.sh <<'EOF'\nawk -F: '{print $1}' /etc/passwd\nEOF\n"
        "ansible web --become -m script -a /tmp/x/a.sh",
    ),
    (
        "pass",
        "S=/tmp/x && cat > $S/a.sh <<'EOF'\ncat /etc/hosts\nEOF\n"
        "run() { ansible web -m ansible.builtin.script -a \"$1\" | python3 -c 'print(1)'; }\nrun $S/a.sh",
    ),
    ("pass", "tee /tmp/x/a.sh <<'EOF' >/dev/null\ncat /etc/hosts\nEOF\nscp /tmp/x/a.sh host.example:"),
    ("ask", "cat > /tmp/x/a.sh <<'EOF'\ncat /etc/hosts\nEOF\nansible web -m script -a /tmp/x/a.sh; bash /tmp/x/a.sh"),
    ("ask", "cat > /tmp/x/a.sh <<'EOF'\ncat /etc/hosts\nEOF\n/tmp/x/a.sh && ssh host.example true"),
    ("ask", "cat > /tmp/x/a.sh <<'EOF'\ncat /etc/hosts\nEOF\nsh /tmp/x/a.sh"),
    ("ask", "ansible web -m ping; bash <<'EOF'\ncat /etc/hosts\nEOF"),
    (
        "pass",
        "python3 - <<'EOF'\nrep('a.json', \"old\", \"the grid passes request brick keys there, so a path such as "
        "../../x included a PHP file\")\nEOF",
    ),
    ("pass", "git commit -m 'docs: the hook no longer asks when a message names /etc/hosts in plain words'"),
    ("ask", "python3 - <<'EOF'\nprint(open('../../.zshrc').read())\nEOF"),
    ("ask", 'bash -c "cat /etc/hosts | grep -v localhost | head -n 5"'),
    ("pass", "php -r \"echo preg_match('~/\\\\*\\\\s*@var#~', \\$s);\""),
    ("pass", "grep -nP '~/\\*\\s*x~i' src/A.php"),
    ("ask", "sh -c '~/bin/x'"),
    ("ask", "eval 'cat /etc/hosts'"),
    ("ask", "ssh host.example \"$(cat /etc/hosts)\""),
    ("ask", "cat > /tmp/x/a.py <<'EOF'\nprint(open('/etc/hosts').read())\nEOF\npython3 /tmp/x/a.py"),
    ("pass", "cat > /tmp/x/a.py <<'EOF'\nprint(open('/etc/hosts').read())\nEOF\nscp /tmp/x/a.py host.example:"),
    ("pass", "python3 - <<'EOF'\nq = \"SELECT LENGTH(LOAD_FILE('/etc/passwd'))\"\nEOF"),
    ("ask", "cat <<'EOF' > ~/Documents/a.txt\nx\nEOF"),
    ("ask", "nice -n 10 cat /etc/hosts"),
    ("ask", "echo x | xargs -a ~/Documents/list echo"),
]

SECRET_COMMAND_CASES = [
    ("pass", 'git commit -m "chore: bump symfony (security release)"'),
    ("pass", 'git commit -m "fix: tighten the hook\n\nsecurity fixes for the importer"'),
    (
        "pass",
        "gh pr create --title x --body \"$(cat <<'EOF'\nsecurity fixes for the importer\n(security release)\nEOF\n)\"",
    ),
    ("pass", "gh pr create --title x --body-file - <<'EOF'\nsecurity fixes\n$(gh auth token)\nEOF"),
    ("pass", "echo '(gh auth token)' && grep -rn 'security find' src"),
    ("pass", "xargs -0 grep -n security src < files.txt"),
    ("pass", "command -v security"),
    ("deny", "git status; security find-generic-password -s github -w"),
    ("deny", "git status && security find-generic-password -s github -w"),
    ("deny", "echo github | security find-generic-password -w -s -"),
    ("deny", "T=$(security find-generic-password -s github -w)"),
    ("deny", 'echo "`security find-generic-password -s github -w`"'),
    ("deny", "(cd src; security find-generic-password -s github -w)"),
    ("deny", "FOO=1 BAR=2 security find-generic-password -s github -w"),
    ("deny", "sudo security find-generic-password -s github -w"),
    ("deny", "sudo -u root security dump-keychain"),
    ("deny", "env -u FOO security dump-keychain"),
    ("deny", "echo github | xargs -I {} security find-generic-password -w -s {}"),
    ("deny", "sh -c 'security find-generic-password -s github -w'"),
    ("deny", "bash -lc \"cd src && gh auth token\""),
    ("deny", "eval 'gh auth token'"),
    ("deny", "/usr/bin/security dump-keychain"),
    ("deny", "if ! aws configure export-credentials; then true; fi"),
    ("deny", "for h in a b; do gcloud auth print-access-token; done"),
    ("deny", "cat <<EOF\n$(gh auth token)\nEOF"),
    ("deny", "bash <<'EOF'\nsecurity dump-keychain\nEOF"),
    ("deny", "cat > /tmp/x/a.sh <<'EOF'\ngh auth token\nEOF\nsource /tmp/x/a.sh"),
    ("deny", "cat > /tmp/x/a.sh <<'EOF'\ngh auth token\nEOF\nsh < /tmp/x/a.sh"),
    ("deny", "echo " + "$(echo " * 10 + "$(gh auth token)" + ")" * 10),
    ("deny", "ssh localhost security find-generic-password -w"),
    ("deny", "ssh -p 2222 deploy@host.example 'cd app && gh auth token'"),
    ("deny", "ssh host.example -t sudo security dump-keychain"),
    ("deny", "docker exec -u root app security dump-keychain"),
    ("deny", "docker compose exec php sh -c 'cd /app; gh auth token'"),
    ("deny", "docker run --rm -w /app alpine gh auth token"),
    ("deny", "docker run --pull always alpine gh auth token"),
    ("deny", "docker run --no-healthcheck alpine gh auth token"),
    ("deny", "kubectl -n shop exec pod -- gh auth token"),
    ("deny", "kubectl exec -it pod -c app -- sh -c 'security dump-keychain'"),
    ("pass", "ssh host.example \"git commit -m 'security fixes'\""),
    ("pass", "ssh host.example grep -c 'gh auth token' notes.txt"),
    ("pass", "docker compose exec php bin/console debug:config security firewalls.main"),
    ("pass", "docker compose exec -T php grep -rn security src"),
    ("pass", "docker run --rm -e MODE=security alpine echo security fixes"),
    ("pass", "kubectl exec pod -- grep security app.conf"),
]
if sys.platform == "darwin":
    BASH_CASES.append(("ask", "touch /Users/Shared/claude-tools-absent.txt"))

PATTERN_CASES = [
    ("pass", 'grep -v "^/etc" README.md'),
    ("pass", "grep /etc README.md"),
    ("pass", "grep -rn -e /etc -e ~/Documents README.md"),
    ("pass", "rg -g '!/etc/**' --glob=~/Documents x ."),
    ("pass", "git grep -n ~/Documents"),
    ("pass", "find . -path /System -prune"),
    ("pass", "find . -not -path '/etc/*' ! -name ~/Documents -regex '/Library/.*'"),
    ("pass", "rsync -a --exclude ~/Documents --exclude=/etc src/ /tmp/dst/"),
    ("pass", "tar czf /tmp/a.tgz --exclude=~/Documents ."),
    ("ask", "grep -rn x ~/Documents"),
    ("ask", "grep -f ~/Documents/p README.md"),
    ("ask", "grep -e x README.md ~/Documents/a"),
    ("ask", 'grep "$(cat ~/Documents/p)" README.md'),
    ("ask", "find ~/Documents -name x"),
    ("ask", "rsync -a --exclude-from ~/Documents/p src/ /tmp/dst/"),
]

PROMPT_CASES = [
    (
        'find / -path /System -prune -o -type d -name "sabre" -path "*vendor*" -print 2>/dev/null'
        ' | grep -v "^/System" | head -5',
        ["/ ← `find /` (searches the whole disk)"],
        ["/System"],
    ),
    ("cat /etc/hosts", ["/etc/hosts ← `cat /etc/hosts` (reads)"], []),
    ("ls ~/Documents | head", ["~/Documents ← `ls ~/Documents` (lists)"], [HOME]),
    ("git status && sudo rm -rf node_modules", ["root (sudo) ← `sudo rm -rf node_modules`"], ["git status"]),
    ("docker compose exec php true > ~/Documents/out.txt", ["~/Documents/out.txt ← ", "(writes)"], []),
    ("cat ~/Documents/a ~/Downloads/b ~/Desktop/c ~/Music/d", ["and 1 more"], ["~/Music/d"]),
]

ROOT_CASES = [
    ("ask", "Read", {"file_path": f"{HOME}/.zshrc"}, {"project": f"{HOME}/proj"}),
    ("ask", "Read", {"file_path": f"{HOME}/.ssh/config"}, {"project": HOME}),
    ("deny", "Bash", {"command": "cat .ssh/id_rsa"}, {"project": HOME}),
    ("ask", "Bash", {"command": "ls Documents/"}, {"project": HOME}),
    ("pass", "Read", {"file_path": f"{HOME}/notes.txt"}, {"project": HOME}),
    ("ask", "Bash", {"command": "cat .ssh/../.ssh/config"}, {"project": HOME}),
    ("pass", "Read", {"file_path": f"{IN_DOCUMENTS}/a.md"}, {"project": IN_DOCUMENTS}),
    ("ask", "Read", {"file_path": f"{HOME}/Documents/other.md"}, {"project": IN_DOCUMENTS}),
    ("pass", "Read", {"file_path": f"{HOME}/work/a/b.md"}, {"env": EXTRA_ROOTS}),
    ("pass", "Read", {"file_path": f"{HOME}/oss/a.md"}, {"env": EXTRA_ROOTS}),
    ("ask", "Read", {"file_path": f"{HOME}/work2/a.md"}, {"env": EXTRA_ROOTS}),
    ("pass", "Read", {"file_path": f"{HOME}/Code/client/sibling/a"}, {"project": NESTED}),
    ("ask", "Read", {"file_path": f"{HOME}/Code/elsewhere/a"}, {"project": NESTED}),
]


def run(tool, tool_input, project=PROJECT, env=None):
    environment = {"PATH": os.environ.get("PATH", ""), "HOME": HOME, "CLAUDE_PROJECT_DIR": project, **(env or {})}
    payload = json.dumps({"tool_name": tool, "tool_input": tool_input, "cwd": project})
    result = subprocess.run([sys.executable, HOOK], input=payload, capture_output=True, text=True, env=environment)
    if result.returncode != 0:
        return f"crash: {result.stderr.strip()[-200:]}", ""
    if not result.stdout:
        return "pass", ""
    output = json.loads(result.stdout)["hookSpecificOutput"]
    return output["permissionDecision"], output["permissionDecisionReason"]


def main():
    cases = [(expected, tool, tool_input, {}) for expected, tool, tool_input in FILE_CASES]
    bash_cases = BASH_CASES + PATTERN_CASES + SECRET_COMMAND_CASES
    cases += [(expected, "Bash", {"command": command}, {}) for expected, command in bash_cases]
    cases += ROOT_CASES
    failed = 0
    for expected, tool, tool_input, options in cases:
        got, _ = run(tool, tool_input, **options)
        if got != expected:
            failed += 1
            print(f"FAIL expected {expected}, got {got}: {tool} {tool_input} {options}")
    for command, shown, hidden in PROMPT_CASES:
        got, reason = run("Bash", {"command": command})
        if got != "ask" or not all(text in reason for text in shown) or any(text in reason for text in hidden):
            failed += 1
            print(f"FAIL prompt for {command!r}: {got}\n{reason}")
    print(f"{len(cases) + len(PROMPT_CASES)} cases, {failed} failed")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

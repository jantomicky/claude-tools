# Changelog

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions follow
[Semantic Versioning](https://semver.org/).

## [0.24.0] - 2027-01-01

### Fixed

- `workspace-boundary`: a secret command is judged where it runs as a command, so a commit message or PR body that
  mentions "security" is no longer denied. Still denied through `sudo`, wrappers, heredocs, sourced files and a
  command handed to `ssh`, `docker exec`, `docker run` or `kubectl exec`.
- `tldr`: in a review the summary follows the line that says what was done; the per-prompt reminder matches the
  skill's budget and format.
- `session-context.py`: only a date from `HANDOFF.md` reaches the session context.
- `check-code-comments.py`: `///` and `//!` doc comments are not reported; the message names docblock contracts.
- `handoff`: the hook's "no clarifying question" no longer contradicts the skill; the commit rule moved to where
  the file is written.

### Changed

- `tldr`: repeated rules cut and its own lists numbered in one count; 29 words fewer per session and subagent,
  35 fewer per prompt.
- `sudo` commands: the permission prompt names the real command.
- Lint: checks `marketplace.json`, line length, and that the reminder and the numbering hook use the skill's
  labels.
- `plugin-audit`: measures words per session, per prompt and per subagent, output styles included.

## [0.23.0] - 2027-01-01

### Changed

- `tldr`: the task on the verdict line follows a colon and starts with a capital (`✅ OK: <Task>`).
- `tldr`: a blank line separates the verdict line from what was done.

## [0.22.0] - 2027-01-01

### Changed

- `tldr`: the verdict line names what the session is about (`✅ OK · <task>`), what was done follows on the next line.

## [0.21.0] - 2026-12-30

### Added

- `Stop` hook `check-numbering.py`: a reply that repeats a top-level list number goes back once for renumbering.

### Changed

- `tldr`: one zero-padded count (`01.`) per reply, for every list. `➡️ Next:` continues it.

## [0.20.3] - 2026-12-19

### Changed

- `author` on the marketplace entry: the plugin UI showed "Unknown developer".

## [0.20.2] - 2026-12-17

### Changed

- `displayName` "Claude Tools" in `plugin.json` and the marketplace entry: the UI showed "Claude tools".

## [0.20.1] - 2026-12-10

### Fixed

- `workspace-boundary`: `cd` alone no longer asks; a later command that names no path reaches the folder it moved
  to. `cd / && rm -rf /tmp/x` stays quiet, `cd ~/Documents && ls` still asks.

## [0.20.0] - 2026-12-08

### Changed

- `workspace-boundary`: `Bash` is read as shell words by three rules instead of a regex sweep with per-case
  exceptions. A path is an unquoted or whole quoted word; text inside a longer string, a heredoc body or a pattern
  is data. Code the command runs here (`sh -c`, `eval`, `python -c`, `php -r`, a heredoc or a written file it runs)
  is read too. Container and remote commands stay quiet. Fixes prompts for paths in prose, grep and PCRE patterns,
  and heredocs sent to `ansible`, `ssh` or `scp`.
- `workspace-boundary`: a quoted `~` is no longer the home folder, as in the shell.
- `workspace-boundary`: a search or copy tool's pattern (grep's first operand, `-e`, `find -path`, `--exclude`) is
  not a path.

### Added

- `workspace-boundary`: the prompt names, for each path, the command that reaches it and how
  (``~/Documents ← `ls ~/Documents` (lists)``).

### Fixed

- `workspace-boundary`: no `SyntaxWarning` from the docstring on every call.

## [0.19.3] - 2026-12-04

### Fixed

- `workspace-boundary`: `~/` in a grep pattern (`~/\|`, `~/\)`) no longer asks for the home folder.
- `workspace-boundary`: a `.` or `]` glued to a path in prose (`~/Code.`, `[x in ~/Code](a.md)`) no longer makes it
  an outside path.

## [0.19.2] - 2026-12-04

### Fixed

- `workspace-boundary`: a bare `/` in a `for` list no longer asks when the loop variable only ends a URL or feeds
  `echo`/`printf`.

## [0.19.1] - 2026-12-03

### Added

- `scripts/lint.py`: fails on a bulleted list or a list over 5 items in a `SKILL.md`, and on a session hook that
  does not run.

### Fixed

- `tldr`: its own lists follow its rules. "Answer only what was asked" joins rule 1, exceptions are numbered.
- README: the `SubagentStart` row says which agents skip `code-comments`.

## [0.19.0] - 2026-12-03

### Added

- `walkthrough-video`: a scene with `record: false` runs but stays out of the video and its chapters.
- `walkthrough-video`: `drag(source, target)` in the scene API.
- `walkthrough-video`: `## Short demo` rules for a 20–30 s internal clip, with `scenes-example-short.mjs`.

### Changed

- `walkthrough-video`: the overlay accent is purple (`#722ed1`, `#d3adf7` on dark) instead of yellow, defined once
  as `--walk-accent*` variables.

## [0.18.0] - 2026-12-02

### Added

- `walkthrough-video` skill: records a captioned walkthrough video of a web app with Playwright and ffmpeg. Bundles
  a template (`record.mjs`, `overlay.js`, `build.sh`, `contact-sheet.sh`) and an example that runs out of the box.
- `scripts/lint.py`: checks that bundled template scripts parse (`node --check`, `bash -n`).

### Fixed

- `check-code-comments.py`: also checks `.mjs`, `.cjs`, `.mts` and `.cts` files.

## [0.17.5] - 2026-12-02

### Changed

- `plugin-audit`: reports only findings with real payoff, never cosmetic cuts such as lint-exempt line length,
  script style or a count that is correct today.

## [0.17.4] - 2026-12-02

### Fixed

- `workspace_boundary.py`: relative paths resolve against the folder the last `cd` moved to, a variable assigned
  earlier in the command included, so `S=/tmp/x; cd $S; ... cd ..` no longer asks for the parent of the session cwd.
  A `cd` to an unknown variable keeps the previous folder.

## [0.17.3] - 2026-12-01

### Fixed

- `workspace_boundary.py`: a bare `~` inside single quotes is no longer read as the home folder, so an awk, perl or
  nginx match operator (`awk '$2 ~ /^v?7/'`, `grep 'location ~ /\.'`) no longer asks. `~/` there still expands, so
  `sh -c 'ls ~/Documents'` still asks.

## [0.17.2] - 2026-11-30

### Fixed

- `workspace_boundary.py`: a quoted phrase that opens with a slash is read as one path, so a `sed` address or a
  search pattern that starts like a system folder no longer asks (`sed -n '/private static function x/,/^}/p'`).
  The later words of the phrase are still checked.

## [0.17.1] - 2026-11-30

### Fixed

- `workspace_boundary.py`: a lone `/` in the literal text of a double-quoted string that also holds a command
  substitution no longer counts as the root folder (`echo "$(date) a / b"`). Only the substitution bodies are
  scanned, nested ones and backticks included.

## [0.17.0] - 2026-11-30

### Added

- `plugin-audit` skill: read-only audit of a plugin repo's skills, agents, hooks, lint and README for wording and
  rule quality.

## [0.16.0] - 2026-11-28

### Changed

- `tldr`: the verdict stands alone on its line with an icon (`✅ OK`, `❌ NOK`, `❔ Open`), what and why on the next;
  `Next:` becomes `➡️ Next:`.
- `tldr`: findings go under icon section labels (`❌ Blocking`, `⚠️ Non-blocking`, `💭 Minor`, `❔ Questions`,
  `✅ Good`), items numbered without icons. Every finding is listed; minor ones no longer collapse into a count.
- `tldr`: a review of a change opens with `📋 Summary #<id>:` after the verdict, at most 3 unnumbered one-clause lines.

## [0.15.0] - 2026-11-27

### Changed

- `tldr`: sub-steps nest under their item instead of starting a second flat list, a top-level number never repeats
  within a reply, and an item from an earlier message is answered in the text, not as a list number.
- `UserPromptSubmit` reminder repeats the list rule on every prompt, so numbering holds in long sessions.

## [0.14.1] - 2026-11-26

### Fixed

- `workspace_boundary.py`: a `/` that is not a shell word of its own no longer counts as the root folder (`sed`
  expressions, divisions, comments, `"$dir"/`).
- `workspace_boundary.py`: paths that run in a container or on another host (`docker exec`, `docker run`,
  `kubectl exec`, `ssh`) stay quiet, flags that name local paths excepted. A missing system path asks only when
  the call could create it.

## [0.14.0] - 2026-11-25

### Changed

- `tldr`: a reply to the user that reports work, a check or an investigation opens with a verdict (`OK`, `Not OK`,
  `Open`) and closes with numbered `Next:` steps, one command or one decision each, both labels in the reply's
  language. The `UserPromptSubmit` reminder repeats it. Replies drifted into prose with no conclusion and no instructions.
- `tldr`: every list is numbered, never bulleted. A bulleted list of findings could not be answered item by item.

## [0.13.0] - 2026-11-25

### Added

- `workspace-boundary` skill: file access stays in the project root and the folder above it; hook-injected into
  every session and subagent with the resolved roots.
- `PreToolUse` hook `workspace_boundary.py`: denies secrets (SSH and GPG keys, keychain, browser, Mail and
  Messages data, shell history, CLI tokens) and asks the user before any other file tool or `Bash` call reaches
  outside the workspace, or `Bash` runs `sudo`, app control or a global install. Extra roots via
  `permissions.additionalDirectories` or `CLAUDE_WORKSPACE_ROOTS`.
- `scripts/test_workspace_boundary.py`: regression suite for the hook, run by `scripts/lint.py`.

## [0.12.1] - 2026-11-13

### Fixed

- `tldr`: every ❌ finding is listed in full; the word budget, the 5-item list cap and the review cap of 5 apply
  only to the rest (the review cap now counts ⚠️).

## [0.12.0] - 2026-11-09

### Changed

- `tldr`: all numbered lists continue one sequence across the reply, not only findings.
- `tldr`, `code-comments`: `disable-model-invocation`, hook-injected only; output style trimmed to one line.
- `SubagentStart` skips `code-comments` for read-only agents.

### Added

- `scripts/lint.py`: JSON, frontmatter, description budget, README coverage, hook targets, version bump.

## [0.11.0] - 2026-11-04

### Changed

- `recall` renamed to `handoff`: writes `HANDOFF.md`, trigger word "handoff", hook `handoff-trigger.py`.
- `handoff`: restarts and breaks point to `/restart` or `claude --continue` instead of writing a file; the file is
  for `/clear`, another machine or person, or trading a compacted conversation for a clean context.
- `handoff`: contents drop the last-messages summary, add rejected alternatives and open questions.
- `SessionStart` flags `HANDOFF.md` only on startup and `/clear`, not on resume or compact.
- `handoff-trigger.py` no longer forces the skill when the prompt only discusses it.

## [0.10.0] - 2026-10-26

### Added

- `tldr`: rule 6, answer only what was asked, tangents get one `Separately: X` line.
- `tldr`: pre-send deletion of announcing openers, recap/offer closers, sidebars and empty hedges.

## [0.9.0] - 2026-10-26

### Changed

- `tldr`: findings are numbered plain lines (`01. ❌ ...`), numbered across the reply; icon definitions carry no label
  words.

## [0.8.2] - 2026-10-26

### Fixed

- `tldr`: icon definitions no longer pair the icon with its label word (`❌ issue`), which models copied into
  findings. Explicit ban on label words after the icon.

## [0.8.1] - 2026-10-23

### Changed

- `tldr`: findings lead with the icon alone, without the `issue`/`suggestion`/`question`/`praise` label word.

## [0.8.0] - 2026-10-13

### Changed

- `tldr`: word budget (~80 words, ~150 after multi-step work), results instead of process, no closing offers, no
  headers or tables in short replies, audits capped at the 5 most severe findings.
- `UserPromptSubmit` reminder and TLDR output style carry the budget, not just a pointer to the skill.

### Fixed

- `check-code-comments.py`: trailing comment after a string literal was reported cut off.

## [0.7.1] - 2026-10-13

### Changed

- `tldr` and the TLDR output style: review findings reach the user with their icon and label (❌ ⚠️ ❔ ✅), also
  when relayed from a subagent.

## [0.7.0] - 2026-09-28

### Changed

- `tldr`: 7 rules merged into 5, so the skill obeys its own list cap. Dropped the confirm-before-destructive
  exception; the harness already carries it.
- `code-comments`: the two keep sections merged into one, `When to use` dropped as a repeat of the description.
- `recall`: description cut from 82 to 52 words.
- `session-context.py` injects the skill bodies without their frontmatter: 456 to 318 words per session and per
  subagent.
- TLDR output style reduced to a pointer at the `tldr` skill plus the subagent-relay rule.
- `portadesign-palette`: `When to use` folded into the intro.

### Fixed

- `recall-trigger.py`: crashed on a `null` prompt; fired on "recalled" and "recalling". Now matches the word and its
  Czech case endings only, and lets the agent ignore the English verb and the metric.

### Removed

- `session-context.py`: the "recall means RECALL.md" sentence on every session start. The skill description and
  `recall-trigger.py` already say it.
- `check-code-comments.py`: duplicate `/**` branch.

## [0.6.0] - 2026-09-27

### Added

- `recall-trigger.py` `UserPromptSubmit` hook: any prompt containing "recall" forces the `recall` skill and forbids
  auto-memory or reminders. The skill description alone kept getting ignored.

## [0.5.2] - 2026-09-21

### Fixed

- `recall`: trigger on the word "recall" and forbid saving it as auto-memory, which left fresh sessions with no `RECALL.md`.

## [0.5.1] - 2026-09-16

### Added

- `CHANGELOG.md` and a rule in `CLAUDE.md` to update it with every release.

## [0.5.0] - 2026-09-16

### Changed

- Tighten skill instructions.
- Inject skills into subagents.
- Force the TLDR output style.

## [0.4.0] - 2026-09-16

### Added

- TLDR output style.
- `tldr` reminder on every prompt.

## [0.3.0] - 2026-09-01

### Added

- `code-comments` skill.
- PostToolUse hook enforcing `code-comments`.

## [0.2.2] - 2026-08-30

### Fixed

- `recall`: delete `RECALL.md` after reading instead of asking.

## [0.2.1] - 2026-08-28

### Added

- SessionStart hook that loads the `tldr` skill automatically.

## [0.2.0] - 2026-08-28

### Added

- `portadesign-palette` skill.

## [0.1.0] - 2026-08-11

### Added

- Initial plugin with `tldr` and `recall` skills.
- `README.md` and `CLAUDE.md`.

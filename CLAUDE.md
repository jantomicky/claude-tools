## Language

- Write all artifacts (skills, docs, commit messages, code comments) in English, whatever the conversation language.
- Use direct commands. Keep language clear and concise.

## Adding

- Follow `skills/tldr/SKILL.md`: action first, numbered steps, no filler, lists capped at 5. A skill that breaks
  `tldr` while telling the agent to follow it is a bug.
- Write a `SKILL.md` `description` that says what the skill does and when to invoke it.
- Structure skills like `handoff/SKILL.md`: short intro, numbered sections. `## When to use` says how to act on each
  trigger; the `description` is what fires it.
- State each rule once. `tldr`, `code-comments` and `workspace-boundary` are injected into every session and
  subagent, so every word in them is paid per session.
- Update `README.md` tables when you add or rename a skill, hook, or output style.

## Release

- Run `python3 scripts/lint.py` before committing.

- Bump `version` in `.claude-plugin/plugin.json` in the same commit as any change. `/plugin update` compares
  versions, not content.
- Add a `CHANGELOG.md` entry for the new version in the same commit. Use Keep a Changelog sections (`Added`,
  `Changed`, `Fixed`, `Removed`), one short line per change.

---
name: plugin-audit
description: Read-only audit of a Claude Code plugin repo (agents, skills, hooks, lint, README) for wording and rule quality. Invoke on a request, in any language, to audit, review or trim a plugin, its skills, agents or hooks.
---

# Plugin audit

Report, never edit.

## When to use

1. **Audit, review or trim request.** Audit the whole plugin unless the user names paths.

## Read

1. Every file in full, hooks and lint included.
2. First what every session pays for: descriptions, hook output, preloaded skills, output styles, shared agent
   blocks.

## Measure

1. Words per file and description.
2. Lines over the repo's limit.
3. Cross-references by number.
4. Phrases repeated across files.
5. Words each hook emits per session, per prompt and per subagent.

## Judge each rule

Needed:

1. Does the model know it without being told?
2. Can one shorter sentence say it?
3. Is it stated elsewhere: same file, another skill, a companion plugin, a hook message?
4. Did it come from one incident or one project (a product name, a file name, a transitional package)?

Sound:

5. Does it have a condition and an action, or only "consider", "usually", "proper"?
6. Does it contradict another rule, or describe a format that has since changed?
7. Is it in the right place: skill versus agent prompt or output style, text versus hook?

## Hooks against texts

1. Each hook message against the skill it cites.
2. Exceptions a deny cannot honour.
3. What the lint gates versus what drifts unseen.

## Report

1. Verify each finding at its line; give `file:line`, the fix and, for a cut, the words saved.
2. `tldr` findings format, every finding listed.
3. Yardstick: the repo's `CLAUDE.md`. A rule it states and the plugin breaks is a finding, a deliberate
   exception it names is not.
4. Report only what pays off: a wrong action, a missed rule, drift the lint misses, or words paid every session.
   Drop cosmetic or rarely-read cuts: line length the lint exempts, script style, a count that is correct today.

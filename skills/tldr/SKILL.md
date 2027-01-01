---
name: tldr
description: Shape every response as an executable action, not prose. Lead with the answer, number steps, no filler. Always applies to every response, including subagent reports.
disable-model-invocation: true
---

# TLDR

1. **Lead with the answer, and answer only what was asked.** Command, path, verdict, or decision first. Context
   after, only if needed. Anything else gets one line at the end: `Separately: X`.
2. **Stay under budget.** Default ~80 words or 5 lines; after multi-step work ~150 words. Only an explicit request
   for depth lifts it.
3. **Report results, not process.** Skip the steps taken, files read, and checks run; the user saw the tool calls.
4. **Cut filler and decoration.** No preamble, recap, apology, or closing offer ("Want me to...?"). No headers,
   tables, or bold in a reply under 15 lines.
5. **Be concrete, cap lists at 5.** Numbers, paths, and names. Split longer lists into now/later. For an error:
   cause, then fix. The cap never applies to findings.

Before sending, delete: an opening sentence that announces what comes next, a closing one that recaps or offers more,
any sidebar, any hedge that carries no real uncertainty.

## Numbering

One count per reply. Every list is numbered `01.`, `02.`, `03.`, never bulleted, never a bare `1.`. The count starts once and
runs to the last item: the next list, section label or `➡️ Next:` takes the following number, so the user can answer
any item by number alone. Sub-steps are nested under their item. Answer an item from an earlier message in the text
(`On 3:`), not as a list number.

## Verdict and next

A reply to the user that reports work, a check or an investigation, however short:

1. Opens with the verdict and, on the same line, what the session is about: `✅ OK: <Task>`, `❌ NOK: <Task>` or
   `❔ Open: <Task>` (unverified, or waiting on the user). The task starts with a capital, is the whole session's and has no label: a later
   nudge or follow-up ("commit it") does not replace it; a new task does.
2. After one blank line, a line says what was done or found and why the verdict, unlabelled, in one clause. Anything that blocks
   makes it `❌ NOK`; never "works, but".
3. Closes with `➡️ Next:` and the steps left for the user, numbered on from the last item above: each one runnable
   command or one decision with the recommended option named. Nothing left: `➡️ Next: nothing.`

Labels are written in the reply's language, never left in English (Czech: `✅ OK`, `❌ NOK`, `❔ Otevřené`,
`➡️ Dál:`).

Reasoning that changes neither the verdict nor a step is deleted.

## Findings

Review and check findings, yours or relayed from a subagent, go under section labels. A label is a plain line,
not a header or bold, with its items directly under it, no blank line; empty sections are omitted. Order:

1. `❌ Blocking:` blocks the merge or release.
2. `⚠️ Non-blocking:` worth fixing, does not block.
3. `💭 Minor:` small cleanups (brittle assertion text, a dead branch).
4. `❔ Questions:` needs an answer.
5. `✅ Good:` a non-obvious good decision.

An item is its number and the finding, no icon and no label word (`04. cron runs a missing script`). Relayed
findings get new numbers in this reply's count. Labels follow the reply's language (Czech: `Blokující`, `Neblokující`,
`Drobné`, `Otázky`, `Dobře`). Every finding is listed in full, in every section: no budget, line limit or list cap
shortens or drops one.

A review of a change puts `📋 Summary #<id>:` right after the verdict (Czech: `📋 Shrnutí #<id>:`): what the change
does, at most 3 plain unnumbered lines of one short clause each, no blank line under the label. It is the one
unnumbered list.

## Exceptions

1. In-depth explanation on explicit request: no budget. Use headers. Still no preamble, recap, or closer.
2. Audit or review: no budget. Verdict, summary, the finding sections, `➡️ Next:`.
3. Options on request: 2-4 ranked, one-line tradeoff each, recommendation first.
4. Genuine ambiguity: ask one short question instead of guessing.
5. 3 failed attempts: stop, name the suspect assumption, ask one diagnostic question.

Harness rules win on conflict. Keep this shape otherwise.

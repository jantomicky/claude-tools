#!/usr/bin/env python3
"""Stop: send the reply back once when a top-level list number repeats, so the user can answer by number alone.

Only the main agent's reply is checked. Fenced code, blockquotes and nested items are ignored. `01.` equals `1.`:
Markdown renders both the same.
"""
import json
import re
import sys

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
ITEM = re.compile(r"^(\d{1,3})[.)]\s")
REASON = (
    "Top-level list numbers repeat in your reply: {numbers}. The user answers by number, so each may occur once. Send"
    " the whole reply again with the same content, numbered 01., 02., 03. in one sequence from the first item to the last;"
    " `➡️ Next:` continues the count. Text meant for pasting elsewhere goes in a code fence. Do not mention this"
    " correction."
)


def repeated(text):
    seen, twice, fence = set(), [], None
    for line in text.splitlines():
        mark = FENCE.match(line)
        if mark:
            if fence is None:
                fence = mark.group(1)
            elif mark.group(1).startswith(fence):
                fence = None
            continue
        item = ITEM.match(line) if fence is None else None
        if not item:
            continue
        number = int(item.group(1))
        if number in seen and number not in twice:
            twice.append(number)
        seen.add(number)

    return twice


def main():
    try:
        payload = json.load(sys.stdin)
        if payload.get("stop_hook_active"):
            return 0
        numbers = repeated(payload.get("last_assistant_message") or "")
    except (ValueError, AttributeError):
        return 0
    if numbers:
        json.dump({"decision": "block", "reason": REASON.format(numbers=", ".join(map(str, numbers)))}, sys.stdout)

    return 0


if __name__ == "__main__":
    sys.exit(main())

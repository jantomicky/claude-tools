---
name: walkthrough-video
description: Record a captioned walkthrough video of a web app with Playwright and ffmpeg, as an MP4 with chapters. Invoke when the user asks, in any language, to record a video, walkthrough, demo video or screencast ("natoč video").
---

# Walkthrough video

Record a web app walkthrough as an MP4 with chapters. A scripted Playwright session drives the app; captions,
highlights and the cursor are drawn into the page, so nothing is edited afterwards.

## When to use

1. **Video request.** User asks for a video, walkthrough, demo video or screencast. Follow `## Procedure`. Ask only
   for a missing app URL or topic.
2. **Project already has `tools/walkthrough-video/`.** Reuse it and add a `scenes-<topic>.mjs`. Copy in only the
   template files it lacks. Replace its `record.mjs` if a failed scene does not make it exit 1 or it ignores
   `record: false`, and its `overlay.js` if it lacks `--walk-accent`.
3. **Short internal clip (20–30 s).** Follow `## Short demo` on top of the procedure.

## Template

Copy `template/` from this skill's folder once: `cp -R <skill folder>/template/. <project>/tools/walkthrough-video/`,
then `npm install && npx playwright install chromium`. Needs `node` and `ffmpeg`.

1. `record.mjs`: Playwright Chromium at 1920×1080 with `ignoreHTTPSErrors`. Captures frames over CDP
   `Page.startScreencast`, each with its timestamp, and writes `out/frames.txt` and `out/chapters.json`.
2. `overlay.js`: injected with `addInitScript`. Draws the chapter label, caption, highlight, cursor, click ripple
   and the opening title card. Colours are three variables on `#walk-root`: `--walk-accent` (`#722ed1`, Pimcore
   Studio's `colorPrimary`), `--walk-accent-rgb` for translucent fills, and `--walk-accent-on-dark` (`#d3adf7`) for
   text on the dark caption and title card, where the accent lacks contrast. Never hard-code a colour next to them.
3. `scenes-<topic>.mjs`: one per video, an array of `{id, title, run(api)}`; one scene is one chapter. A scene with
   `record: false` runs but stays out of the video and `chapters.json`. Every text is `L('cs', 'en')`, switched by
   `WALK_LANG`. Start from `scenes-example.mjs`, which runs against `example/index.html`.
4. `build.sh`: ffmpeg concat with per-frame durations. Chapters from `chapters.json` go into the MP4 metadata and
   `out/<NAME>.chapters.txt`. `NAME` and `TITLE` set the output file and its title.
5. `contact-sheet.sh`: tiles frames from several times of the video into `out/<NAME>.contact.jpg`.

## Scene API

A target is a Playwright locator or `[x, y, width, height]`.

1. `caption(chapter, html, {hold})`: shows a caption for `max(2600 ms, 62 ms × characters)`, or for `hold`.
2. `highlight(target)`, `point(target, html, chapter)`: scroll the target to the centre and frame it; `point` also
   moves the cursor and shows the caption.
3. `click(target, {settle, highlight})`: highlight, cursor, ripple, click. `highlight: false` skips the frame.
4. `drag(source, target)`: presses the button on the source, moves 12 px so the app starts the drag, glides to
   the target, waits 300 ms for the drop zone to react, releases. The button stays down for the whole move and the
   cursor shows it pressed.
5. `title(heading, sub, hold)`: full-screen title card. `openMenu()`, `closeAllTabs()`, `tree()`, `expand()`:
   Pimcore Studio helpers; replace them for another app.

## Procedure

1. Walk the scenario by hand first (CLI, browser). Verify that every step really produces the state the next one
   expects.
2. Dry run: `KEEP_GOING=1 STUDIO_URL=<url> SCENES=scenes-<topic>.mjs node record.mjs`. Read every
   `out/fail-<scene>.png`, fix, repeat until it exits 0. `node record.mjs <scene-id>` records the first scene and
   that one.
3. Real run: the same command without `KEEP_GOING`, then `NAME=<slug> TITLE="<title>" bash build.sh`.
4. `bash contact-sheet.sh out/<slug>.mp4 [second ...]`, then read the sheet: is every highlight visible, does a
   caption cover its target? Fix and record again.
5. Report the absolute path of the MP4, its duration and the chapter list.

## Short demo

Start from `scenes-example-short.mjs`.

1. Put login and navigation into a first scene with `record: false`.
2. No title card.
3. At most 3 one-line captions, each with `hold` up to 1000 ms. A caption stays until the next one replaces it.
4. Click with `highlight: false`.

## Scenes

1. Wait for data state: `waitFor` on a text or a row status. Never a fixed time; `sleep` only paces what the viewer
   sees.
2. Locate rows by a stable key (element ID), not by position. Rows left over from dry runs otherwise satisfy a wait
   too early.
3. Reset the demo state at the start of the first scene: mocked services, paused jobs, files left in input folders.
4. Close drawers and modals with their close button, not Escape, then wait for `hidden`.

## Texts

1. Describe what the thing does. Never write "modelled on", "inspired by", "po vzoru" or "inspirováno": not in
   captions, title cards, chapter titles, docs or the report.
2. Run background actions (`docker compose exec`, writing a file) from the scene and admit them in the caption.

## Environment

1. The UI language of the logged-in user must match the texts in the selectors.
2. Login reads `STUDIO_USER` and `STUDIO_PASS` from the environment. The defaults are local dev values; real
   credentials never go into a file.
3. Do not clear caches or deploy while recording: it restarts the workers the scenes wait on.
4. A UI that auto-refreshes behind a spinner breaks locators. That is an app bug: report it to the user, do not work
   around it.
5. In zsh a glob without a match aborts an `&&` chain (`rm out/check-*.jpg && ...`). Use `find ... -delete`.

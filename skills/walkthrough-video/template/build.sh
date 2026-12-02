#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
NAME="${NAME:-walkthrough-${WALK_LANG:-cs}}"
TITLE="${TITLE:-$NAME}"
export NAME TITLE
node -e '
const fs = require("fs");
const esc = s => String(s).replace(/[=;#\\\n]/g, c => "\\" + c);
const clock = ms => new Date(ms).toISOString().slice(ms >= 3600000 ? 11 : 14, 19);
let t = 0, meta = ";FFMETADATA1\ntitle=" + esc(process.env.TITLE) + "\n", list = "";
for (const c of JSON.parse(fs.readFileSync("out/chapters.json", "utf8"))) {
  const s = Math.round(t * 1000), e = Math.round((t + c.seconds) * 1000);
  meta += `[CHAPTER]\nTIMEBASE=1/1000\nSTART=${s}\nEND=${e}\ntitle=${esc(c.title)}\n`;
  list += `${clock(s)} ${c.title}\n`;
  t += c.seconds;
}
fs.writeFileSync("out/chapters.ffmeta", meta);
fs.writeFileSync(`out/${process.env.NAME}.chapters.txt`, list);
'
ffmpeg -y -loglevel error -f concat -safe 0 -i out/frames.txt -i out/chapters.ffmeta -map_metadata 1 -map_chapters 1 \
  -vf "fps=30,scale=1920:1080:flags=lanczos,format=yuv420p" \
  -c:v libx264 -preset slow -crf 18 -movflags +faststart "out/$NAME.mp4"
echo "$PWD/out/$NAME.mp4"
echo "duration: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "out/$NAME.mp4") s"
cat "out/$NAME.chapters.txt"

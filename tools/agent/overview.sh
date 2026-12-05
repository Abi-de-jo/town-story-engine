#!/usr/bin/env bash
# One frame every 0.5 s of a rendered video, 10 x 5 per sheet, timestamped: the fastest way to review a whole cut.
#   bash tools/agent/overview.sh bounce/clips/<name>/out.mp4 /tmp/ov      -> /tmp/ov_1.jpg, /tmp/ov_2.jpg ...
# Only part of it:  bash tools/agent/overview.sh <video> /tmp/part 7.5 2.5   (start, length; 4 fps)
V="$1"; O="${2:-ov}"; FONT=$(fc-match -f '%{file}' DejaVuSans 2>/dev/null)
if [ -n "$3" ]; then
  ffmpeg -v error -y -ss "$3" -t "${4:-3}" -i "$V" -vf "fps=4,scale=180:-1,tile=10x1" -frames:v 1 "${O}.jpg"; exit
fi
ffmpeg -v error -y -i "$V" -vf "fps=2,scale=180:-1,drawtext=fontfile=$FONT:text='%{pts\:hms}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black,tile=10x5" "${O}_%d.jpg"
ls "${O}"_*.jpg

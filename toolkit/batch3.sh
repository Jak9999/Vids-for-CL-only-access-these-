#!/bin/bash
cd /home/claude/reel
OUTB=/home/claude/reel/batch3; mkdir -p $OUTB/yt_sub
AF="acompressor=threshold=-22dB:ratio=2.5:attack=10:release=150:makeup=3,alimiter=limit=0.8:level=disabled,volume=-1.5dB"
meme(){ m=$1; name=$2; for v in f y; do
  if [ $v = f ]; then O="Follow for a daily English fix"; else O="Subscribe for a daily English fix"; fi
  d=/home/claude/reel/meme3/$name; export MEME=$m OUTRO="$O"
  N=$(python3 meme3.py sound 2>/dev/null | tail -1); H=$((N/2))
  python3 meme3.py part 0 $H 0 2>/dev/null & python3 meme3.py part $H $N 1 2>/dev/null & wait
  (cd $d && printf "file 'part0.mp4'\nfile 'part1.mp4'\n" > list.txt && ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy v.mp4 && \
   ffmpeg -y -loglevel error -i v.mp4 -i music.wav -map 0:v -map 1:a -c:v copy -af "$AF" -c:a aac -b:a 256k -shortest -movflags +faststart $OUTB/$([ $v = y ] && echo youtube_)$name.mp4)
  done
  SUB_Y=400 python3 subscribe.py $OUTB/youtube_$name.mp4 $OUTB/yt_sub/youtube_$name.mp4; }
meme didntwent 2026-12-06-didnt-went-meme
meme interested 2026-12-07-interested-meme
meme borrow 2026-12-08-borrow-lend-meme
meme dontcan 2026-12-08-dont-can-meme
echo ALLDONE

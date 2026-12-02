#!/bin/bash
cd /home/claude/reel
OUTB=/home/claude/reel/batch2; mkdir -p $OUTB
AF="acompressor=threshold=-22dB:ratio=2.5:attack=10:release=150:makeup=3,alimiter=limit=0.8:level=disabled,volume=-1.5dB"
prem(){ n=$1; name=$2; d=$OUTB/$name; mkdir -p $d/f $d/y
  k=$(python3 premium_kit.py $n nscenes)
  for ((i=0;i<k;i++)); do OUTRO="Follow for a daily English fix" python3 premium_kit.py $n scene $i $d/f & done; wait
  OUTRO="Follow for a daily English fix" python3 premium_kit.py $n final $d/f $name.mp4
  cp $d/f/p*.mp4 $d/y/ ; rm -f $d/y/p$((k-1)).mp4
  OUTRO="Subscribe for a daily English fix" python3 premium_kit.py $n scene $((k-1)) $d/y
  OUTRO="Subscribe for a daily English fix" python3 premium_kit.py $n final $d/y youtube_$name.mp4; }
meme(){ m=$1; name=$2; for v in f y; do
  if [ $v = f ]; then O="Follow for a daily English fix"; else O="Subscribe for a daily English fix"; fi
  d=/home/claude/reel/meme3/$name; export MEME=$m OUTRO="$O"
  N=$(python3 meme3.py sound 2>/dev/null | tail -1); H=$((N/2))
  python3 meme3.py part 0 $H 0 2>/dev/null & python3 meme3.py part $H $N 1 2>/dev/null & wait
  (cd $d && printf "file 'part0.mp4'\nfile 'part1.mp4'\n" > list.txt && ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy v.mp4 && \
   ffmpeg -y -loglevel error -i v.mp4 -i music.wav -map 0:v -map 1:a -c:v copy -af "$AF" -c:a aac -b:a 256k -shortest -movflags +faststart $OUTB/$([ $v = y ] && echo youtube_)$name.mp4)
  done; }
prem alotof 2026-12-03-a-lot-of-premium
prem sincefor 2026-12-04-since-for-quiz
meme explainme 2026-12-05-explain-me-meme
prem bad 2026-12-05-bad-premium
prem fewerless 2026-12-06-fewer-less-quiz
meme 25years 2026-12-06-i-have-25-years-meme
prem latereply 2026-12-07-late-reply-business
echo ALLDONE

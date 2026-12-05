#!/bin/bash
cd /home/claude/reel
OUTB=/home/claude/reel/batch4; mkdir -p $OUTB/{yt,ig,tt,fb}
AF="acompressor=threshold=-22dB:ratio=2.5:attack=10:release=150:makeup=3,alimiter=limit=0.8:level=disabled,volume=-1.5dB"
overlays(){ name=$1; y=$2
  SUB_STYLE=yt SUB_Y=$y python3 subscribe.py $OUTB/youtube_$name.mp4 $OUTB/yt/yt_$name.mp4 &
  SUB_STYLE=ig SUB_Y=$y python3 subscribe.py $OUTB/$name.mp4 $OUTB/ig/ig_$name.mp4 & wait
  SUB_STYLE=tt SUB_Y=$y python3 subscribe.py $OUTB/$name.mp4 $OUTB/tt/tt_$name.mp4 &
  SUB_STYLE=fb SUB_Y=$y python3 subscribe.py $OUTB/$name.mp4 $OUTB/fb/fb_$name.mp4 & wait; }
prem(){ n=$1; name=$2; d=$OUTB/$name; mkdir -p $d/f $d/y
  k=$(python3 premium_kit.py $n nscenes 2>/dev/null)
  for ((i=0;i<k;i++)); do OUTRO="Follow for a daily English fix" python3 premium_kit.py $n scene $i $d/f 2>/dev/null & if (( i % 2 == 1 )); then wait; fi; done; wait
  OUTRO="Follow for a daily English fix" python3 premium_kit.py $n final $d/f $name.mp4 2>/dev/null
  cp $d/f/p*.mp4 $d/y/ ; rm -f $d/y/p$((k-1)).mp4
  OUTRO="Subscribe for a daily English fix" python3 premium_kit.py $n scene $((k-1)) $d/y 2>/dev/null
  OUTRO="Subscribe for a daily English fix" python3 premium_kit.py $n final $d/y youtube_$name.mp4 2>/dev/null
  mv $d/f/$name.mp4 $OUTB/ 2>/dev/null; mv $d/y/youtube_$name.mp4 $OUTB/ 2>/dev/null
  ls $OUTB/$name.mp4 $OUTB/youtube_$name.mp4 || find / -name "$name.mp4" -newer batch4.sh 2>/dev/null | head
  overlays $name 1480; echo "DONE $name"; }
meme(){ m=$1; name=$2; for v in f y; do
  if [ $v = f ]; then O="Follow for a daily English fix"; else O="Subscribe for a daily English fix"; fi
  d=/home/claude/reel/meme3/$name; export MEME=$m OUTRO="$O"
  N=$(python3 meme3.py sound 2>/dev/null | tail -1); H=$((N/2))
  python3 meme3.py part 0 $H 0 2>/dev/null & python3 meme3.py part $H $N 1 2>/dev/null & wait
  (cd $d && printf "file 'part0.mp4'\nfile 'part1.mp4'\n" > list.txt && ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy v.mp4 && \
   ffmpeg -y -loglevel error -i v.mp4 -i music.wav -map 0:v -map 1:a -c:v copy -af "$AF" -c:a aac -b:a 256k -shortest -movflags +faststart $OUTB/$([ $v = y ] && echo youtube_)$name.mp4)
  done; unset MEME OUTRO; overlays $name 400; echo "DONE $name"; }
meme openlight 2026-12-10-open-the-light-meme
meme peopleis 2026-12-11-people-is-meme
meme livingsince 2026-12-12-living-since-meme
meme metoo 2026-12-13-me-neither-meme
prem makedo 2026-12-09-make-do-quiz
prem affect 2026-12-10-affect-effect-quiz
prem inonat 2026-12-11-in-on-at-quiz
prem muchmany 2026-12-12-much-many-quiz
prem saytell 2026-12-13-say-tell-quiz
prem loseloose 2026-12-14-lose-loose-quiz
prem triptravel 2026-12-15-trip-travel-quiz
echo ALLDONE

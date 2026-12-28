for f in "$@"; do n=$(node -e "console.log(Math.round(require('./$f.cjs').TOT*60))"); h=$((n/2)); export F=$f
node render2.cjs 0 $h ${f}_a.mp4 & node render2.cjs $h $n ${f}_b.mp4 & wait
printf "file '${f}_a.mp4'\nfile '${f}_b.mp4'\n" > $f.txt
ffmpeg -y -v error -f concat -safe 0 -i $f.txt -i $f.wav -map 0:v -map 1:a -c:v copy -af "volume=2dB,alimiter=limit=0.8:level=disabled" -ar 44100 -c:a aac -b:a 256k -movflags +faststart leo_${f}_story.mp4 && echo "$f done $(date +%T) $(ffprobe -v error -show_entries format=duration -of csv=p=0 leo_${f}_story.mp4)" >> all.log
done; echo FINISHED >> all.log

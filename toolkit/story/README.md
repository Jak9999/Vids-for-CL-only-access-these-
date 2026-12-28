# Leo story kit (smooth 60 fps animation)
- rig.cjs: drawing helpers. cast.cjs: characters (leo, maya, tom, gran, bull, santa, lord) with spring physics.
- xmas.cjs: the Christmas story (scenes, timing, props). Copy it to start a new story.
- st.cjs: check frames `node st.cjs OUT.jpg WIDTH COLS t1 t2 ...`. render.cjs: `node render.cjs startFrame endFrame out.mp4` (run two halves together).
- audio.py: sound (needs ../music_kit.py and bed.npy from ../music_bed.py). subscribe60.py: 60 fps Subscribe/Follow button.
Setup: `npm i @napi-rs/canvas`, Poppins font, ffmpeg.

## Newer, faster way (Dec 28)
kit.cjs holds shared props, poses, text and the `film()` helper. Each story is one file: bored, leg, gift, choco.
Check frames: `F=leg node st2.cjs OUT.jpg WIDTH COLS t1 t2 ...`. Sound: `python3 mixer.py leg`. Render: `bash all.sh leg gift`.

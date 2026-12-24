"""Overlay an animated red YouTube-style Subscribe button (3.0-6.6 s) onto finished Shorts.
Usage: python3 subscribe.py IN.mp4 OUT.mp4 | python3 subscribe.py still T OUT.png"""
import sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 60
import os
T0, DUR = float(os.environ.get("SUB_T0", 3.0)), 3.6
STYLE = os.environ.get("SUB_STYLE", "yt")
STY = {"yt": dict(name="IELTS with Teacher Jak", handle="@IELTSwithTeacherJak", on=(255, 0, 0), txt=("SUBSCRIBE", "Subscribed"), bell=True),
       "ig": dict(name="ieltswithteacherjak", handle="Teacher Jak \u00b7 IELTS & English", on=(0, 149, 246), txt=("Follow", "Following"), bell=False),
       "tt": dict(name="ielts.with.teacher.jak", handle="Teacher Jak \u00b7 daily English", on=(254, 44, 85), txt=("Follow", "Following"), bell=False),
       "fb": dict(name="IELTS with Teacher Jak", handle="Daily English tips", on=(8, 102, 255), txt=("Follow", "Following"), bell=False)}[STYLE]
CX, CY = 500, int(os.environ.get("SUB_Y", 1530))   # x keeps clear of the Shorts right-hand buttons
FD = "/usr/share/fonts/truetype/google-fonts/"
def F(w, s): return ImageFont.truetype(FD + f"Poppins-{w}.ttf", s)
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10, 10), ch, font=EMO, embedded_color=True)
    return im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)
HAND = emoji("\U0001F446", 92); BELL = emoji("\U0001F514", 40)
AV = Image.open("/home/claude/face/avatar_smile.png").convert("RGBA").resize((104, 104), Image.LANCZOS)

def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x): x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def prog(t, a, d): return clamp((t - a) / d)

CW, CH_ = 880, 150
def card(done):
    im = Image.new("RGBA", (CW + 80, CH_ + 80), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((40, 52, 40 + CW, 52 + CH_), 40, fill=150)
    im.paste((5, 3, 20, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((40, 40, 40 + CW, 40 + CH_), 40, fill=(18, 14, 38, 235), outline=(255, 255, 255, 60), width=2)
    im.paste(AV, (66, 40 + (CH_ - 104) // 2), AV)
    d.text((190, 40 + 50), STY["name"], font=F("Bold", 30), fill=(255, 255, 255), anchor="lm")
    d.text((190, 40 + 98), STY["handle"], font=F("Regular", 25), fill=(190, 186, 220), anchor="lm")
    return im
CARD = card(False)
def button(done, press):
    txt = STY["txt"][1] if done else STY["txt"][0]; f = F("Bold", 29 if done else 32)
    bw = 236 if not done else 252; bh = 82
    im = Image.new("RGBA", (bw + 20, bh + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 10 + bw, 10 + bh), bh // 2, fill=(236, 236, 240) if done else STY["on"])
    x = 10 + bw / 2 + (20 if done and STY["bell"] else 0)
    d.text((x, 10 + bh / 2), txt, font=f, fill=(15, 15, 15) if done else (255, 255, 255), anchor="mm")
    if press != 1: im = im.resize((int(im.width * press), int(im.height * press)), Image.LANCZOS)
    return im

def overlay(t):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a_in = back(prog(t, 0, .4)); a_out = ease(prog(t, DUR - .4, .4))
    vis = clamp(t / .15) * (1 - a_out)
    if vis <= 0: return im
    dy = (1 - a_in) * 160 + a_out * 160
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay.paste(CARD, (CX - CARD.width // 2, int(CY - CARD.height // 2 + dy)), CARD)
    done = t >= 1.5
    press = 1 - .08 * math.sin(clamp((t - 1.35) / .25) * math.pi) if 1.35 <= t < 1.6 else 1
    b = button(done, press); bx = CX + CW // 2 - 150; by = CY + dy
    # ripple on tap
    rk = prog(t, 1.45, .5)
    if 0 < rk < 1:
        d = ImageDraw.Draw(lay); r = 40 + 120 * ease(rk)
        d.ellipse((bx - r, by - r, bx + r, by + r), outline=(255, 255, 255, int(180 * (1 - rk))), width=6)
    lay.paste(b, (int(bx - b.width / 2), int(by - b.height / 2)), b)
    if done and STY["bell"]:
        bk = prog(t, 1.55, .9); ang = 22 * math.sin(bk * 6 * math.pi) * (1 - bk)
        bl = BELL.rotate(ang, resample=Image.BICUBIC, expand=True)
        lay.paste(bl, (int(bx - 92 - bl.width / 2), int(by - bl.height / 2)), bl)
    # hand: glides in, taps, leaves
    hk = ease(prog(t, .55, .7)); hl = ease(prog(t, 2.2, .5))
    if hk > 0 and hl < 1:
        hx = bx + 30 + (1 - hk) * 260 + hl * 260; hy = by + 40 + (1 - hk) * 260 + hl * 200
        if 1.3 <= t < 1.6: hy -= 14 * math.sin(clamp((t - 1.3) / .3) * math.pi)
        h_ = HAND.copy(); h_.putalpha(h_.getchannel("A").point(lambda p: int(p * (1 - hl))))
        lay.paste(h_, (int(hx - 30), int(hy - 10)), h_)
    if vis < 1: lay.putalpha(lay.getchannel("A").point(lambda p: int(p * vis)))
    im.alpha_composite(lay); return im

def sfx(path):
    SR = 48000; n = int(DUR * SR); s = np.zeros(n)
    def add(sig, t0): i = int(t0 * SR); s[i:i + len(sig)] += sig[: n - i]
    t = np.arange(int(.03 * SR)) / SR; add(np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 160) * .25, 1.45)   # tap
    for m, dt in ((88, 0), (93, .09)):
        t = np.arange(int(.8 * SR)) / SR; f = 440 * 2 ** ((m - 69) / 12)
        add(np.sin(2 * np.pi * f * t + .5 * np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t * 6)) * np.exp(-t * 4) * .12, 1.6 + dt)   # ding
    from scipy.io import wavfile
    wavfile.write(path, SR, (np.stack([s, s], 1) * 32767).astype(np.int16))

if __name__ == "__main__":
    if sys.argv[1] == "still":
        t = float(sys.argv[2]); bg = Image.open(sys.argv[4]).convert("RGBA") if len(sys.argv) > 4 else Image.new("RGBA", (W, H), (40, 30, 90, 255))
        bg.alpha_composite(overlay(t)); bg.convert("RGB").save(sys.argv[3]); sys.exit()
    src, out = sys.argv[1], sys.argv[2]; tmp = out[:-4] + ".tmp.mp4"; sfx("/tmp/sub_sfx.wav")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-i", src,
                          "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "/tmp/sub_sfx.wav",
                          "-filter_complex", f"[1:v]setpts=PTS+{T0}/TB[o];[0:v][o]overlay=eof_action=pass:format=auto[v];"
                                             f"[2:a]adelay={int(T0 * 1000)}|{int(T0 * 1000)}[s];[0:a][s]amix=inputs=2:duration=first:normalize=0[a]",
                          "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                          "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(overlay(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        import os; os.rename(tmp, out)

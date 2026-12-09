"""Chat-style meme template: a phone text conversation with a 'red pen' correction, then THE FIX card and outro.
Usage: python3 meme_chat.py NAME stills T1,T2,...  |  python3 meme_chat.py NAME render OUT.mp4  (OUTRO env sets the outro line)"""
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FD = "/usr/share/fonts/truetype/google-fonts/"
def F(w, s): return ImageFont.truetype(FD + f"Poppins-{w}.ttf", s)
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
PURP_D, PURP, PURP_L, LAV = (38, 28, 92), (83, 64, 190), (127, 119, 221), (226, 220, 250)
NAVY, WHITE, PINK, RED, GRN, AMB = (26, 22, 58), (255, 255, 255), (245, 120, 160), (226, 60, 70), (60, 190, 130), (255, 196, 80)
OUTRO = os.environ.get("OUTRO", "Follow for a daily English fix")

CFGS = {
 "untilby": dict(
    hook="POV: texting your new boss", contact="Sarah", role="Manager",
    msgs=[(0.0, "L", "Hi! Can you send me the report today?"),
          (2.0, "R", "Sure! I will send it until 5 pm"),
          (3.7, "L", "Until 5?? So you'll keep sending it all day?"),
          (5.0, "R", "Yes! Until 5 pm!")],
    mark=(1, "until"), mark_t=5.9,
    later="2 hours later", later_t=6.7,
    after=[(7.2, "L", "Why is my inbox full of reports??"), (8.3, "R", "emoji:\U0001F62D")],
    fix_title="BY or UNTIL?",
    fix=[("by 5 pm", "= no later than 5 (a deadline)", "I'll send it by 5 pm."),
         ("until 5 pm", "= all the time up to 5", "I'll work until 5 pm.")],
    save="for your next email", out="2026-12-xx-until-by-chat-meme"),
}
NAME = sys.argv[1]; C = CFGS[NAME]
FIX_T = 9.4; OUT_T = 14.2; TOTAL = 17.4

def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x): x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def prog(t, a, d): return clamp((t - a) / d)
def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10, 10), ch, font=EMO, embedded_color=True)
    return im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)
AV = {k: Image.open(f"/home/claude/face/avatar_{k}.png").convert("RGBA") for k in ("smile", "wink")}
def avatar(k, d): return AV[k].resize((d, d), Image.LANCZOS)

# ---------- static layers ----------
def make_bg():
    bg = Image.new("RGB", (W, H), PURP_D); d = ImageDraw.Draw(bg)
    for i in range(H):
        f = i / H; d.line([(0, i), (W, i)], fill=tuple(int(PURP_D[j] * (1 - f) + (60, 40, 140)[j] * f) for j in range(3)))
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse((-200, 300, 900, 1400), fill=90)
    bg.paste((127, 119, 221), (0, 0), glow.filter(ImageFilter.GaussianBlur(160)))
    rng = np.random.default_rng(3)
    for _ in range(70):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1, 3)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 190, 255))
    return bg.convert("RGBA")
BG = make_bg()
PX0, PY0, PX1, PY1 = 70, 260, 1010, 1800          # phone
SX0, SY0, SX1, SY1 = PX0 + 22, PY0 + 22, PX1 - 22, PY1 - 22   # screen
HEAD_H = 175
def make_phone():
    ph = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ph)
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((PX0, PY0 + 30, PX1, PY1 + 30), 90, fill=170)
    ph.paste((8, 5, 25, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(30)))
    d.rounded_rectangle((PX0, PY0, PX1, PY1), 90, fill=(16, 14, 30))
    scr = Image.new("RGBA", (SX1 - SX0, SY1 - SY0), (236, 232, 248, 255)); sd = ImageDraw.Draw(scr)
    for yy in range(0, scr.height, 90):                     # faint chat-wallpaper doodles
        for xx in range((yy // 90 % 2) * 45, scr.width, 90):
            sd.ellipse((xx, yy, xx + 10, yy + 10), fill=(222, 216, 242))
    sd.rectangle((0, 0, scr.width, HEAD_H), fill=WHITE); sd.line((0, HEAD_H, scr.width, HEAD_H), fill=(220, 214, 238), width=2)
    sd.line((40, 100, 62, 77), fill=PURP, width=7); sd.line((40, 100, 62, 123), fill=PURP, width=7)
    sd.ellipse((90, 55, 180, 145), fill=PINK); sd.text((135, 100), C["contact"][0], font=F("Bold", 46), fill=WHITE, anchor="mm")
    sd.text((205, 82), f"{C['contact']} ({C['role']})", font=F("Bold", 38), fill=NAVY, anchor="lm")
    m = Image.new("L", scr.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, scr.width - 1, scr.height - 1), 70, fill=255)
    ph.paste(scr, (SX0, SY0), m)
    d.rounded_rectangle((W // 2 - 110, PY0 + 22, W // 2 + 110, PY0 + 58), 18, fill=(16, 14, 30))   # notch
    return ph
PHONE = make_phone()

def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if f.getlength(t) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines
BF = F("Medium", 46); MAXW = 700
def bubble(side, text):
    if text.startswith("emoji:"):
        e = emoji(text[6:], 130); im = Image.new("RGBA", (e.width + 20, e.height + 20), (0, 0, 0, 0)); im.paste(e, (10, 10), e); return im, None
    lines = wrap(text, BF, MAXW); lh = 62
    w = int(max(BF.getlength(l) for l in lines)) + 64 + (44 if side == "R" else 0); h = lh * len(lines) + 46
    im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fill = WHITE if side == "L" else PURP_L; fg = NAVY if side == "L" else WHITE
    s = Image.new("L", im.size, 0); ImageDraw.Draw(s).rounded_rectangle((15, 21, 15 + w, 21 + h), 34, fill=60)
    im.paste((40, 30, 90), (0, 0), s.filter(ImageFilter.GaussianBlur(6)))
    d.rounded_rectangle((15, 15, 15 + w, 15 + h), 34, fill=fill)
    pos = {}
    for i, l in enumerate(lines):
        y = 15 + 23 + i * lh; d.text((15 + 32, y), l, font=BF, fill=fg)
        for word in l.split():
            if word.strip("?!.,") not in pos:
                idx = l.find(word); pos[word.strip("?!.,")] = (15 + 32 + BF.getlength(l[:idx]), y, BF.getlength(word.strip("?!.,")))
    if side == "R":    # double tick
        x, y = 15 + w - 52, 15 + h - 24
        for o in (0, 14): d.line((x + o, y, x + 8 + o, y + 8, x + 22 + o, y - 8), fill=(220, 240, 255), width=4)
    return im, pos
BUBS = [bubble(s, t) for _, s, t in C["msgs"]] ; ABUBS = [bubble(s, t) for _, s, t in C["after"]]

def chat_layer(t):
    """returns the screen content image for time t (stacked from top, scrolls up when full)"""
    items = [(mt, s, BUBS[i]) for i, (mt, s, _) in enumerate(C["msgs"])]
    items += [(C["later_t"], "D", None)] + [(mt, s, ABUBS[i]) for i, (mt, s, _) in enumerate(C["after"])]
    vis = [(mt, s, b) for mt, s, b in items if t >= mt - .45 or mt == 0]
    # typing indicator before each message
    nxt = [(mt, s) for mt, s, b in items if mt - .45 <= t < mt and s != "D"]
    y = SY0 + HEAD_H + 40; placed = []
    for mt, s, b in vis:
        if t < mt:   # typing dots placeholder
            continue
        if s == "D":
            placed.append((mt, s, None, y)); y += 100; continue
        placed.append((mt, s, b, y)); y += b[0].height + 10
    if nxt:
        placed.append((nxt[0][0], "T" + nxt[0][1], None, y)); y += 110
    scroll = max(0, y - (SY1 - 60))
    return placed, scroll

def render_frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    # hook pill (visible from frame 0)
    hf = F("Bold", 46); hw = hf.getlength(C["hook"]) + 80
    hk = 1 if t < .05 else ease(prog(t, 0, .3))
    d.rounded_rectangle((W / 2 - hw / 2, 120, W / 2 + hw / 2, 210), 45, fill=PINK); d.text((W / 2, 165), C["hook"], font=hf, fill=WHITE, anchor="mm")
    im.alpha_composite(PHONE)
    # status line under the contact name
    typing_l = any(mt - .45 <= t < mt and s == "L" for mt, s, _ in C["msgs"] + C["after"])
    d.text((SX0 + 205, SY0 + 130), "typing…" if typing_l else "online", font=F("Medium", 28), fill=GRN if not typing_l else PURP_L, anchor="lm")
    placed, scroll = chat_layer(t)
    clip = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for mt, s, b, y in placed:
        y -= scroll
        if y < SY0 + HEAD_H - 200: continue
        k = 1 if mt == 0 else back(prog(t, mt, .3))
        if s == "D":
            cd = ImageDraw.Draw(clip); txt = C["later"]; f = F("Bold", 34); w = f.getlength(txt) + 60
            cd.rounded_rectangle((W / 2 - w / 2, y + 10, W / 2 + w / 2, y + 70), 30, fill=(200, 192, 232, int(255 * ease(prog(t, mt, .3)))))
            cd.text((W / 2, y + 40), txt, font=f, fill=(NAVY[0], NAVY[1], NAVY[2], int(255 * ease(prog(t, mt, .3)))), anchor="mm"); continue
        if s.startswith("T"):
            side = s[1]; cd = ImageDraw.Draw(clip); bx = SX0 + 30 if side == "L" else SX1 - 190
            cd.rounded_rectangle((bx, y + 10, bx + 160, y + 90), 40, fill=WHITE if side == "L" else PURP_L)
            for i in range(3):
                a = .5 + .5 * math.sin(t * 9 - i * .9)
                cd.ellipse((bx + 38 + i * 32 - 9, y + 50 - 9 - 6 * a, bx + 38 + i * 32 + 9, y + 50 + 9 - 6 * a), fill=(150, 140, 200) if side == "L" else WHITE)
            continue
        bim, pos = b
        if k < 1: bim = bim.resize((max(1, int(bim.width * k)), max(1, int(bim.height * k))), Image.LANCZOS)
        x = SX0 + 18 if s == "L" else SX1 - 18 - bim.width
        clip.alpha_composite(bim, (int(x), int(y)))
        # red-pen mark on the wrong word
        mi, word = C["mark"]
        if pos and b is BUBS[mi] and t >= C["mark_t"] and word in pos:
            px, py, pw = pos[word]; ox, oy = x + px, y + py; mk = prog(t, C["mark_t"], .45)
            cd = ImageDraw.Draw(clip); n = int(60 * mk)
            pts = [(ox + pw / 2 + (pw / 2 + 16) * math.cos(a), oy + 30 + 36 * math.sin(a)) for a in np.linspace(-2.4, -2.4 + 2 * math.pi * 1.08, 60)[:max(2, n)]]
            cd.line(pts, fill=RED, width=8, joint="curve")
            if mk >= 1:
                lk = ease(prog(t, C["mark_t"] + .45, .3)); lf = F("Bold", 36); lt = "wrong word!"
                lx, ly = ox + pw / 2 - lf.getlength(lt) / 2 - 22, oy - 70 - 10 * (1 - lk)
                cd.rounded_rectangle((lx, ly, lx + lf.getlength(lt) + 44, ly + 58), 29, fill=(RED[0], RED[1], RED[2], int(255 * lk)))
                cd.text((lx + 22, ly + 29), lt, font=lf, fill=(255, 255, 255, int(255 * lk)), anchor="lm")
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((SX0, SY0 + HEAD_H, SX1, SY1), 70, fill=255)
    im.paste(clip, (0, 0), Image.composite(clip.getchannel("A"), Image.new("L", (W, H), 0), m))
    # FIX card
    if t >= FIX_T:
        fk = ease(prog(t, FIX_T, .45)); dim = Image.new("RGBA", (W, H), (20, 12, 50, int(150 * fk))); im.alpha_composite(dim)
        card = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
        y0 = 420 + (1 - fk) * 600
        cd.rounded_rectangle((80, y0, W - 80, y0 + 1060), 60, fill=WHITE)
        cd.rounded_rectangle((W / 2 - 230, y0 - 50, W / 2 + 230, y0 + 50), 50, fill=GRN); cd.text((W / 2, y0), "THE FIX", font=F("Bold", 56), fill=WHITE, anchor="mm")
        cd.text((W / 2, y0 + 130), C["fix_title"], font=F("Bold", 64), fill=NAVY, anchor="mm")
        for i, (key, mean, ex) in enumerate(C["fix"]):
            kk = ease(prog(t, FIX_T + .6 + i * .9, .4)); yy = y0 + 260 + i * 360
            cd.rounded_rectangle((130, yy, W - 130, yy + 300), 40, fill=(244, 241, 252, int(255 * kk)))
            cd.text((180, yy + 60), key, font=F("Bold", 58), fill=(PURP[0], PURP[1], PURP[2], int(255 * kk)), anchor="lm")
            cd.text((180, yy + 135), mean, font=F("Medium", 38), fill=(NAVY[0], NAVY[1], NAVY[2], int(255 * kk)), anchor="lm")
            cd.ellipse((180, yy + 195, 236, yy + 251), fill=(GRN[0], GRN[1], GRN[2], int(255 * kk)))
            cd.line((193, yy + 223, 205, yy + 236, 225, yy + 208), fill=(255, 255, 255, int(255 * kk)), width=7)
            cd.text((256, yy + 223), ex, font=F("Bold", 44), fill=(NAVY[0], NAVY[1], NAVY[2], int(255 * kk)), anchor="lm")
        im.alpha_composite(card)
    # outro
    if t >= OUT_T:
        ok = ease(prog(t, OUT_T, .4)); im.alpha_composite(Image.new("RGBA", (W, H), (PURP_D[0], PURP_D[1], PURP_D[2], int(255 * ok))))
        if ok > .3:
            o = BG.copy(); od = ImageDraw.Draw(o)
            av = avatar("wink" if t > OUT_T + 1.3 else "smile", int(380 * back(prog(t, OUT_T + .2, .5))) or 1)
            od.ellipse((W / 2 - 215, 540 - 215, W / 2 + 215, 540 + 215), fill=PURP_L); o.alpha_composite(av, (int(W / 2 - av.width / 2), int(540 - av.height / 2)))
            od.text((W / 2, 880), "Save this", font=F("Bold", 110), fill=WHITE, anchor="mm")
            od.text((W / 2, 975), C["save"], font=F("Medium", 44), fill=LAV, anchor="mm")
            pf = F("Bold", 50); pw = pf.getlength(OUTRO) + 90
            od.rounded_rectangle((W / 2 - pw / 2, 1070, W / 2 + pw / 2, 1180), 55, fill=LAV); od.text((W / 2, 1125), OUTRO, font=pf, fill=NAVY, anchor="mm")
            od.text((W / 2, 1260), "@ieltswithteacherjak", font=F("Medium", 42), fill=LAV, anchor="mm")
            o.putalpha(int(255 * ok)); im.alpha_composite(o)
    return im.convert("RGB")

def music(out):
    sys.path.insert(0, "/home/claude/reel"); import music_kit
    ev = [(mt, "tick") for mt, _, _ in C["msgs"] + C["after"]] + [(C["mark_t"], "wrong"), (C["later_t"], "swish"), (FIX_T, "swish")]
    ev += [(FIX_T + .6 + i * .9, "right") for i in range(len(C["fix"]))] + [(OUT_T + 1.3, "wink")]
    music_kit.make(ev, TOTAL, out)

if __name__ == "__main__":
    mode = sys.argv[2]
    if mode == "stills":
        ts = [float(x) for x in sys.argv[3].split(",")]; ims = [render_frame(t).resize((360, 640)) for t in ts]
        c = Image.new("RGB", (360 * len(ims), 640)); [c.paste(m_, (i * 360, 0)) for i, m_ in enumerate(ims)]; c.save(f"/tmp/chat_{NAME}.png")
    elif mode == "render":
        out = sys.argv[3]; tmp = out[:-4] + ".v.mp4"; music("/tmp/chat_music.wav")
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * FPS)): p.stdin.write(render_frame(i / FPS).tobytes())
        p.stdin.close(); p.wait()
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", "/tmp/chat_music.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", "acompressor=threshold=-22dB:ratio=2.5:attack=10:release=150:makeup=3,alimiter=limit=0.8:level=disabled,volume=-1.5dB",
                        "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True)
        os.remove(tmp)

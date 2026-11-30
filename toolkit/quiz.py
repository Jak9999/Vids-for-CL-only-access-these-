"""Cartoon quiz Short: advice vs advise (2 questions, countdown, reveal, trick)."""
import os, sys, math
os.environ.setdefault("OUTRO", "Subscribe for a daily English fix")
_src = open("/home/claude/reel/meme2.py").read().rsplit('if __name__ == "__main__":', 1)[0]
exec(_src)

QS = [dict(n=1, sent=("Can I get some ", "?"), opts=["A. advice", "B. advise"], ans=0, word="advice", why="advice = noun (a thing)"),
      dict(n=2, sent=("Could you ", " me?"), opts=["A. advice", "B. advise"], ans=1, word="advise", why="advise = verb (an action)")]
QDUR, CD0, CDS, REV = 5.0, .45, .8, 2.85   # countdown starts at CD0, CDS per number, reveal at REV

def opt_pill(cv, cy, txt, state, k, rk):
    if k <= 0: return
    s = lerp(.5, 1, spring(k)) * (1 + (.06 * math.sin(clamp(rk / .35) * math.pi) if state == "right" else 0))
    fill = WHITE; tc = NAVY
    if state == "right": fill = mixc(WHITE, (214, 250, 232), clamp(rk * 3)); tc = mixc(NAVY, MINT_D, clamp(rk * 3))
    if state == "wrong": fill = mixc(WHITE, (255, 226, 232), clamp(rk * 3))
    cv.save(); cv.translate(540, cy); cv.scale(s, s); cv.saveLayerAlpha(None, int(255 * clamp(k * 3) * (1 - .35 * clamp(rk * 3) * (state == "wrong"))))
    rrect(cv, -350, -60, 350, 74, 50, P(NAVY, 60, blur=6)); rrect(cv, -350, -64, 350, 64, 50, P(fill))
    w = text(cv, txt, 0, 2, font("Bold", 62), tc)
    if state == "wrong" and rk > 0:
        kk = ease(rk / .3); cv.drawLine(-w / 2 - 14, 4, -w / 2 - 14 + (w + 28) * kk, 4, P((232, 70, 90), stroke=10))
    cv.restore(); cv.restore()
    if state == "right" and rk > 0: check_badge(cv, 540 + 330, cy - 40, back(prog(rk, .1, .35)))

def countdown(cv, t):
    for i, nnum in enumerate(("3", "2", "1")):
        st = CD0 + i * CDS
        if st <= t < st + CDS:
            p = (t - st) / CDS; cx, cy, r = 540, 1250, 92
            cv.drawCircle(cx, cy + 8, r, P(NAVY, 60, blur=6)); cv.drawCircle(cx, cy, r, P(WHITE))
            arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10), -90, 360 * (1 - p))
            cv.drawPath(arc, P(PINK, stroke=14))
            s = 1.25 - .25 * ease(p * 3); cv.save(); cv.translate(cx, cy); cv.scale(s, s); text(cv, nnum, 0, 4, font("Bold", 100), NAVY); cv.restore()

def qscene(q):
    def f(cv, t, gt):
        rk = t - REV
        flat_bg(cv, PURP, PURP_L, gt, 2)
        if rk > 0 and rk < .25: cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), P(MINT, 120 * (1 - rk / .25)))
        slab(cv, 540, 270, "POP QUIZ", font("Bold", 120), NAVY, WHITE, prog(t, -.4, .35) if q["n"] == 1 else prog(t, -.1, .35), -3)
        pill(cv, 540, 420, f"Question {q['n']}/2 · advice or advise?", font("Bold", 40), AMBER, NAVY, prog(t, -.2, .3))
        k = prog(t, -.3, .35); s = lerp(.6, 1, spring(k))
        cv.save(); cv.translate(540, 600); cv.scale(s, s); cv.saveLayerAlpha(None, int(255 * clamp(k * 3)))
        rrect(cv, -460, -82, 460, 96, 36, P(NAVY, 70, blur=7)); rrect(cv, -460, -86, 460, 86, 36, P(WHITE))
        fnt = font("Bold", 68); a, b = q["sent"]
        blank = q["word"] if rk > 0 else "_____"
        wa, wb, wm = fnt.measureText(a), fnt.measureText(b), fnt.measureText(blank)
        x0 = -(wa + wm + wb) / 2
        text(cv, a, x0, 0, fnt, NAVY, align="left")
        text(cv, blank, x0 + wa, 0, fnt, MINT_D if rk > 0 else (150, 150, 180), align="left")
        text(cv, b, x0 + wa + wm, 0, fnt, NAVY, align="left")
        cv.restore(); cv.restore()
        for i, o in enumerate(q["opts"]):
            state = None if rk <= 0 else ("right" if i == q["ans"] else "wrong")
            opt_pill(cv, 830 + i * 170, o, state, prog(t, -.15 + i * .1, .35), max(0, rk))
        if rk <= 0:
            countdown(cv, t)
            mood = "nervous"
        else:
            kk = ease(prog(rk, .35, .4)); s2 = lerp(.7, 1, spring(prog(rk, .35, .5)))
            cv.save(); cv.translate(540, 1240); cv.scale(s2, s2)
            rrect(cv, -400, -58, 400, 70, 40, P(NAVY, 60 * kk, blur=6)); rrect(cv, -400, -62, 400, 62, 40, P(NAVY, 255 * kk))
            text(cv, q["why"], 0, 2, font("Bold", 52), AMBER, 255 * kk); cv.restore()
            confetti(cv, rk - .1, 7 + q["n"], 540, 760)
            mood = "happy"
        learner(cv, 540, 1640, .55, t, mood)
        if rk <= 0:
            for i in range(3):
                ph = (t * .8 + i / 3) % 1; text(cv, "?", 360 + i * 180 + 20 * math.sin(t * 3 + i), 1430 - 90 * ph, font("Bold", 70), AMBER, 255 * math.sin(ph * math.pi))
        if q["n"] == 1 and t > QDUR - .3: speedlines(cv, prog(t, QDUR - .3, .3))
    return f

def trick(cv, t, gt):
    flat_bg(cv, MINT, (134, 238, 198), gt, 3)
    slab(cv, 540, 330, "THE TRICK", font("Bold", 130), NAVY, WHITE, prog(t, .05, .35), -3)
    for i, (wd, letter, role, col) in enumerate([("advi", "c", "e = a thing (noun)", PINK), ("advi", "s", "e = to do it (verb)", PURP)]):
        kk = prog(t, .5 + i * .45, .4)
        if kk <= 0: continue
        s = lerp(.5, 1, spring(kk)); cy = 560 + i * 190
        cv.save(); cv.translate(540, cy); cv.scale(s, s); cv.saveLayerAlpha(None, int(255 * clamp(kk * 3)))
        rrect(cv, -440, -66, 440, 80, 46, P(NAVY, 60, blur=6)); rrect(cv, -440, -70, 440, 70, 46, P(WHITE))
        f1 = font("Bold", 60); parts = [(wd, NAVY), (letter, col), (role, NAVY)]
        tot = sum(f1.measureText(p) for p, _ in parts); x = -tot / 2
        for p, c in parts:
            if p == letter:
                rrect(cv, x - 6, -44, x + f1.measureText(p) + 6, 44, 12, P(col, 60))
            x += text(cv, p, x, 0, f1, c, align="left")
        cv.restore(); cv.restore()
    k = ease(prog(t, 1.5, .4))
    text(cv, "Sound: advi-CE /s/ · advi-SE /z/", 540, 960 + (1 - k) * 20, font("Bold", 50), NAVY, 255 * k)
    k2 = ease(prog(t, 1.9, .4))
    text(cv, "Comment your score: 0/2, 1/2 or 2/2", 540, 1060 + (1 - k2) * 20, font("Medium", 44), NAVY, 255 * k2)
    pop = back(prog(t, 1.2, .5))
    jak(cv, 540, 1600 + (1 - pop) * 400, .58, gt, mouth="grin", blink=blink_at(t))
    if t > 3.1: speedlines(cv, prog(t, 3.1, .3))

SCENES = [(qscene(QS[0]), QDUR), (qscene(QS[1]), QDUR), (trick, 3.4), (sD, 3.6)]
STARTS = np.cumsum([0] + [d for _, d in SCENES])[:-1]; TOTAL = sum(d for _, d in SCENES)

def qsound(out):
    sys.path.insert(0, "/home/claude/reel"); import music_kit as mk
    from scipy.io import wavfile
    SR = mk.SR; bed = np.load("/home/claude/reel/bed.npy").astype(np.float64); n = int(TOTAL * SR)
    sfx = np.zeros(len(bed))
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(len(sfx), i + len(sig))
        if 0 <= i < len(sfx): sfx[i:j] += sig[: j - i] * g
    def bellseq(t0, notes, g=.13, dt=.07):
        for k, m in enumerate(notes): add(mk.bell(m, .9), t0 + k * dt, g)
    def tick(t0, g=.12, f=1000): tt = mk.T(.06); add(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 70), t0, g)
    def popsnd(t0): tt = mk.T(.12); f = 500 + 1400 * tt / .12; add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 30), t0, .2)
    def thump(t0, g=.55): tt = mk.T(.35); f = 55 + 120 * np.exp(-tt * 30); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 10), t0, g)
    def wrong(t0):
        for m, dt in ((62, 0), (58, .14)): tt = mk.T(.35); add(np.sin(2 * np.pi * mk.hz(m) * tt) * np.exp(-tt * 9), t0 + dt, .18)
    a, b, c, d = STARTS
    thump(a + .02, .5)
    for s0 in (a, b):
        popsnd(s0 + .05)
        for i in range(3): tick(s0 + CD0 + i * CDS, .14, 1100 - i * 120)
        bellseq(s0 + REV, [76, 79, 84, 88], .13, .06); wrong(s0 + REV + .1); popsnd(s0 + REV + .4)
    thump(c + .05)
    for i in range(2): popsnd(c + .5 + i * .45)
    popsnd(c + 1.2)
    popsnd(d + .1); bellseq(d + 1.5, [84, 88, 91, 96], .12)
    mix = (bed * .85 + sfx)[:n]; fi = int(.3 * SR); mix[:fi] *= np.linspace(0, 1, fi)
    fo = int(1.2 * SR); mix[-fo:] *= np.linspace(1, 0, fo); mix /= np.max(np.abs(mix)) * 1.12
    L = mix.copy(); R = mix.copy(); dd = int(.015 * SR); R[dd:] = .75 * mix[:-dd] + .25 * mix[dd:]
    wavfile.write(out, SR, (np.stack([L, R], 1) * 32767).astype(np.int16))

if __name__ == "__main__":
    out = "/home/claude/reel/quiz"; os.makedirs(out, exist_ok=True)
    m = sys.argv[1]
    if m == "stills":
        from PIL import Image
        ts = [float(x) for x in sys.argv[2].split(",")]
        ims = [Image.fromarray(draw(t)[:, :, [2, 1, 0]]).resize((270, 480)) for t in ts]
        c = Image.new("RGB", (270 * len(ims), 480)); [c.paste(im, (i * 270, 0)) for i, im in enumerate(ims)]; c.save(f"{out}/contact.png")
    elif m == "part":
        render(int(sys.argv[2]), int(sys.argv[3]), f"{out}/part{sys.argv[4]}.mp4")
    elif m == "sound":
        qsound(f"{out}/music.wav"); print(int(round(TOTAL * FPS)))

"""Landscape (1920x1080) long-form Teacher Jak video, synced to a Kokoro voiceover timeline.
Usage: python3 long.py still GT OUT.png | render SCENE_IDX OUTDIR | audio OUTDIR | final OUTDIR OUTFILE"""
import os, sys, json, math, subprocess
import numpy as np, skia, soundfile as sf
sys.path.insert(0, "/home/claude/reel")
import cartoon as cx
from cartoon import (P, C, font, text, rrect, clamp, ease, eio, back, spring, prog, lerp, mixc, jak, shards, burst_lines,
                     confetti, check_badge, slab, pill, NAVY, PURP, PURP_L, PURP_D, LILAC, LILAC_D, WHITE, MINT, MINT_D, PINK,
                     AMBER, TEAL)

W, H, FPS = 1920, 1080, 30
TTS = os.environ.get("TTS", "/home/claude/tts")
TL = json.load(open(f"{TTS}/timeline.json")); TOTAL = TL["total"]; LINES = TL["lines"]
S = {l["key"]: l["start"] for l in LINES}; D = {l["key"]: l["dur"] for l in LINES}
def E(k): return S[k] + D[k]
RED = (232, 84, 84); BG1 = (58, 46, 140); BG2 = (74, 60, 168)

# ---------- scene boundaries ----------
order = []
for l in LINES:
    if not order or order[-1] != l["scene"]: order.append(l["scene"])
first = {s: min(l["start"] for l in LINES if l["scene"] == s) for s in order}
last = {s: max(l["start"] + l["dur"] for l in LINES if l["scene"] == s) for s in order}
BOUND = [0.0] + [(last[a] + first[b]) / 2 for a, b in zip(order, order[1:])] + [TOTAL]

# ---------- voice envelope (per frame) ----------
_v, _sr = sf.read(f"{TTS}/voice.wav")
NF = int(math.ceil(TOTAL * FPS)) + 2
ENV = np.zeros(NF)
for i in range(NF):
    seg = _v[int(i / FPS * _sr): int((i + 1) / FPS * _sr)]
    if len(seg): ENV[i] = np.sqrt(np.mean(seg ** 2))
ENV = np.convolve(ENV, [.25, .5, .25], "same"); ENV /= np.percentile(ENV[ENV > 0.005], 90) + 1e-9
def env(gt): return float(ENV[min(NF - 1, max(0, int(gt * FPS)))])
def mouth(gt):
    e = env(gt)
    return "o" if e > .62 else "grin" if e > .28 else "smile"

# ---------- photo avatar ----------
AVI = {k: skia.Image.open(f"/home/claude/face/avatar_{k}.png") for k in ("smile", "wink")}
def photo(cv, x, y, d, which="smile", a=255, gt=0, talk=True):
    if d < 4 or a <= 0: return
    e = env(gt) if talk else 0
    cv.drawCircle(x, y, d / 2 + 36 + 20 * math.sin(gt * 2.2), P(PURP_L, a * .35, blur=30))
    cv.drawCircle(x, y, d / 2 + 14 + 22 * min(1.2, e), P(LILAC, a * (.25 + .4 * min(1, e)), stroke=8))
    img = AVI[which]; p = skia.Paint(AntiAlias=True); p.setAlphaf(a / 255)
    cv.drawImageRect(img, skia.Rect.MakeXYWH(x - d / 2, y - d / 2, d, d), skia.SamplingOptions(skia.FilterMode.kLinear), p)

# ---------- helpers ----------
def fit(s, w, mx, maxw):
    sz = mx
    while sz > 24 and font(w, sz).measureText(s) > maxw: sz -= 2
    return font(w, sz)
def vis(gt, a, b, f=.25): return clamp((gt - a) / f) * clamp((b - gt) / f)
def card(cv, cx_, cy, w, h, k, fill=WHITE, a=255, rad=40):
    if k <= 0 or a <= 0: return False
    s = lerp(.6, 1, spring(k)); al = a * clamp(k * 3)
    cv.save(); cv.translate(cx_, cy); cv.scale(s, s); cv.saveLayerAlpha(None, int(al))
    rrect(cv, -w / 2, -h / 2 + 16, w / 2, h / 2 + 16, rad, P(NAVY, 80, blur=10))
    rrect(cv, -w / 2, -h / 2, w / 2, h / 2, rad, P(fill))
    return True
def endcard(cv): cv.restore(); cv.restore()
def xmark(cv, x, y, k, r=56):
    if k <= 0: return
    rr = r * back(k); cv.drawCircle(x, y + 6, rr, P(NAVY, 60, blur=6)); cv.drawCircle(x, y, rr, P(RED))
    if k > .4:
        q = rr * .38; cv.drawLine(x - q, y - q, x + q, y + q, P(WHITE, stroke=rr * .2)); cv.drawLine(x - q, y + q, x + q, y - q, P(WHITE, stroke=rr * .2))
def lbubble(cv, x, y, txt, f, k, gt, shatter_at=None, fg=NAVY, fill=WHITE):
    """speech bubble with a tail pointing left (towards Jak)"""
    w = f.measureText(txt) + 120; h = 190
    if shatter_at is not None and gt >= shatter_at:
        shards(cv, gt - shatter_at, 7, x, y, w, h, [WHITE, LILAC, PINK, LILAC_D], n=80, power=.9); return
    if k <= 0: return
    s = lerp(.3, 1, spring(k)); wob = 2.5 * math.sin(gt * 3)
    cv.save(); cv.translate(x, y); cv.rotate(wob * (1 - clamp(k))); cv.scale(s, s); cv.saveLayerAlpha(None, int(255 * clamp(k * 3)))
    rrect(cv, -w / 2, -h / 2 + 16, w / 2, h / 2 + 16, 60, P(NAVY, 70, blur=10))
    tl = skia.Path(); tl.moveTo(-w / 2 + 6, 10); tl.lineTo(-w / 2 - 70, 60); tl.lineTo(-w / 2 + 6, 60); tl.close(); cv.drawPath(tl, P(fill))
    rrect(cv, -w / 2, -h / 2, w / 2, h / 2, 60, P(fill)); text(cv, txt, 0, 4, f, fg)
    cv.restore(); cv.restore()
def chip(cv, x, y, txt, k, bg, fg, strike=0.0, size=58):
    if k <= 0: return
    f = font("Bold", size); w = f.measureText(txt) + 80; h = size + 56; s = lerp(.4, 1, spring(k))
    cv.save(); cv.translate(x, y); cv.scale(s, s); cv.saveLayerAlpha(None, int(255 * clamp(k * 3)))
    rrect(cv, -w / 2, -h / 2 + 10, w / 2, h / 2 + 10, h / 2, P(NAVY, 70, blur=6)); rrect(cv, -w / 2, -h / 2, w / 2, h / 2, h / 2, P(bg))
    text(cv, txt, 0, 2, f, fg)
    if strike > 0:
        tw = f.measureText(txt); cv.drawLine(-tw / 2 - 10, 2, -tw / 2 - 10 + (tw + 20) * ease(strike), 2, P(RED, stroke=10))
    cv.restore(); cv.restore()
def type_line(cv, x, y, s, f, gt, t0, cps=24, col=WHITE, hi=(), hi_cols=(), hi_k=()):
    """left-to-right typewriter centred at x; hi = substrings to highlight behind"""
    full = f.measureText(s); x0 = x - full / 2
    for sub, col_, k in zip(hi, hi_cols, hi_k):
        if k <= 0 or sub not in s: continue
        a = x0 + f.measureText(s[: s.index(sub)]); b = a + f.measureText(sub)
        rrect(cv, a - 10, y - f.getSize() * .62, a - 10 + (b - a + 20) * ease(k), y + f.getSize() * .5, 14, P(col_, 210))
    n = max(0, min(len(s), int((gt - t0) * cps)))
    if n: cv.drawString(s[:n], x0, y - (f.getMetrics().fAscent + f.getMetrics().fDescent) / 2, f, P(col))
    return n
def zzz(cv, x, y, gt, k):
    if k <= 0: return
    for i in range(3):
        ph = (gt * .6 + i / 3) % 1
        text(cv, "Z", x + 50 * ph + i * 10, y - 140 * ph, font("Bold", 46 + 22 * i), WHITE, 255 * k * math.sin(ph * math.pi))
def clock(cv, x, y, r, gt, k):
    if k <= 0: return
    s = back(k); cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawCircle(0, 6, r, P(NAVY, 70, blur=5)); cv.drawCircle(0, 0, r, P(WHITE)); cv.drawCircle(0, 0, r, P(NAVY, stroke=8))
    a = gt * 4; cv.drawLine(0, 0, r * .62 * math.sin(a), -r * .62 * math.cos(a), P(PINK, stroke=8)); cv.drawLine(0, 0, 0, -r * .45, P(NAVY, stroke=8))
    cv.restore()

# ---------- world ----------
rng = np.random.default_rng(11)
DOTS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(160, 420), rng.uniform(0, 6)) for _ in range(7)]
DASH = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(-40, 40), rng.uniform(20, 70), rng.uniform(0, 180)) for _ in range(26)]
def background(cv, gt):
    cv.clear(C(BG1))
    for x, y, r, ph in DOTS: cv.drawCircle(x + 40 * math.sin(gt * .3 + ph), y + 30 * math.cos(gt * .25 + ph), r, P(BG2))
    for x, y, vx, vy, ang in DASH:
        xx = (x + gt * vx) % W; yy = (y - gt * vy) % H
        cv.save(); cv.translate(xx, yy); cv.rotate(ang + gt * 20); rrect(cv, -22, -6, 22, 6, 6, P(WHITE, 70)); cv.restore()
    cv.drawRect(skia.Rect.MakeLTRB(0, H - 120, W, H), P(PURP_D, 255))
    cv.drawRect(skia.Rect.MakeLTRB(0, H - 124, W, H - 112), P(PURP_L, 255))

def talker(cv, gt, x=470, y=420, s=.62, **kw):
    blink = 1.0 if (gt % 3.3) < .12 else 0.0
    bob = 6 * min(1, env(gt)) * math.sin(gt * 14)
    args = dict(look=(.35, 0), mouth=mouth(gt), blink=blink); args.update(kw)
    jak(cv, x, y + bob, s, gt, **args)

def header(cv, gt, label, t0, col=PINK, fg=WHITE):
    pill(cv, 1260, 120, label, font("Bold", 48), col, fg, prog(gt, t0, .5))

# ---------- scenes ----------
def sc_hook(cv, gt):
    talker(cv, gt, wave=gt if gt < 2.2 else None, brow=.4 * clamp((gt - 3) / .3) * clamp((5 - gt) / .3))
    k1 = prog(gt, S["h1"] + .15, .5); slab(cv, 1260, 300, "3 TINY MISTAKES", font("Bold", 110), PINK, WHITE, k1, -3)
    a = ease(prog(gt, S["h1"] + 1.6, .4)); text(cv, "could be stealing your", 1260, 470 + (1 - a) * 20, font("Medium", 62), WHITE, 255 * a)
    k2 = prog(gt, S["h1"] + 2.75, .5); slab(cv, 1260, 620, "BAND 7", font("Bold", 150), AMBER, NAVY, k2, 2)
    burst_lines(cv, prog(gt, S["h1"] + 2.85, .6), 1260, 620, WHITE, n=16, r0=200, r1=420)
    pill(cv, 1260, 790, "IELTS 2027", font("Bold", 52), MINT, NAVY, prog(gt, S["h1"] + 3.8, .5))
    k3 = prog(gt, S["h2"] + 2.2, .5)
    if card(cv, 1260, 920 - 60, 760, 110, k3, LILAC, rad=55):
        clock(cv, -300, 0, 36, gt, 1); text(cv, "Let's fix them in 2 minutes", 30, 2, font("Bold", 46), NAVY); endcard(cv)

def sc_intro(cv, gt):
    t0 = BOUND[1]; k = back(prog(gt, t0 + .05, .6))
    photo(cv, 520, 430, 440 * max(.01, k), "smile", 255 * clamp(k), gt)
    a = ease(prog(gt, S["i1"] + .3, .4)); text(cv, "Teacher Jak", 520, 735 + (1 - a) * 20, font("Bold", 58), WHITE, 255 * a)
    text(cv, "Hi!", 1280, 260, font("Bold", 130), AMBER, 255 * ease(prog(gt, S["i1"], .3)))
    a = ease(prog(gt, S["i1"] + 1.2, .4)); text(cv, "Stay to the end...", 1280, 420 + (1 - a) * 20, font("Bold", 76), WHITE, 255 * a)
    k = prog(gt, S["i1"] + 2.6, .5); slab(cv, 1280, 570, "QUICK QUIZ!", font("Bold", 92), PINK, WHITE, k, -2)
    confetti(cv, gt - (S["i1"] + 2.7), 3, 1280, 560)
    for i, (n, lab) in enumerate([("3", "mistakes"), ("1", "quiz"), ("2", "minutes")]):
        kk = prog(gt, S["i1"] + 3.4 + i * .2, .5)
        if card(cv, 1000 + i * 280, 760, 240, 150, kk, LILAC, rad=30):
            text(cv, n, 0, -22, font("Bold", 64), PURP); text(cv, lab, 0, 40, font("Medium", 34), NAVY); endcard(cv)

def sc_m1(cv, gt):
    talker(cv, gt, brow=.6 if S["a2"] <= gt < S["a2"] + 1 else 0)
    header(cv, gt, "MISTAKE #1", S["a1"])
    lbubble(cv, 1260, 380, "informations", font("Bold", 110), prog(gt, S["a1"] + 1.15, .5), gt, shatter_at=S["a2"] + .1)
    xmark(cv, 1700, 270, prog(gt, S["a1"] + 1.4, .35) * clamp((S["a2"] + .1 - gt) / .15))
    va = vis(gt, S["a2"] + .2, S["a3"])
    if va > 0:
        cv.saveLayerAlpha(None, int(255 * va))
        slab(cv, 1260, 330, "UNCOUNTABLE", font("Bold", 110), PURP_L, WHITE, prog(gt, S["a2"] + .25, .5), -2)
        chip(cv, 1260, 540, "informations", prog(gt, S["a2"] + 2.7, .4), WHITE, NAVY, prog(gt, S["a2"] + 3.1, .4), 62)
        chip(cv, 1260, 700, "an information", prog(gt, S["a2"] + 4.3, .4), WHITE, NAVY, prog(gt, S["a2"] + 4.9, .4), 62)
        for i, (y, w) in enumerate(((540, 230), (700, 260))): xmark(cv, 1260 + w, y - 40, prog(gt, S["a2"] + 3.2 + 1.7 * i, .35), 36)
        cv.restore()
    vc = vis(gt, S["a3"], S["a5"])
    if vc > 0:
        cv.saveLayerAlpha(None, int(255 * vc))
        for i, (s_, t0) in enumerate([("some information", S["a3"] + .6), ("a piece of information", S["a3"] + 2.0)]):
            k = prog(gt, t0, .5)
            if card(cv, 1260, 330 + i * 170, 900, 130, k, MINT):
                text(cv, s_, 0, 2, font("Bold", 64), NAVY); endcard(cv)
            check_badge(cv, 1720, 330 + i * 170 - 50, back(prog(gt, t0 + .3, .4)))
        a = ease(prog(gt, S["a4"] + .2, .3)); text(cv, "Same for:", 1260, 690, font("Medium", 48), LILAC, 255 * a)
        for i, (w, dt) in enumerate([("advice", .95), ("furniture", 1.55), ("research", 2.25)]):
            chip(cv, 930 + i * 330, 800, w, prog(gt, S["a4"] + dt, .45), AMBER, NAVY, size=54)
        cv.restore()
    vd = vis(gt, S["a5"], 1e9)
    if vd > 0:
        pill(cv, 1260, 270, "EXAMPLE", font("Bold", 48), MINT, NAVY, prog(gt, S["a5"], .45))
        if card(cv, 1260, 450, 1120, 170, prog(gt, S["a5"] + .1, .5), WHITE):
            endcard(cv)
        s_ = "I found some useful information online."
        n = type_line(cv, 1260, 450, s_, fit(s_, "Bold", 62, 1040), gt, S["a5"] + .5, 26, NAVY,
                      hi=("some useful information",), hi_cols=(MINT,), hi_k=(prog(gt, S["a5"] + 2.4, .4),))
        check_badge(cv, 1790, 370, back(prog(gt, S["a5"] + 3.0, .4)))
        a = ease(prog(gt, S["a5"] + 3.3, .4)); text(cv, "Simple, and correct.", 1260, 650, font("Bold", 64), AMBER, 255 * a)

def sc_m2(cv, gt):
    shock = S["b2"] + 3.6 <= gt < S["b3"]
    talker(cv, gt, brow=.9 if shock else 0, **({"mouth": "o"} if shock and env(gt) < .3 else {}))
    header(cv, gt, "MISTAKE #2", S["b1"])
    vb = vis(gt, S["b1"], S["b3"])
    if vb > 0:
        cv.saveLayerAlpha(None, int(255 * vb))
        lbubble(cv, 1220, 360, "I'm boring.", font("Bold", 110), prog(gt, S["b1"] + 1.0, .5), gt)
        zzz(cv, 1620, 280, gt, ease(prog(gt, S["b2"] + 1.5, .5)))
        a = ease(prog(gt, S["b2"] + 2.0, .4))
        text(cv, "= “I am a boring person”", 1260, 590 + (1 - a) * 20, font("Bold", 66), WHITE, 255 * a)
        k = prog(gt, S["b2"] + 3.7, .45); slab(cv, 1260, 760, "OUCH!", font("Bold", 130), PINK, WHITE, k, -4)
        burst_lines(cv, prog(gt, S["b2"] + 3.8, .6), 1260, 760, AMBER, n=14, r0=180, r1=360)
        cv.restore()
    vc = vis(gt, S["b3"], S["b4"])
    if vc > 0:
        cv.saveLayerAlpha(None, int(255 * vc))
        a = ease(prog(gt, S["b3"] + .9, .4))
        text(cv, "I'm bored.", 1260, 250 + (1 - a) * 20, font("Bold", 92), MINT, 255 * a)
        check_badge(cv, 1580, 240, back(prog(gt, S["b3"] + 1.2, .4)))
        for i, (hd, col, l1, word, t0) in enumerate([("-ED", MINT, "how you FEEL", "bored", S["b3"] + 2.3),
                                                      ("-ING", AMBER, "what CAUSES it", "boring", S["b3"] + 4.4)]):
            if card(cv, 1020 + i * 480, 600, 430, 380, prog(gt, t0, .5), WHITE):
                rrect(cv, -215, -190, 215, -80, 40, P(col)); cv.drawRect(skia.Rect.MakeLTRB(-215, -120, 215, -80), P(col))
                text(cv, hd, 0, -135, font("Bold", 64), NAVY); text(cv, l1, 0, -10, font("Medium", 44), PURP)
                text(cv, word, 0, 100, font("Bold", 86), NAVY); endcard(cv)
        cv.restore()
    vd = vis(gt, S["b4"], 1e9)
    if vd > 0:
        if card(cv, 1260, 430, 1120, 170, prog(gt, S["b4"], .45), WHITE): endcard(cv)
        s_ = "The film was boring, so I was bored."
        type_line(cv, 1260, 430, s_, fit(s_, "Bold", 62, 1040), gt, S["b4"] + .15, 22, NAVY,
                  hi=("boring", "bored."), hi_cols=(AMBER, MINT), hi_k=(prog(gt, S["b4"] + .9, .3), prog(gt, S["b4"] + 1.7, .3)))
        a = ease(prog(gt, S["b4"] + 1.0, .3)); text(cv, "the film causes it: boring", 1260, 620, font("Medium", 44), AMBER, 255 * a)
        a = ease(prog(gt, S["b4"] + 1.8, .3)); text(cv, "I feel it: bored", 1260, 700, font("Medium", 44), MINT, 255 * a)

def sc_m3(cv, gt):
    talker(cv, gt, brow=.5 if S["c3"] <= gt < S["c3"] + 1.2 else 0)
    header(cv, gt, "MISTAKE #3", S["c1"])
    lbubble(cv, 1260, 380, "It depends of...", font("Bold", 100), prog(gt, S["c1"] + 1.15, .5), gt, shatter_at=S["c2"] + .1)
    xmark(cv, 1760, 270, prog(gt, S["c1"] + 1.5, .35) * clamp((S["c2"] + .1 - gt) / .15))
    vb = vis(gt, S["c2"] + .2, S["c3"])
    if vb > 0:
        cv.saveLayerAlpha(None, int(255 * vb))
        k = prog(gt, S["c2"] + .9, .5); slab(cv, 1260, 320, "DEPEND ON", font("Bold", 120), MINT, NAVY, k, -2)
        check_badge(cv, 1680, 230, back(prog(gt, S["c2"] + 1.3, .4)))
        for i, (s_, dt) in enumerate([("It depends on the weather.", 2.0), ("It depends on your budget.", 3.6)]):
            k = prog(gt, S["c2"] + dt, .45)
            if card(cv, 1260, 540 + i * 150, 900, 120, k, LILAC): text(cv, s_, 0, 2, font("Bold", 54), NAVY); endcard(cv)
        cv.restore()
    vc = vis(gt, S["c3"], 1e9)
    if vc > 0:
        pill(cv, 1260, 250, "BAND 7 TIP: SPEAKING", font("Bold", 50), AMBER, NAVY, prog(gt, S["c3"], .45))
        confetti(cv, gt - S["c3"] - .2, 9, 1260, 250)
        if card(cv, 1260, 500, 1150, 280, prog(gt, S["c3"] + 1.3, .5), WHITE):
            text(cv, "“It really depends on", 0, -55, font("Bold", 66), NAVY)
            text(cv, "the situation, but generally...”", 0, 45, font("Bold", 66), PURP); endcard(cv)
        a = ease(prog(gt, S["c3"] + 4.0, .4)); text(cv, "Sounds natural + buys you thinking time", 1260, 720, font("Medium", 46), LILAC, 255 * a)

QUIZ = [("q1", "Can you give me some ___?", ("advice", "advices"), 0), ("q2", "I was so ___ in that meeting.", ("boring", "bored"), 1)]
def sc_quiz(cv, gt):
    t0 = BOUND[order.index("quiz")]
    rv = any(S[q + "r"] <= gt < S[q + "r"] + 1.2 for q, *_ in QUIZ)
    k = back(prog(gt, t0 + .05, .6)); photo(cv, 400, 430, 400 * max(.01, k), "wink" if rv else "smile", 255 * clamp(k), gt)
    a = ease(prog(gt, t0 + .3, .4)); text(cv, "Teacher Jak", 400, 700, font("Bold", 50), WHITE, 255 * a)
    vq0 = vis(gt, S["q0"], S["q1"])
    if vq0 > 0:
        cv.saveLayerAlpha(None, int(255 * vq0))
        slab(cv, 1240, 400, "POP QUIZ!", font("Bold", 150), PINK, WHITE, prog(gt, S["q0"] + .05, .5), -3)
        burst_lines(cv, prog(gt, S["q0"] + .15, .6), 1240, 400, AMBER, n=16, r0=260, r1=480)
        a = ease(prog(gt, S["q0"] + .9, .4)); text(cv, "Answer before the timer runs out!", 1240, 620, font("Medium", 54), WHITE, 255 * a)
        cv.restore()
    for qi, (q, prompt, opts, right) in enumerate(QUIZ):
        end = S["q2"] if qi == 0 else 1e9
        v = vis(gt, S[q], end)
        if v <= 0: continue
        cv.saveLayerAlpha(None, int(255 * v))
        pill(cv, 1240, 140, f"QUESTION {qi + 1}", font("Bold", 46), AMBER, NAVY, prog(gt, S[q], .4))
        if card(cv, 1240, 320, 1180, 150, prog(gt, S[q] + .1, .5), WHITE):
            text(cv, prompt, 0, 2, fit(prompt, "Bold", 68, 1100), NAVY); endcard(cv)
        rev = prog(gt, S[q + "r"], .35)
        for i, o in enumerate(opts):
            k = prog(gt, S[q] + 1.0 + i * .35, .45)
            ok = i == right; bg = mixc(LILAC, MINT if ok else (120, 108, 170), rev)
            sh = 1 + (.08 * math.sin(clamp(rev * 1.5) * math.pi) if ok else 0)
            if card(cv, 940 + i * 600, 560, 520, 150, k, bg):
                cv.save(); cv.scale(sh, sh)
                rrect(cv, -240, -48, -150, 48, 26, P(NAVY)); text(cv, "AB"[i], -195, 2, font("Bold", 56), WHITE)
                text(cv, o, 50, 2, font("Bold", 66), NAVY if (ok or rev < .5) else LILAC_D)
                cv.restore(); endcard(cv)
            if ok: check_badge(cv, 940 + i * 600 + 240, 480, back(prog(gt, S[q + "r"] + .1, .4)))
            else: xmark(cv, 940 + i * 600 + 240, 480, prog(gt, S[q + "r"] + .2, .35), 40)
        c0 = E(q); ck = clamp((gt - c0) / 3.0)
        if c0 - .3 <= gt < S[q + "r"] + .2:
            al = 255 * clamp((gt - c0 + .3) / .3) * clamp((S[q + "r"] + .2 - gt) / .2)
            cv.saveLayerAlpha(None, int(al))
            cv.drawCircle(1240, 820, 90, P(NAVY, 120)); cv.drawCircle(1240, 820, 80, P(WHITE, 40, stroke=16))
            arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(1160, 740, 1320, 900), -90, 360 * (1 - ck))
            cv.drawPath(arc, P(mixc(MINT, PINK, ck), stroke=16))
            text(cv, str(max(1, 3 - int(ck * 3))), 1240, 822, font("Bold", 84), WHITE); cv.restore()
        if gt >= S[q + "r"]: confetti(cv, gt - S[q + "r"], 20 + qi, 940 + right * 600, 520)
        cv.restore()

def sc_outro(cv, gt):
    wv = gt if gt >= S["o2"] + 3.5 else None
    wink = clamp((gt - (E("o2") + .4)) / .15) * clamp((E("o2") + 1.4 - gt) / .15)
    talker(cv, gt, wave=wv, wink=wink, **({"mouth": "grin"} if gt > E("o2") else {}))
    va = vis(gt, S["o1"], S["o2"])
    if va > 0:
        cv.saveLayerAlpha(None, int(255 * va))
        pill(cv, 1320, 150, "REMEMBER", font("Bold", 48), MINT, NAVY, prog(gt, S["o1"], .45))
        for i, (good, bad, dt) in enumerate([("information", "no S", 1.0), ("I'm bored", "not boring", 2.6), ("depend ON", "not of", 4.2)]):
            k = prog(gt, S["o1"] + dt, .5)
            if card(cv, 1320, 330 + i * 190, 1000, 150, k, WHITE):
                text(cv, good, -120, 2, font("Bold", 70), NAVY); text(cv, bad, 330, 2, font("Medium", 50), PINK); endcard(cv)
            check_badge(cv, 790, 330 + i * 190, back(prog(gt, S["o1"] + dt + .2, .4)))
        cv.restore()
    vb = vis(gt, S["o2"], 1e9)
    if vb > 0:
        k = prog(gt, S["o2"] + .1, .5); slab(cv, 1320, 270, "What was your score?", font("Bold", 84), AMBER, NAVY, k, -2)
        a = ease(prog(gt, S["o2"] + .9, .4)); text(cv, "Tell me in the comments: 0/2, 1/2 or 2/2", 1320, 430, font("Medium", 50), WHITE, 255 * a)
        if card(cv, 1320, 600, 1060, 150, prog(gt, S["o2"] + 2.1, .5), LILAC, rad=75):
            text(cv, "Subscribe for a daily English fix", 0, 2, font("Bold", 60), NAVY); endcard(cv)
        a = ease(prog(gt, S["o2"] + 2.7, .4)); text(cv, "@IELTSwithTeacherJak", 1320, 760, font("Medium", 48), LILAC, 255 * a)
        k = back(prog(gt, S["o2"] + 3.0, .5)); photo(cv, 1320, 900 - 10, 120 * max(.01, k), "wink" if wink > .5 else "smile", 255 * clamp(k), gt, talk=False)

SCENES = {"hook": sc_hook, "intro": sc_intro, "m1": sc_m1, "m2": sc_m2, "m3": sc_m3, "quiz": sc_quiz, "outro": sc_outro}

# ---------- captions, progress, transitions ----------
CHUNKS = []
for l in LINES:
    words = l["cap"].split(); n = max(1, round(len(words) / 7)); per = math.ceil(len(words) / n)
    parts = [" ".join(words[i:i + per]) for i in range(0, len(words), per)]
    tot = sum(len(p) for p in parts); t = l["start"]
    for p in parts:
        d = l["dur"] * len(p) / tot; CHUNKS.append((t, t + d, p)); t += d
def caption(cv, gt):
    cur = None
    for i, (a, b, p) in enumerate(CHUNKS):
        nxt = CHUNKS[i + 1][0] if i + 1 < len(CHUNKS) else TOTAL
        if a - .05 <= gt < min(nxt, b + 1.2): cur = (a, p)
    if not cur: return
    a, p = cur; f = fit(p, "Medium", 44, 1500); w = f.measureText(p) + 70
    k = ease(prog(gt, a - .05, .15))
    rrect(cv, W / 2 - w / 2, 1006 - 36, W / 2 + w / 2, 1006 + 36, 36, P((24, 18, 60), 215 * k))
    text(cv, p, W / 2, 1006, f, WHITE, 255 * k)
def chrome(cv, gt):
    rrect(cv, 60, 28, W - 60, 38, 5, P(NAVY, 120)); rrect(cv, 60, 28, 60 + (W - 120) * clamp(gt / TOTAL), 38, 5, P(WHITE))
def wipe(cv, gt, si):
    # band sweeping across at scene boundaries
    for b in BOUND[1:-1]:
        d = gt - b
        if -.22 <= d < .22:
            k = (d + .22) / .44; x = lerp(-W * .6, W * 1.6, eio(k))
            p = skia.Path(); p.moveTo(x - 500, 0); p.lineTo(x + 300, 0); p.lineTo(x + 100, H); p.lineTo(x - 700, H); p.close()
            cv.drawPath(p, P(LILAC)); p2 = skia.Path(); p2.moveTo(x + 300, 0); p2.lineTo(x + 380, 0); p2.lineTo(x + 180, H); p2.lineTo(x + 100, H); p2.close()
            cv.drawPath(p2, P(AMBER))

def draw(cv, gt):
    si = max(i for i in range(len(order)) if BOUND[i] <= gt) if gt < TOTAL else len(order) - 1
    background(cv, gt)
    SCENES[order[si]](cv, gt)
    caption(cv, gt); chrome(cv, gt); wipe(cv, gt, si)

def render(si, outdir):
    a, b = BOUND[si], BOUND[si + 1]
    f0, f1 = int(round(a * FPS)), int(round(b * FPS)); tmp = f"{outdir}/s{si}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    surf = skia.Surface(W, H)
    for fi in range(f0, f1):
        with surf as cv: draw(cv, fi / FPS)
        p.stdin.write(surf.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, f"{outdir}/s{si}.mp4")

def audio(outdir):
    SR = 44100
    sys.path.insert(0, "/home/claude/reel"); import music_kit as mk
    from scipy.signal import resample_poly
    v = resample_poly(_v, 147, 80); n = int(TOTAL * SR) + SR
    bed = np.load("/home/claude/reel/bed.npy"); xf = int(2 * SR); out = np.zeros(n)
    pos = 0; ramp = np.linspace(0, 1, xf)
    while pos < n:
        seg = bed.copy(); seg[:xf] *= ramp if pos else 1; seg[-xf:] *= ramp[::-1]
        j = min(n, pos + len(seg)); out[pos:j] += seg[: j - pos]; pos += len(bed) - xf
    bed = out / (np.max(np.abs(out)) + 1e-9)
    # duck the bed under speech
    venv = np.abs(np.pad(v, (0, max(0, n - len(v))))[:n]); k = int(.25 * SR)
    sm = np.convolve(venv[::441], np.ones(k // 441) / (k // 441), "same"); sm = np.interp(np.arange(n), np.arange(len(sm)) * 441, sm)
    duck = 1 - .45 * clamp_arr(sm / (np.percentile(sm, 80) + 1e-9))
    music = bed * .16 * duck
    ev = [(b, "swish") for b in BOUND[1:-1]]
    ev += [(S["h1"] + .15, "tick"), (S["h1"] + 2.75, "right"), (S["i1"] + 2.6, "hello"), (S["a2"] + .1, "wrong"), (S["a2"] + 3.1, "tick"),
           (S["a2"] + 4.9, "tick"), (S["a3"] + .9, "right"), (S["a3"] + 2.3, "right"), (S["a5"] + 3.0, "right"), (S["b2"] + 3.7, "wrong"),
           (S["b3"] + 1.2, "right"), (S["b4"] + 1.7, "right"), (S["c2"] + .1, "wrong"), (S["c2"] + 1.3, "right"), (S["c3"], "hello"),
           (S["q0"] + .05, "hello"), (S["q1r"] + .1, "right"), (S["q2r"] + .1, "right"), (E("o2") + .4, "wink")]
    for q in ("q1", "q2"): ev += [(E(q) + i, "tick") for i in range(3)]
    for kk in ("o1",): ev += [(S[kk] + d + .2, "right") for d in (1.0, 2.6, 4.2)]
    sfx_path = f"{outdir}/sfx.wav"; np.save("/tmp/zero_bed.npy", np.zeros(n))  # reuse music_kit's sfx with a silent bed
    src = open("/home/claude/reel/music_kit.py").read().replace('"/home/claude/reel/bed.npy"', '"/tmp/zero_bed.npy"')
    src = src.replace("mix /= np.max(np.abs(mix)) * 1.12", "pass")
    g = {}; exec(compile(src, "mk2", "exec"), g); g["make"](ev, n / SR, sfx_path)
    from scipy.io import wavfile
    _, s2 = wavfile.read(sfx_path); sfx = s2[:, 0].astype(np.float64) / 32767
    vv = np.zeros(n); vv[:len(v)] = v[:n]
    mixd = music + vv * .9 + sfx[:n] * 1.0
    mixd /= np.max(np.abs(mixd)) * 1.05
    sf.write(f"{outdir}/mix.wav", np.stack([mixd, mixd], 1), SR)
def clamp_arr(x): return np.clip(x, 0, 1)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "still":
        surf = skia.Surface(W, H)
        with surf as cv: draw(cv, float(sys.argv[2]))
        surf.makeImageSnapshot().save(sys.argv[3], skia.kPNG)
    elif cmd == "render":
        render(int(sys.argv[2]), sys.argv[3])
    elif cmd == "nscenes":
        print(len(order))
    elif cmd == "audio":
        audio(sys.argv[2])
    elif cmd == "final":
        od, outf = sys.argv[2], sys.argv[3]
        open(f"{od}/list.txt", "w").write("".join(f"file 's{i}.mp4'\n" for i in range(len(order))))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{od}/list.txt", "-c", "copy", f"{od}/v.mp4"], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{od}/v.mp4", "-i", f"{od}/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", outf], check=True)

"""Premium photo-avatar Reels from configs: vocab upgrades and quizzes. Usage:
  python3 premium_kit.py NAME stills | scene IDX OUTDIR | final OUTDIR OUTFILE
OUTRO env sets the outro line (Follow / Subscribe)."""
import os, sys, math, json, subprocess
_src = open("/home/claude/reel/premium.py").read().split('if __name__ == "__main__":')[0]
exec(_src)

def fitF(txt, w, s, maxw):
    while s > 26 and F(w, s).getlength(txt) > maxw: s -= 2
    return F(w, s)
def left_text(im, txt, f, col, x0, cy, a=1.0):
    if txt: put(im, tspr(txt, f, col), x0 + f.getlength(txt) / 2, cy, a)
PINK = (245, 120, 160); PURP_L = (127, 119, 221)
OUTRO = os.environ.get("OUTRO", "Follow for a daily English fix")

VOCAB = {
 "alotof": dict(pill=("IELTS 2027 tip", AMB, AMB_D), wrong="“a lot of”", sub="Sound more academic in Writing", label="Too informal",
     title="Use this in essays", up=["a significant number of", "a wide range of", "numerous"], sent="Numerous studies support this view.", hi="Numerous",
     r1="More formal, higher band.", r2="Perfect for IELTS Writing Task 2.", meter="Your band", out_sub="for IELTS 2027"),
 "bad": dict(pill=("IELTS 2027 tip", AMB, AMB_D), wrong="“bad”", sub="Try these for a higher band", label="Too basic",
     title="Say this instead", up=["harmful", "damaging", "detrimental"], sent="Pollution is harmful to health.", hi="harmful",
     r1="Precise words, higher band.", r2="Great for Writing and Speaking.", meter="Your band", out_sub="for IELTS 2027"),
 "latereply": dict(pill=("Business English", (244, 192, 209), (75, 21, 40)), wrong="“Sorry for the late reply”", sub="Sound more professional", label="Sounds weak",
     title="Write this instead", up=["Thank you for your patience.", "Apologies for the delay.", "Thanks for bearing with me."],
     sent="Thank you for your patience.", hi="patience", r1="Positive, confident, professional.", r2="Use it in work emails and messages.",
     meter="Professional level", out_sub="for your next email"),
}
QUIZ = {
 "sincefor": dict(pill="IELTS 2027 quiz", topic="since or for?", qs=[("I’ve lived here ", " 2020.", ["A. since", "B. for"], 0, "since", "since + a starting point"),
                                                                    ("I’ve lived here ", " 5 years.", ["A. since", "B. for"], 1, "for", "for + a length of time")],
     trick=[("since", " = when it started", PINK), ("for", " = how long", PURP_L)], extra="since Monday · for two days", out_sub="for IELTS 2027"),
 "fewerless": dict(pill="IELTS 2027 quiz", topic="fewer or less?", qs=[("There are ", " cars today.", ["A. fewer", "B. less"], 0, "fewer", "fewer + things you can count"),
                                                                     ("I drink ", " coffee now.", ["A. fewer", "B. less"], 1, "less", "less + things you can’t count")],
     trick=[("fewer", " = countable (cars, people)", PINK), ("less", " = uncountable (water, time)", PURP_L)], extra="fewer mistakes · less stress", out_sub="for IELTS 2027"),
 "makedo": dict(pill="IELTS 2027 quiz", topic="make or do?", hook=["CAN YOU", "GET 2/2?"], hc=PINK,
     qs=[("Everyone ", " mistakes.", ["A. makes", "B. does"], 0, "makes", "make + mistakes, plans, decisions"),
         ("I ", " my homework daily.", ["A. make", "B. do"], 1, "do", "do + homework, work, exercise")],
     trick=[("make", " = create something", PINK), ("do", " = tasks and activities", PURP_L)], extra="make a decision · do the dishes", out_sub="for IELTS 2027"),
 "affect": dict(pill="IELTS 2027 quiz", topic="affect or effect?", hook=["BAND 7", "CHECK"], hc=GRN, layout="side",
     qs=[("Stress can ", " your sleep.", ["affect", "effect"], 0, "affect", "affect = a verb (action)"),
         ("It had a big ", " on me.", ["affect", "effect"], 1, "effect", "effect = a noun (result)")],
     trick=[("affect", " = verb: it affects me", PINK), ("effect", " = noun: a big effect", PURP_L)], extra="A affects B · B is the effect", out_sub="for IELTS 2027"),
 "inonat": dict(pill="IELTS 2027 quiz", topic="in, on or at?", hook=["TRAP", "QUESTION"], hc=PINK,
     qs=[("The exam is ", " Monday.", ["A. in", "B. on", "C. at"], 1, "on", "on + days and dates"),
         ("See you ", " 5 pm!", ["A. in", "B. on", "C. at"], 2, "at", "at + exact times")],
     trick=[("in", " = months, years: in 2027", PINK), ("on", " = days: on Monday", PURP_L), ("at", " = times: at 5 pm", PINK)],
     extra="in December · on 5 December · at 9 am", out_sub="for IELTS 2027"),
 "muchmany": dict(pill="IELTS 2027 quiz", topic="much or many?", hook=["TEST", "YOURSELF"], hc=AMB, layout="side",
     qs=[("How ", " money is left?", ["much", "many"], 0, "much", "much + things you can't count"),
         ("How ", " people came?", ["much", "many"], 1, "many", "many + things you can count")],
     trick=[("much", " = can't count: time, money", PINK), ("many", " = can count: people, books", PURP_L)], extra="much water · many bottles", out_sub="for IELTS 2027"),
 "saytell": dict(pill="IELTS 2027 quiz", topic="say or tell?", hook=["POP", "QUIZ"], hc=AMB,
     qs=[("She ", " me the truth.", ["A. said", "B. told"], 1, "told", "tell + a person: tell me"),
         ("He ", " that he was tired.", ["A. said", "B. told"], 0, "said", "say + the words: say that...")],
     trick=[("tell", " + someone: tell me", PINK), ("say", " + something: say hello", PURP_L)], extra="She told me… · She said that…", out_sub="for IELTS 2027"),
 "loseloose": dict(pill="IELTS 2027 quiz", topic="lose or loose?", hook=["SPELLING", "TRAP"], hc=PINK, layout="side",
     qs=[("Don't ", " your passport!", ["lose", "loose"], 0, "lose", "lose = not have it anymore"),
         ("These jeans are too ", ".", ["lose", "loose"], 1, "loose", "loose = not tight")],
     trick=[("lose", " (one o) = can't find it", PINK), ("loose", " (two o's) = not tight", PURP_L)], extra="lose your keys · loose shoes", out_sub="for IELTS 2027"),
 "triptravel": dict(pill="IELTS 2027 quiz", topic="trip, travel or journey?", hook=["CAN YOU", "GET 2/2?"], hc=GRN,
     qs=[("How was your ", " to Lisbon?", ["A. travel", "B. trip", "C. journey"], 1, "trip", "trip = a visit somewhere"),
         ("I love to ", ".", ["A. travel", "B. trip", "C. journey"], 0, "travel", "travel = the verb (the activity)")],
     trick=[("travel", " = verb: I love to travel", PINK), ("trip", " = a visit: a weekend trip", PURP_L), ("journey", " = the ride: a long journey", PINK)],
     extra="a 3-hour journey · a weekend trip", out_sub="for IELTS 2027"),
}
NAME = os.environ.get("REEL") or sys.argv[1]

# ---------- vocab scenes ----------
def v_scenes(c):
    def s_intro(im, t, gt):
        t = t + 0.3
        a = back(prog(t, 0, .6)); avatar(im, W / 2, 420, 330 * max(.01, a), "smile", clamp(a), gt)
        put(im, tspr("Teacher Jak", F("Bold", 46), LAV_L), W / 2, 640, ease(prog(t, .2, .3)))
        p = prog(t, 0.0, .3); put(im, pill_spr(*c["pill"]), W / 2, 765, ease(p * 2), .6 + .4 * spring(p))
        kinetic(im, ["Stop", "saying" if c["pill"][0] != "Business English" else "writing"], 930, F("Bold", 110), [WHITE], t, 0.0, .08, .3)
        k = prog(t, 0.0, .35); s = .85 + .15 * spring(k); f = fitF(c["wrong"], "Bold", 92, 760)
        put(im, gspr(860, 190), W / 2, 1100, ease(k * 2), s); put(im, tspr(c["wrong"], f, AMB), W / 2, 1095, ease(k * 2), s)
        put(im, tspr(c["sub"], F("Regular", 46), LAV), W / 2, 1265, ease(prog(t, .7, .4)))
    def s_wrong(im, t, gt):
        badge(im, t, gt, pop=True, shake=1.2)
        k = prog(t, .05, .55); dx = 14 * math.sin((t - 1.2) * 45) * (1 - (t - 1.2) / .5) if 1.2 <= t < 1.7 else 0
        s = .7 + .3 * spring(k); put(im, gspr(900, 270), W / 2 + dx, 930, ease(k * 2), s)
        f = fitF(c["wrong"], "Bold", 100, 800); tw = f.getlength(c["wrong"])
        put(im, tspr(c["wrong"], f, WHITE), W / 2 + dx, 925, ease(k * 2), s)
        st = ease(prog(t, .85, .4))
        if st > 0:
            x0 = W / 2 - tw / 2 - 20 + dx; ImageDraw.Draw(im).rounded_rectangle((x0, 918, x0 + (tw + 40) * st, 940), 11, fill=RED_D)
        icon(im, "x", W // 2, 700, back(prog(t, 1.2, .4)))
        put(im, tspr(c["label"], F("Bold", 58), RED), W / 2, 1130, ease(prog(t, 1.4, .4)))
        meter2(im, 1400, 5.5, ease(prog(t, 1.6, .5)), c["meter"])
    def s_up(im, t, gt):
        badge(im, t, gt)
        kinetic(im, c["title"].split(), 600, fitF(c["title"], "Bold", 82, 940), [WHITE, WHITE, LAV, LAV], t, .05)
        val = 5.5
        for i, w in enumerate(c["up"]):
            st = .45 + i * .55; k = prog(t, st, .6)
            if k > 0:
                x = W / 2 + (1 - spring(k)) * 750; cy = 790 + i * 175
                put(im, gspr(900, 140), x, cy, ease(k * 2))
                ImageDraw.Draw(im).ellipse((x - 420, cy - 11, x - 398, cy + 11), fill=AMB)
                put(im, tspr(w, fitF(w, "Bold", 74, 760), WHITE), x + 14, cy - 4, ease(k * 2))
                sparkle(im, x + 410, cy, prog(t, st + .25, .6), AMB, rad=80)
                val += .7 * ease(prog(t, st + .2, .45))
        meter2(im, 1400, val, 1.0, c["meter"])
    sent = c["sent"]; f_s = fitF(sent, "Bold", 80, 860); type_end = .5 + len(sent) / 16
    def s_ex(im, t, gt):
        badge(im, t, gt)
        put(im, pill_spr("Example", GRN, GRN_D), W / 2, 640, ease(prog(t, .05, .4)), .6 + .4 * spring(prog(t, .05, .5)))
        k = prog(t, .15, .5); put(im, gspr(980, 240, tint=GRN, fa=.16, ba=.5), W / 2, 880, ease(k * 2), .8 + .2 * spring(k))
        full = f_s.getlength(sent); x0 = W / 2 - full / 2
        n = max(0, min(len(sent), int((t - .5) * 16)))
        hi = ease(prog(t, type_end + .15, .45))
        if hi > 0 and c["hi"] in sent:
            i0 = sent.index(c["hi"]); a = x0 + f_s.getlength(sent[:i0]); b = a + f_s.getlength(c["hi"])
            lay = Image.new("RGBA", (W, 120), (0, 0, 0, 0))
            ImageDraw.Draw(lay).rounded_rectangle((a - 12, 30, a - 12 + (b - a + 24) * hi, 100), 16, fill=AMB + (175,))
            im.paste(lay, (0, 806), lay)
        if n > 0:
            spr = tspr(sent[:n], f_s, WHITE); im.paste(spr, (int(x0 - 40), int(875 - spr.height / 2)), spr)
        if n < len(sent) or (t * 2) % 1 < .5:
            cx = x0 + f_s.getlength(sent[:n]) + 8; ImageDraw.Draw(im).rounded_rectangle((cx, 838, cx + 7, 912), 3, fill=LAV_L)
        icon(im, "check", W // 2 + 470, 770, back(prog(t, type_end + .3, .4)))
        sparkle(im, W // 2 + 470, 770, prog(t, type_end + .4, .6), GRN, rad=110)
        for j, (txt, fs, col) in enumerate([(c["r1"], 52, WHITE), (c["r2"], 46, LAV)]):
            kk = ease(prog(t, type_end + .5 + j * .25, .4)); put(im, tspr(txt, fitF(txt, "Medium", fs, 960), col), W / 2, 1100 + j * 80 + (1 - kk) * 25, kk)
        meter2(im, 1400, 7.6, 1.0, c["meter"])
    ex_dur = type_end + 2.2
    return [(s_intro, 3.0, False, [(.05, "hello"), (0.0, "tick")]), (s_wrong, 3.0, True, [(1.2, "wrong")]),
            (s_up, 4.4, True, [(.45 + i * .55, "tick") for i in range(3)]),
            (s_ex, ex_dur, True, [(.5 + i / 16, "tick") for i in range(0, len(sent), 3)] + [(type_end + .3, "right")]),
            (outro(c["out_sub"]), 3.8, False, [(1.5, "wink")])]

def meter2(im, cy, value, alpha, label):
    if alpha <= 0: return
    put(im, gspr(860, 170), W / 2, cy, alpha)
    put(im, tspr(label, F("Medium", 38), LAV, False), 160 + F("Medium", 38).getlength(label) / 2 + 0, cy - 34, alpha)
    col = mix(AMB, GRN, clamp((value - 5.5) / 2))
    show = f"{value:.1f}" if label == "Your band" else ["Low", "OK", "Good", "Great"][min(3, int((value - 5.4) / .6))]
    put(im, tspr(show, F("Bold", 50), col, False), 840 - F("Bold", 50).getlength(show) / 2, cy - 36, alpha)
    lay = Image.new("RGBA", (W, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x0, x1, y = 160, 920, 30
    d.rounded_rectangle((x0, y - 9, x1, y + 9), 9, fill=(255, 255, 255, 50))
    fx = x0 + (x1 - x0) * clamp((value - 4) / 5)
    d.rounded_rectangle((x0, y - 9, max(x0 + 18, fx), y + 9), 9, fill=col + (255,)); d.ellipse((fx - 15, y - 15, fx + 15, y + 15), fill=(255, 255, 255, 255))
    put(im, lay, W / 2, cy + 38, alpha)

def outro(sub):
    def f(im, t, gt):
        a = back(prog(t, 0, .6)); which = "wink" if 1.5 <= t < 2.4 else "smile"
        bump = 1 + (.07 * math.sin(clamp((t - 1.5) / .25) * math.pi) if 1.5 <= t < 1.75 else 0)
        avatar(im, W / 2, 470, 420 * max(.01, a) * bump, which, clamp(a), gt)
        sparkle(im, W / 2 + 150, 380, prog(t, 1.5, .7), LAV_L, n=6, rad=80)
        kinetic(im, ["Save", "this"], 820, F("Bold", 124), [WHITE], t, .15, .15, .5)
        put(im, tspr(sub, F("Regular", 50), LAV), W / 2, 935, ease(prog(t, .6, .45)))
        k = prog(t, 1.0, .55)
        if k > 0:
            s = .8 + .2 * spring(k); put(im, gspr(880, 160, tint=LAV_L, fa=.96, ba=.0), W / 2, 1110, ease(k * 2), s)
            put(im, tspr(OUTRO, fitF(OUTRO, "Bold", 54, 800), DARK, False), W / 2, 1106, ease(k * 2), s)
        put(im, tspr("@ieltswithteacherjak", F("Medium", 44), LAV), W / 2, 1265, ease(prog(t, 1.35, .4)))
    return f

# ---------- quiz scenes ----------
CD0, CDS, REV, QD = .45, .8, 2.85, 5.0
def countdown(im, t):
    for i, nn in enumerate(("3", "2", "1")):
        st = CD0 + i * CDS
        if st <= t < st + CDS:
            p = (t - st) / CDS; cx, cy, r = W // 2, 1270, 92; d = ImageDraw.Draw(im)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 32, 100), outline=LAV_L, width=6)
            d.arc((cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8), -90, -90 + 360 * (1 - p), fill=(245, 120, 160), width=12)
            put(im, tspr(nn, F("Bold", 110), WHITE, False), cx, cy - 6, 1.0, 1.25 - .25 * ease(p * 3))

def q_scenes(c):
    def qscene(qi):
        a_, b_, opts, ans, word, why = c["qs"][qi]
        def f(im, t, gt):
            rk = t - REV
            wink = "wink" if .1 < rk < .8 else "smile"
            avatar(im, 150, 210, 170 * (back(prog(t, -.3, .45)) if qi == 0 else 1), wink, 1.0, gt, glow=False)
            hk = c.get("hook", ["POP", "QUIZ"])
            kinetic(im, hk, 330 if hk == ["POP", "QUIZ"] else 352, fitF(" ".join(hk), "Bold", 120, 760), [WHITE, c.get("hc", AMB)], t, -.4 if qi == 0 else -.1, .1, .35)
            put(im, pill_spr(f"Question {qi + 1}/2 · {c['topic']}", AMB, AMB_D), W / 2, 470, ease(prog(t, -.3, .3)))
            k = prog(t, -.3, .35); s = .85 + .15 * spring(k)
            put(im, gspr(940, 170), W / 2, 650, ease(k * 2), s)
            blank = word if rk > 0 else "_____"; full = a_ + blank + b_; f_ = fitF(a_ + "_____" + b_, "Bold", 70, 860)
            x0 = W / 2 - f_.getlength(full) / 2
            left_text(im, a_, f_, WHITE, x0, 645, ease(k * 2))
            left_text(im, blank, f_, GRN if rk > 0 else LAV, x0 + f_.getlength(a_), 645, ease(k * 2))
            left_text(im, b_, f_, WHITE, x0 + f_.getlength(a_ + blank), 645, ease(k * 2))
            side = c.get("layout") == "side" and len(opts) == 2; three = len(opts) == 3
            for i, o in enumerate(opts):
                kk = prog(t, -.15 + i * .1, .35)
                if side: cx_, cy = W / 2 + (i * 2 - 1) * 240, 900
                elif three: cx_, cy = W / 2, 830 + i * 140
                else: cx_, cy = W / 2, 860 + i * 175
                if kk <= 0: continue
                right = rk > 0 and i == ans; wrong = rk > 0 and i != ans; rr = clamp(rk * 3) if rk > 0 else 0
                sc = .85 + .15 * spring(kk) + (.05 * math.sin(clamp(rk / .35) * math.pi) if right else 0)
                bw, bh = (440, 170) if side else (720, 120 if three else 135)
                put(im, gspr(bw, bh, tint=GRN if right else WHITE, fa=.11 + .7 * rr * right, ba=.42), cx_, cy, ease(kk * 2) * (1 - .45 * rr * wrong), sc)
                f2 = fitF(o, "Bold", 62, bw - 60); tw = f2.getlength(o)
                put(im, tspr(o, f2, GRN_D if right else WHITE, not right), cx_, cy - 4, ease(kk * 2) * (1 - .45 * rr * wrong), sc)
                if wrong:
                    x = cx_ - tw / 2 - 12; ImageDraw.Draw(im).rounded_rectangle((x, cy - 8, x + (tw + 24) * ease(rk / .3), cy + 6), 7, fill=RED_D)
                if right:
                    ix, iy = (int(cx_ + 170), cy - 70) if side else (W // 2 + 330, cy - 40)
                    icon(im, "check", ix, iy, back(prog(rk, .1, .35))); sparkle(im, ix, iy, prog(rk, .2, .6), GRN, rad=100)
            if rk <= 0: countdown(im, t)
            else:
                kk = ease(prog(rk, .35, .4)); put(im, gspr(860, 130, tint=(40, 32, 100), fa=.85, ba=.3), W / 2, 1270, kk, .8 + .2 * spring(prog(rk, .35, .5)))
                put(im, tspr(why, fitF(why, "Bold", 50, 780), AMB, False), W / 2, 1266, kk)
        return f
    def trick(im, t, gt):
        badge(im, t, gt, pop=True)
        kinetic(im, ["THE", "TRICK"], 420, F("Bold", 120), [WHITE, AMB], t, .05, .15, .45)
        for i, (hw, rest, col) in enumerate(c["trick"]):
            k = prog(t, .5 + i * .45, .5)
            if k <= 0: continue
            x = W / 2 + (1 - spring(k)) * 750; cy = 640 + i * 175
            put(im, gspr(900, 140), x, cy, ease(k * 2))
            f_ = fitF(hw + rest, "Bold", 62, 780); tot = f_.getlength(hw + rest); x0 = x - tot / 2
            lay = Image.new("RGBA", (W, 100), (0, 0, 0, 0))
            ImageDraw.Draw(lay).rounded_rectangle((x0 - 10, 18, x0 + f_.getlength(hw) + 10, 86), 14, fill=col + (150,)); im.paste(lay, (0, int(cy - 52)), lay)
            left_text(im, hw, f_, WHITE, x0, cy - 4, ease(k * 2)); left_text(im, rest, f_, WHITE, x0 + f_.getlength(hw), cy - 4, ease(k * 2))
        ye = 640 + (len(c["trick"]) - 1) * 175 + 195
        kk = ease(prog(t, 1.5, .4)); put(im, tspr(c["extra"], fitF(c["extra"], "Bold", 54, 900), LAV), W / 2, ye, kk)
        k2 = ease(prog(t, 1.9, .4)); put(im, tspr("Comment your score: 0/2, 1/2 or 2/2", F("Medium", 46), WHITE), W / 2, ye + 100, k2)
    sfx = lambda: [(CD0 + i * CDS, "tick") for i in range(3)] + [(REV, "right"), (REV + .1, "wrong")]
    return [(qscene(0), QD, False, [(.05, "hello")] + sfx()), (qscene(1), QD, False, sfx()),
            (trick, 3.4, True, [(.5, "tick"), (.95, "tick")]), (outro(c["out_sub"]), 3.8, False, [(1.5, "wink")])]

SCENES = v_scenes(VOCAB[NAME]) if NAME in VOCAB else q_scenes(QUIZ[NAME])
STARTS = np.cumsum([0] + [s[1] for s in SCENES])[:-1]; TOTAL = sum(s[1] for s in SCENES)

def render_to(idx, out):
    dur = SCENES[idx][1]; n = int(round(dur * FPS)); tmp = f"{out}/p{idx}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    prev = None
    for i in range(n):
        t = i / FPS; o, prev = finish(frame(idx, t), prev, STARTS[idx] + t, i); p.stdin.write(o.tobytes())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, f"{out}/p{idx}.mp4")

if __name__ == "__main__":
    mode = sys.argv[2]
    if mode == "stills":
        ims = []
        for i, s in enumerate(SCENES):
            for t in (min(.05, s[1] - .1), s[1] - .45):
                o, _ = finish(frame(i, t), None, STARTS[i] + t, 0); ims.append(o.resize((216, 384)))
        cimg = Image.new("RGB", (216 * len(ims), 384)); [cimg.paste(im, (k * 216, 0)) for k, im in enumerate(ims)]
        os.makedirs("/home/claude/reel/kit", exist_ok=True); cimg.save(f"/home/claude/reel/kit/{NAME}_contact.png")
    elif mode == "nscenes": print(len(SCENES))
    elif mode == "scene":
        os.makedirs(sys.argv[4], exist_ok=True); render_to(int(sys.argv[3]), sys.argv[4])
    elif mode == "final":
        out, name = sys.argv[3], sys.argv[4]
        sys.path.insert(0, "/home/claude/reel"); import music_kit
        ev = []
        for i, s in enumerate(SCENES):
            if i: ev.append((STARTS[i], "swish"))
            ev += [(STARTS[i] + a, k) for a, k in s[3]]
        music_kit.make(ev, TOTAL, f"{out}/music.wav")
        open(f"{out}/list.txt", "w").write("".join(f"file 'p{i}.mp4'\n" for i in range(len(SCENES))))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-c", "copy", f"{out}/v.mp4"], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{out}/v.mp4", "-i", f"{out}/music.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", "acompressor=threshold=-22dB:ratio=2.5:attack=10:release=150:makeup=3,alimiter=limit=0.8:level=disabled,volume=-1.5dB",
                        "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", f"{out}/{name}"], check=True)
        print(name, round(TOTAL, 1))

"""Configurable 'POV: you can't stop saying X' meme (based on meme2), with fitted text."""
import os, sys, math
os.environ.setdefault("OUTRO", "Follow for a daily English fix")
_src = open("/home/claude/reel/meme2.py").read().rsplit('if __name__ == "__main__":', 1)[0]
CFGS_M = {
 "returnback": dict(pov="POV: you can’t stop saying “return back”",
     qa=[(0.15, "Where will you go?", 0.75, "I’ll return back home."), (1.6, "And tomorrow?", 2.2, "Return back to work."),
         (3.0, "After the holiday?", 3.55, "I’ll return back… again.")],
     counter="“back” counter: {n}", loop="Return back… return back…", final=39, tomb="Killed by “back” ×39",
     fix_title="“Return” already means “go back”", fix=["I’ll return home.", "I’ll go back home.", "She returned to work."],
     out="2026-12-01-return-back-meme"),
 "emphasize": dict(pov="POV: you can’t stop saying “emphasize on”",
     qa=[(0.15, "What’s your focus?", 0.75, "Emphasize on teamwork."), (1.6, "Why is it important?", 2.2, "Emphasize on safety!"),
         (3.0, "Anything else?", 3.55, "Emphasize on… on…")],
     counter="“on” counter: {n}", loop="Emphasize on… emphasize on…", final=27, tomb="Killed by “on” ×27",
     fix_title="No “on” after “emphasize”", fix=["Let’s emphasize teamwork.", "Put emphasis on teamwork.", "The essay emphasizes safety."],
     out="2026-12-03-emphasize-on-meme"),
 "explainme": dict(pov="POV: you can\u2019t stop saying \u201cexplain me\u201d",
     qa=[(0.15, "Any questions?", 0.75, "Can you explain me?"), (1.6, "Explain what?", 2.2, "Explain me again!"),
         (3.0, "\u2026Explain WHAT?", 3.55, "Explain me\u2026 the question?")],
     counter="\u201cexplain me\u201d counter: {n}", loop="Explain me\u2026 explain me\u2026", final=33, tomb="Killed by \u201cexplain me\u201d \u00d733",
     fix_title="Explain something TO someone", fix=["Can you explain it to me?", "Can you explain this?", "Please explain the task to me."],
     out="2026-12-05-explain-me-meme"),
 "25years": dict(pov="POV: you say \u201cI have 25 years\u201d",
     qa=[(0.15, "How old are you?", 0.75, "I have 25 years."), (1.6, "Sorry?", 2.2, "I have 25 years!"),
         (3.0, "And your brother?", 3.55, "He has\u2026 30 years?")],
     counter="\u201chave years\u201d counter: {n}", loop="I have\u2026 I have\u2026 years\u2026", final=25, tomb="Killed by \u201cI have 25 years\u201d",
     fix_title="Use BE for age, not HAVE", fix=["I\u2019m 25.", "I\u2019m 25 years old.", "My brother is 30."],
     out="2026-12-06-i-have-25-years-meme"),
 "didntwent": dict(pov="Me in my IELTS Speaking test:",
     qa=[(0.15, "What did you do yesterday?", 0.75, "I didn’t went out."), (1.6, "Why not?", 2.2, "I didn’t went… rain."),
         (3.0, "Did you study?", 3.55, "I didn’t… went?")],
     counter="“didn’t went” counter: {n}", loop="I didn’t went… didn’t went…", final=31, tomb="Killed by “didn’t went” ×31",
     fix_title="After “didn’t”, use the base verb", fix=["I didn’t go out.", "She didn’t come.", "We didn’t see it."],
     out="2026-12-06-didnt-went-meme"),
 "interested": dict(pov="Examiner hears: “I am interesting”",
     qa=[(0.15, "What are your hobbies?", 0.75, "I am interesting in music."), (1.6, "Interesting?", 2.2, "Yes! I am very interesting!"),
         (3.0, "…Are you sure?", 3.55, "I am interesting in… me?")],
     counter="“interesting” counter: {n}", loop="I am interesting… interesting…", final=22, tomb="Killed by “I am interesting”",
     fix_title="Feelings use -ED: interested", fix=["I’m interested in music.", "I’m really interested in art.", "Music is interesting."],
     out="2026-12-07-interested-meme"),
 "borrow": dict(pov="POV: “Can you borrow me a pen?”",
     qa=[(0.15, "Let’s begin.", 0.75, "Can you borrow me your pen?"), (1.6, "Borrow you?", 2.2, "Yes, borrow me a pen!"),
         (3.0, "…You mean lend?", 3.55, "Borrow me… lend me… help?")],
     counter="“borrow me” counter: {n}", loop="Borrow me… borrow me…", final=18, tomb="Killed by “borrow me” ×18",
     fix_title="LEND = give. BORROW = take.", fix=["Can you lend me your pen?", "Can I borrow your pen?", "She lent me her pen."],
     out="2026-12-08-borrow-lend-meme"),
 "dontcan": dict(pov="3 seconds into my IELTS Speaking test:",
     qa=[(0.15, "Describe your city.", 0.75, "I don’t can describe it."), (1.6, "Just try.", 2.2, "Sorry, I don’t can."), (3.0, "Can you swim?", 3.55, "I don’t can… swim?")],
     counter="“don’t can” counter: {n}", loop="I don’t can… I don’t can…", final=29, tomb="Killed by “don’t can” ×29",
     fix_title="CAN has its own negative: can’t", fix=["I can’t describe it.", "I cannot swim.", "Sorry, I can’t do that."],
     out="2026-12-08-dont-can-meme"),
 "openlight": dict(pov="Rate this Speaking answer 1–10:",
     qa=[(0.15, "Describe your evening.", 0.75, "I open the light and study."), (1.6, "Open the light?", 2.2, "Yes, then I close the TV."),
         (3.0, "…Close the TV?", 3.55, "Open… close… the light?")],
     counter="“open the light” counter: {n}", loop="Open the light… open…", final=21, tomb="Killed by “open the light”",
     fix_title="Lights and TVs: turn on / turn off", fix=["I turn on the light.", "Please turn off the TV.", "Switch on the lamp."],
     out="2026-12-10-open-the-light-meme"),
 "peopleis": dict(pov="Things the examiner hears every day:",
     qa=[(0.15, "Describe your city.", 0.75, "The people is very friendly."), (1.6, "The people…?", 2.2, "People is kind. People is happy."),
         (3.0, "Anything else?", 3.55, "Everybody are… people is…")],
     counter="“people is” counter: {n}", loop="People is… people is…", final=34, tomb="Killed by “people is” ×34",
     fix_title="People is plural, so use ARE", fix=["People are very friendly.", "The people are kind.", "Everyone is happy."],
     out="2026-12-11-people-is-meme"),
 "livingsince": dict(pov="POV: “How long have you lived here?”",
     qa=[(0.15, "How long have you lived here?", 0.75, "I’m living here since 3 years."), (1.6, "Since 3 years?", 2.2, "Yes! Since 3 years ago!"),
         (3.0, "…For 3 years?", 3.55, "Since for… 3 years?")],
     counter="“since 3 years” counter: {n}", loop="Since 3 years… since…", final=26, tomb="Killed by “since 3 years”",
     fix_title="Present perfect + FOR a length of time", fix=["I’ve lived here for 3 years.", "I’ve lived here since 2023.", "I’ve been living here for 3 years."],
     out="2026-12-12-living-since-meme"),
 "metoo": dict(pov="When you answer “Me too” to a negative:",
     qa=[(0.15, "I don’t like exams.", 0.75, "Me too!"), (1.6, "So you like exams?", 2.2, "No! Me too don’t!"),
         (3.0, "…You mean “me neither”?", 3.55, "Me too neither?")],
     counter="“me too” counter: {n}", loop="Me too… me too…", final=19, tomb="Killed by “me too” ×19",
     fix_title="Agree with a negative: me neither", fix=["I don’t like it. – Me neither.", "I can’t swim. – Neither can I.", "I like it. – Me too."],
     out="2026-12-13-me-neither-meme"),
}
MCFG = CFGS_M[os.environ["MEME"]]
R = [('"POV: every answer starts with \\u201cI think\\u2026\\u201d", font("Bold", 38)', 'MCFG["pov"], fitf(MCFG["pov"], "Bold", 38, 900)'),
     ('f"\\u201cI think\\u201d counter: {n}", 0, 2, font("Bold", 54)', 'MCFG["counter"].format(n=n), 0, 2, fitf(MCFG["counter"].format(n=n), "Bold", 54, 600)'),
     ('600, 130, prog(t, tq, .3), -150, q, font("Bold", 46))', '600, 130, prog(t, tq, .3), -150, q, fitf(q, "Bold", 46, 540))'),
     ('640, 130, prog(t, ta, .3), 120, a, font("Bold", 52)', '640, 130, prog(t, ta, .3), 120, a, fitf(a, "Bold", 52, 580)'),
     ('"I think\\u2026 I think\\u2026", font("Bold", 52)', 'MCFG["loop"], fitf(MCFG["loop"], "Bold", 52, 580)'),
     ('n = 3 + int(44 * ease', 'n = 3 + int((MCFG["final"] - 3) * ease'),
     ('"Killed by \\u201cI think\\u201d \\u00d747", 526, yb - 230, font("Medium", 36)', 'MCFG["tomb"], 526, yb - 230, fitf(MCFG["tomb"], "Medium", 36, 400)')]
for a, b in R:
    a = a.encode('ascii').decode('unicode_escape')
    assert a in _src, a
    _src = _src.replace(a, b)
def fitf(txt, w, s, maxw):
    while s > 24 and font(w, s).measureText(txt) > maxw: s -= 2
    return font(w, s)
exec(_src)
QA = MCFG["qa"]

def sFix(cv, t, gt):
    flat_bg(cv, MINT, (134, 238, 198), gt, 3)
    slab(cv, 540, 360, "THE FIX", font("Bold", 150), NAVY, WHITE, prog(t, .05, .35), -3)
    k = ease(prog(t, .45, .4)); tt = MCFG["fix_title"]
    text(cv, tt, 540, 560 + (1 - k) * 20, fitf(tt, "Bold", 60, 960), NAVY, 255 * k)
    text(cv, "Say it like this:", 540, 640 + (1 - k) * 20, font("Medium", 44), NAVY, 255 * k)
    for i, ln in enumerate(MCFG["fix"]):
        kk = prog(t, .8 + i * .4, .4)
        if kk <= 0: continue
        s = lerp(.5, 1, spring(kk)); cy = 790 + i * 160
        cv.save(); cv.translate(540, cy); cv.scale(s, s); cv.saveLayerAlpha(None, int(255 * clamp(kk * 3)))
        rrect(cv, -430, -58, 430, 70, 50, P(NAVY, 60, blur=6)); rrect(cv, -430, -62, 430, 62, 50, P(WHITE))
        check_badge(cv, -370, 0, .55); text(cv, ln, 35, 0, fitf(ln, "Bold", 54, 620), NAVY)
        cv.restore(); cv.restore()
    pop = back(prog(t, 1.9, .5))
    jak(cv, 540, 1640 + (1 - pop) * 400, .55, gt, mouth="grin", blink=blink_at(t))
    if t > 3.3: speedlines(cv, prog(t, 3.3, .3))

SCENES = [(s1, 5.7), (s2, 3.4), (s3, 3.2), (sFix, 3.6), (sD, 3.6)]
STARTS = np.cumsum([0] + [d for _, d in SCENES])[:-1]; TOTAL = sum(d for _, d in SCENES)

if __name__ == "__main__":
    out = f"/home/claude/reel/meme3/{MCFG['out']}"; os.makedirs(out, exist_ok=True)
    m = sys.argv[1]
    if m == "stills":
        from PIL import Image
        ts = [float(x) for x in sys.argv[2].split(",")]
        ims = [Image.fromarray(draw(t)[:, :, [2, 1, 0]]).resize((270, 480)) for t in ts]
        c = Image.new("RGB", (270 * len(ims), 480)); [c.paste(im, (i * 270, 0)) for i, im in enumerate(ims)]; c.save(f"{out}/contact.png")
    elif m == "part":
        render(int(sys.argv[2]), int(sys.argv[3]), f"{out}/part{sys.argv[4]}.mp4")
    elif m == "sound":
        sound2(f"{out}/music.wav"); print(int(round(TOTAL * FPS)))

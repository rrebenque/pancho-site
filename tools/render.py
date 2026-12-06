"""Renders every Pancho download into _build/ (git-ignored). Inputs: tools/content.json, tools/posted.json, src/.
Usage: python3 tools/render.py [cards|phone|wallart|printables|covers|mockups|all]
Every file carries facebook.com/PanchoPandesalPH.
"""
import calendar, json, os, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = R + "/src/"; B = R + "/_build/"
C = json.load(open(R + "/tools/content.json"))
POSTED = json.load(open(R + "/tools/posted.json"))
URL = "facebook.com/PanchoPandesalPH"
CREAM = (251, 243, 230); INK = (58, 36, 22); BROWN = (154, 107, 63); ORANGE = (214, 122, 40); LINE = (232, 216, 194)

def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def font(name, size, var=None):
    f = ImageFont.truetype(S + "fonts/" + name, size)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f
def hand(size): return font("ShadowsIntoLightTwo.ttf", size)
def title(size): return font("PatrickHand.ttf", size)
def sans(size, w="Bold"): return font("Nunito.ttf", size, w)
def rgba(p): return Image.open(p).convert("RGBA")
def fit(im, w, h):
    im = im.copy(); im.thumbnail((w, h), Image.LANCZOS); return im
def ensure(p): os.makedirs(os.path.dirname(p), exist_ok=True)
LOGO = rgba(S + "brand/logo.png")
def logo(w):
    return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
def paste(c, im, x, y): c.paste(im, (int(x), int(y)), im)
def confetti(d, box, seed, cols, n=40, r=(4, 9)):
    rnd = random.Random(seed); x0, y0, x1, y1 = box
    for _ in range(n):
        x, y, s = rnd.randint(x0, x1), rnd.randint(y0, y1), rnd.randint(*r)
        col = rnd.choice(cols)
        if rnd.random() < .5: d.ellipse((x - s, y - s, x + s, y + s), fill=col)
        else: d.rounded_rectangle((x - s, y - s // 2, x + s, y + s // 2), 2, fill=col)
def wrap(d, text, f, maxw):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) > maxw and cur: lines.append(cur); cur = w
            else: cur = t
        lines.append(cur)
    return lines
def fit_text(d, text, maker, size, maxw, maxh, lh=1.25, maxlines=99, minsize=30):
    while True:
        f = maker(size); ls = wrap(d, text, f, maxw)
        if (len(ls) * size * lh <= maxh and len(ls) <= maxlines) or size <= minsize: return f, ls, size
        size -= 2
def block(d, lines, f, size, cx, top, fill, lh=1.25, colors=None):
    y = top
    for i, l in enumerate(lines):
        d.text((cx, y), l, font=f, fill=(colors[i] if colors else fill), anchor="ma"); y += int(size * lh)
    return y
def save_jpg(im, p, q=90): ensure(p); im.convert("RGB").save(p, quality=q, optimize=True, progressive=True); return p
def save_png(im, p): ensure(p); im.convert("RGB").save(p, optimize=True); return p

# ---------------- greeting cards (1080x1350). Label line sits at a fixed spot so site.js can redraw it with a name.
LABEL_Y = 778  # baseline; site.js clears y 744..792 and redraws
def card(setk, s, c, i):
    W, H, TOP = 1080, 1350, 700
    cv = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(cv)
    bg = hexc(s["bgs"][i % len(s["bgs"])])
    d.rectangle((0, 0, W, TOP), fill=bg)
    light = tuple(min(255, v + 18) for v in bg)
    for k in range(0, W + 120, 120):  # soft scallop where art meets paper
        d.ellipse((k - 70, TOP - 40, k + 70, TOP + 40), fill=CREAM)
    confetti(d, (40, 40, W - 40, TOP - 90), hash(setk + c["id"]) & 0xffff,
             [(255, 255, 255), light, (240, 190, 90), (225, 120, 100) if setk == "pasko" else (150, 190, 230)], 34)
    art = fit(rgba(S + f"scenes/{c['scene']}.png"), 600, 600)
    paste(cv, art, (W - art.width) / 2, TOP - art.height + 30)
    d.text((96, LABEL_Y), c["label"].upper(), font=sans(26, "ExtraBold"), fill=BROWN, anchor="ls")
    f = hand(56); y = 812
    for l in c["verse"].split("\n"):
        d.text((96, y), l, font=f, fill=INK); y += 74
    d.text((96, y + 14), s["footer"], font=hand(46), fill=ORANGE)
    lg = logo(170); paste(cv, lg, W - lg.width - 56, H - lg.height - 40)
    d.line((96, H - 118, W - lg.width - 90, H - 118), fill=LINE, width=2)
    d.text((96, H - 70), URL, font=sans(26, "SemiBold"), fill=BROWN, anchor="ls")
    return cv

def do_cards():
    for k, s in C["sets"].items():
        for i, c in enumerate(s["cards"]):
            save_png(card(k, s, c, i), B + f"cards/{k}/pancho-{k}-{c['id']}.png")
        print("cards", k, len(s["cards"]))

# ---------------- phone: mood wallpapers (posted lines + their art) and 2027 lock-screen calendar (1080x2400)
def moods_with_art(): return [m for m in POSTED["moods"] if m.get("art")]
def mood_card(m, W=1080):
    """The posted mood card look: art with the line in its empty middle band, at width W (4:5)."""
    H = int(W * 1.25); k = W / 1080
    art = Image.open(S + "art/" + m["art"]).convert("RGB").resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(art)
    b0, b1 = (m.get("band") or [425, 835])
    top, bot = (b0 + 12) * k, (b1 - 12) * k
    f, ls, sz = fit_text(d, m["text"].replace("\n", " "), hand, int(118 * k), W - 140 * k, bot - top, 1.2, 3, int(50 * k))
    h = len(ls) * int(sz * 1.2)
    block(d, ls, f, sz, W / 2, top + (bot - top - h) / 2, INK, 1.2)
    lg = logo(int(140 * k)); paste(art, lg, W - lg.width - 32 * k, H - lg.height - 28 * k)
    return art
def wallpaper(m):
    W, H = 1080, 2400
    art = mood_card(m)
    bg = art.getpixel((20, 20))
    cv = Image.new("RGB", (W, H), bg); cv.paste(art, (0, 760))
    d = ImageDraw.Draw(cv)
    d.text((W // 2, 2200), URL, font=sans(28, "SemiBold"), fill=BROWN, anchor="ma")
    return cv
def month_page(year, mi, name, text, face):
    W, H = 1080, 2400
    cv = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(cv)
    d.text((W // 2, 860), f"{name} {year}", font=title(88), fill=INK, anchor="ma")
    block(d, text.split("|"), hand(50), 50, W // 2, 975, BROWN, 1.3)
    weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(year, mi)
    gx, gw = 120, W - 240; cw = gw / 7; gy = 1170
    for i, wd in enumerate(["L", "L", "M", "M", "H", "B", "S"]):
        d.text((gx + cw * i + cw / 2, gy), wd, font=sans(28, "ExtraBold"), fill=ORANGE if i == 0 else BROWN, anchor="ma")
    for r, wk in enumerate(weeks):
        for c, day in enumerate(wk):
            if day: d.text((gx + cw * c + cw / 2, gy + 74 + r * 92), str(day), font=sans(38, "SemiBold"), fill=ORANGE if c == 0 else INK, anchor="ma")
    fc = fit(rgba(S + f"faces/{face}.png"), 300, 300); paste(cv, fc, (W - fc.width) / 2, 1790)
    d.text((W // 2, 2160), URL, font=sans(28, "SemiBold"), fill=BROWN, anchor="ma")
    return cv
def do_phone():
    for m in moods_with_art():
        save_jpg(wallpaper(m), B + f"wallpapers/pancho-wallpaper-{m['id'].lower()}.jpg", 90)
    for i, (name, text, face) in enumerate(C["calendar"], 1):
        save_png(month_page(2027, i, name, text, face), B + f"calendar/pancho-2027-{i:02d}-{name.lower()}.png")
    print("phone done")

# ---------------- wall art posters (jokes): 8x10, A4, 11x14 at 300 dpi
WA_SZ = [("8x10", 2400, 3000), ("a4", 2480, 3508), ("11x14", 3300, 4200)]
JOKES = {j["id"]: j for j in POSTED["jokes"]}
def poster(j, bg, W, H):
    k = W / 2400
    cv = Image.new("RGB", (W, H), hexc(bg)); d = ImageDraw.Draw(cv)
    m = int(110 * k); d.rounded_rectangle((m, m, W - m, H - m), int(60 * k), outline=(255, 255, 255), width=int(10 * k))
    parts = j["text"].split("\n"); setup, punch = " ".join(parts[:-1]) or parts[0], parts[-1] if len(parts) > 1 else ""
    maxw = W - 2 * int(260 * k)
    f1, l1, s1 = fit_text(d, setup, hand, int(240 * k), maxw, H * .3, 1.22)
    f2, l2, s2 = fit_text(d, punch, hand, int(s1 * 1.05), maxw, H * .2, 1.22) if punch else (f1, [], s1)
    h = len(l1) * s1 * 1.22 + (int(60 * k) + len(l2) * s2 * 1.22 if l2 else 0)
    face = fit(rgba(S + f"faces/{j.get('face') or 'smile'}.png"), int(1000 * k), int(1000 * k))
    total = h + int(120 * k) + face.height
    y = (H - total) / 2 - int(60 * k)
    y = block(d, l1, f1, s1, W / 2, y, INK, 1.22)
    if l2: y = block(d, l2, f2, s2, W / 2, y + int(60 * k), ORANGE, 1.22)
    paste(cv, face, (W - face.width) / 2, y + int(120 * k))
    lg = logo(int(330 * k)); paste(cv, lg, (W - lg.width) / 2, H - int(560 * k))
    d.text((W / 2, H - int(250 * k)), URL, font=sans(int(56 * k), "SemiBold"), fill=BROWN, anchor="ma")
    return cv
def do_wallart():
    for i, jid in enumerate(C["wallart"]):
        j = JOKES[jid]; bg = C["wallart_bgs"][i % len(C["wallart_bgs"])]
        for sz, w, h in WA_SZ:
            save_jpg(poster(j, bg, w, h), B + f"wallart/pancho-wallart-{jid.lower()}-{sz}.jpg", 88)
    print("wallart done")

# ---------------- printables (A4 PDFs at 200 dpi)
A4 = (1654, 2339); A4L = (2339, 1654)
def pdf(pages, p):
    ensure(p); pages = [x.convert("RGB") for x in pages]
    pages[0].save(p, save_all=True, append_images=pages[1:], resolution=200, quality=88)
    return p
def foot(cv, d, W, H):
    lg = logo(150); paste(cv, lg, W - lg.width - 80, H - lg.height - 60)
    d.text((90, H - 90), URL, font=sans(30, "SemiBold"), fill=BROWN, anchor="ls")
SCENES_M = ["celebrate", "heart_kilig", "rain_umbrella", "sleepy", "rice_bowl", "study", "rain_umbrella", "broke_wallet", "xmas_lights", "money_happy", "receipt_shock", "xmas_gift"]
BG_M = ["#F9E3B8", "#F6D7D2", "#FBE9D3", "#D9EBD9", "#F9E3B8", "#DCE4F5", "#DCE4F5", "#E6DBF5", "#FBE9D3", "#F6D7D2", "#E6DBF5", "#D9EBD9"]
def wall_month(i, name, text):
    W, H = A4; cv = Image.new("RGB", A4, CREAM); d = ImageDraw.Draw(cv)
    d.rectangle((0, 0, W, 1010), fill=hexc(BG_M[i]))
    confetti(d, (60, 60, W - 60, 900), i * 7, [(255, 255, 255), (240, 190, 90)], 30, (5, 12))
    sc = fit(rgba(S + f"scenes/{SCENES_M[i]}.png"), 640, 640); paste(cv, sc, W - sc.width - 90, 1010 - sc.height + 40)
    d.text((110, 170), name, font=title(170), fill=INK)
    d.text((114, 380), "2027", font=title(90), fill=BROWN)
    block(d, text.split("|"), hand(62), 62, 110 + 380, 560, INK, 1.3)
    weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(2027, i + 1)
    gx, gy, cw, rh = 90, 1110, (W - 180) / 7, 168
    for c, wd in enumerate(["Linggo", "Lunes", "Martes", "Miy", "Huwebes", "Biyernes", "Sabado"]):
        d.text((gx + cw * c + cw / 2, gy), wd, font=sans(30, "ExtraBold"), fill=ORANGE if c == 0 else BROWN, anchor="ma")
    for r in range(len(weeks)):
        for c, day in enumerate(weeks[r]):
            x0, y0 = gx + cw * c, gy + 60 + r * rh
            d.rectangle((x0, y0, x0 + cw, y0 + rh), outline=LINE, width=3)
            if day: d.text((x0 + 18, y0 + 12), str(day), font=sans(40, "Bold"), fill=ORANGE if c == 0 else INK)
    foot(cv, d, W, H); return cv
def wall_cover():
    W, H = A4; cv = Image.new("RGB", A4, CREAM); d = ImageDraw.Draw(cv)
    d.text((W / 2, 300), "2027", font=title(300), fill=INK, anchor="ma")
    d.text((W / 2, 640), "kalendaryo ni Pancho", font=hand(110), fill=BROWN, anchor="ma")
    pb = fit(rgba(S + "brand/pancho_base.png"), 900, 900); paste(cv, pb, (W - pb.width) / 2, 900)
    d.text((W / 2, 1900), "isang taon na naman. kaya natin 'to.", font=hand(70), fill=ORANGE, anchor="ma")
    foot(cv, d, W, H); return cv
def budget():
    W, H = A4; cv = Image.new("RGB", A4, CREAM); d = ImageDraw.Draw(cv)
    d.text((110, 120), "Budget Planner", font=title(130), fill=INK)
    d.text((114, 290), "kinsenas at katapusan. para may matira kahit konti.", font=hand(54), fill=BROWN)
    fc = fit(rgba(S + "scenes/broke_wallet.png"), 380, 380); paste(cv, fc, W - fc.width - 70, 60)
    d.text((110, 450), "Buwan: ______________________", font=sans(36, "SemiBold"), fill=INK)
    cols = [("Kinsenas (ika-15)", 110), ("Katapusan (ika-30)", W // 2 + 20)]
    rows = ["Sweldo", "Kuryente", "Tubig", "Upa / Hulog", "Load at Internet", "Pamasahe", "Pagkain at Grocery", "Utang na babayaran", "Ipon", "Para sa sarili", "Iba pa"]
    for name, x in cols:
        cw = W // 2 - 130
        d.rounded_rectangle((x, 560, x + cw, 620), 18, fill=hexc("#F9E3B8"))
        d.text((x + cw / 2, 590), name, font=sans(34, "ExtraBold"), fill=INK, anchor="mm")
        y = 650
        for rname in rows:
            d.text((x + 10, y + 40), rname, font=sans(30, "SemiBold"), fill=INK, anchor="ls")
            d.text((x + cw - 230, y + 40), "₱", font=sans(30, "SemiBold"), fill=BROWN, anchor="ls")
            d.line((x + cw - 200, y + 44, x + cw - 10, y + 44), fill=LINE, width=3); y += 92
        d.rounded_rectangle((x, y + 10, x + cw, y + 90), 18, outline=ORANGE, width=4)
        d.text((x + 20, y + 62), "Natira:  ₱", font=sans(34, "ExtraBold"), fill=ORANGE, anchor="ls")
    d.text((110, 1950), "Paalala ni Pancho: unahin ang ipon, hindi ang add to cart.", font=hand(52), fill=BROWN)
    foot(cv, d, W, H); return cv
def ulam():
    W, H = A4L; cv = Image.new("RGB", A4L, CREAM); d = ImageDraw.Draw(cv)
    d.text((100, 90), "Ulam Planner", font=title(120), fill=INK)
    d.text((104, 240), "para hindi na itanong araw-araw kung ano ang ulam.", font=hand(52), fill=BROWN)
    fc = fit(rgba(S + "scenes/rice_bowl.png"), 330, 330); paste(cv, fc, W - fc.width - 60, 30)
    days = ["Lunes", "Martes", "Miyerkules", "Huwebes", "Biyernes", "Sabado", "Linggo"]
    meals = ["Almusal", "Tanghalian", "Hapunan"]
    gx, gy, lw = 100, 380, 300; cw = (W - 200 - lw - 520) / 7; rh = 250
    for c, dy in enumerate(days):
        x = gx + lw + c * cw
        d.rounded_rectangle((x + 4, gy, x + cw - 4, gy + 60), 14, fill=hexc("#F9E3B8"))
        d.text((x + cw / 2, gy + 30), dy, font=sans(28, "ExtraBold"), fill=INK, anchor="mm")
    for r, ml in enumerate(meals):
        y = gy + 80 + r * rh
        d.text((gx, y + rh / 2), ml, font=sans(34, "ExtraBold"), fill=BROWN, anchor="lm")
        for c in range(7):
            x = gx + lw + c * cw; d.rounded_rectangle((x + 4, y, x + cw - 4, y + rh - 14), 14, outline=LINE, width=3)
    lx = W - 100 - 480
    d.rounded_rectangle((lx, gy, lx + 480, gy + 80 + 3 * rh - 14), 18, outline=ORANGE, width=4)
    d.text((lx + 240, gy + 40), "Listahan sa palengke", font=sans(32, "ExtraBold"), fill=ORANGE, anchor="mm")
    for k in range(13):
        yy = gy + 120 + k * 56; d.text((lx + 30, yy + 30), "☐", font=font("Nunito.ttf", 30), fill=BROWN); d.line((lx + 80, yy + 40, lx + 450, yy + 40), fill=LINE, width=3)
    foot(cv, d, W, H); return cv
def thumb(page, p, w=480):
    im = page.convert("RGB"); im.thumbnail((w, w * 2)); return save_jpg(im, p, 88)
def do_printables():
    pages = [wall_cover()] + [wall_month(i, n, t) for i, (n, t, _) in enumerate(C["calendar"])]
    pdf(pages, B + "printables/pancho-2027-wall-calendar.pdf"); thumb(pages[1], B + "printables/thumbs/calendar.jpg")
    b = budget(); pdf([b], B + "printables/pancho-budget-planner.pdf"); thumb(b, B + "printables/thumbs/budget.jpg")
    u = ulam(); pdf([u], B + "printables/pancho-ulam-planner.pdf"); thumb(u, B + "printables/thumbs/ulam.jpg", 679)
    print("printables done")

# ---------------- Facebook covers (1640x624; text kept in the middle so phones don't crop it)
def cover(i, text, scene, bg):
    W, H = 1640, 624
    cv = Image.new("RGB", (W, H), hexc(bg)); d = ImageDraw.Draw(cv)
    confetti(d, (40, 30, W - 40, H - 30), i * 13, [(255, 255, 255)], 26, (4, 8))
    src = S + f"scenes/{scene}.png" if os.path.exists(S + f"scenes/{scene}.png") else S + f"faces/{scene}.png"
    sz0 = 470 if "scenes" in src else 380
    sc = fit(rgba(src), sz0, sz0); paste(cv, sc, 1080 + (470 - sc.width) / 2, H - sc.height - 60)
    lines = text.split("|")
    sz = 86
    while max(d.textlength(l, font=hand(sz)) for l in lines) > 760: sz -= 2
    f = hand(sz)
    block(d, lines, f, sz, 700, H / 2 - len(lines) * sz * 1.25 / 2 - 20, INK, 1.25)
    d.text((700, H - 70), URL, font=sans(24, "SemiBold"), fill=BROWN, anchor="ma")
    return cv
def do_covers():
    for i, (t, sc, bg) in enumerate(C["covers"], 1):
        save_png(cover(i, t, sc, bg), B + f"covers/pancho-fb-cover-{i:02d}.png")
    print("covers done")

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for k, fn in [("cards", do_cards), ("phone", do_phone), ("wallart", do_wallart), ("printables", do_printables), ("covers", do_covers)]:
        if what in (k, "all"): fn()

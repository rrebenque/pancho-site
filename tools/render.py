"""Renders every Pancho download into _build/ (git-ignored). Inputs: tools/content.json, tools/posted.json, src/.
Usage: python3 tools/render.py [cards|phone|wallart|printables|covers|mockups|all]
Every file carries facebook.com/PanchoPandesalPH.
"""
import calendar, json, os, re, sys, random
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageFilter, ImageOps

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = R + "/src/"; B = R + "/_build/"
C = json.load(open(R + "/tools/content.json"))
POSTED = json.load(open(R + "/tools/posted.json"))
HOL = C.get("holidays_2027", {})
def hol(m, d): return HOL.get(f"{m:02d}-{d:02d}")
URL = "facebook.com/PanchoPandesalPH"
CREAM = (251, 243, 230); INK = (58, 36, 22); BROWN = (154, 107, 63); ORANGE = (214, 122, 40); LINE = (232, 216, 194)

# Our fonts have no peso sign, so draw it as "P" with two bars.
_text, _tlen = ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength
def _peso_text(self, xy, text, fill=None, font=None, anchor=None, **kw):
    if "\u20b1" not in str(text): return _text(self, xy, text, fill=fill, font=font, anchor=anchor, **kw)
    t = text.replace("\u20b1", "P"); a = font.getbbox(t, anchor=anchor or "la"); b = font.getbbox(t, anchor="ls")
    ox, oy = xy[0] + a[0] - b[0], xy[1] + a[1] - b[1]
    _text(self, (ox, oy), t, fill=fill, font=font, anchor="ls", **kw)
    l, top, r, _ = font.getbbox("P", anchor="ls"); h = -top; wd = max(1, int(h * .075))
    for i, ch in enumerate(text):
        if ch == "\u20b1":
            x = ox + _tlen(self, t[:i], font=font)
            for k in (.78, .60): self.line((x + l - h * .12, oy - h * k, x + r + h * .06, oy - h * k), fill=fill, width=wd)
def _peso_len(self, text, *a, **kw): return _tlen(self, str(text).replace("\u20b1", "P"), *a, **kw)
ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength = _peso_text, _peso_len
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
def hearts(d, box, seed, cols, n=20):
    rnd = random.Random(seed); x0, y0, x1, y1 = box
    for _ in range(n):
        x, y, r = rnd.randint(x0, x1), rnd.randint(y0, y1), rnd.randint(7, 15); col = rnd.choice(cols)
        d.ellipse((x - r, y - r, x, y), fill=col); d.ellipse((x, y - r, x + r, y), fill=col)
        d.polygon([(x - r, y - r // 2), (x + r, y - r // 2), (x, y + r)], fill=col)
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

# ---------------- greeting cards (1080x1350), bold editorial layout. The label line sits at a fixed spot so site.js can redraw it with a name.
LABEL_Y = 130  # baseline; site.js clears y 100..146 with a strip of background taken from y 44
def serif(size): return font("fraunces-latin-600-normal.woff2", size)
def serif_it(size): return font("fraunces-latin-400-italic.woff2", size)
def tint(im, col):
    o = Image.new("RGBA", im.size, col + (255,)); o.putalpha(im.getchannel("A")); return o
def grain(im, seed, a=.16):
    n = Image.frombytes("L", im.size, random.Random(seed).randbytes(im.width * im.height)).point(lambda v: 100 + v * 56 // 255)
    return Image.blend(im, ImageChops.overlay(im, Image.merge("RGB", (n, n, n))), a)
def split_greeting(s, c):
    """(headline, body lines): the card's own greeting line if it has one, otherwise the set's greeting."""
    ls = c["verse"].split("\n")
    key = s["footer"].lower().rstrip("!.")[:7]  # "congrat" also has to match "Congrats"
    if key.startswith("congrat"): key = "congrat"
    for n, l in enumerate(ls):
        if l.lower().startswith(key) or (key == "pagalin" and n == 0 and l.startswith("Pagaling")):
            m = re.match(r"(.+?[!.])\s+(.+)", l)
            head, rest = (m.group(1), [m.group(2)]) if m else (l, [])
            return head, ls[:n] + rest + ls[n + 1:]
    return s["footer"], ls
def card(setk, s, c, i):
    W, H = 1080, 1350
    pal = C["palettes"][setk]; bg, fg, accent = (hexc(v) for v in pal[i % len(pal)])
    seed = sum(map(ord, setk + c["id"]))
    cv = grain(Image.new("RGB", (W, H), bg), seed); d = ImageDraw.Draw(cv)
    d.text((90, LABEL_Y), c["label"].upper(), font=sans(26, "ExtraBold"), fill=accent, anchor="ls")
    head, body = split_greeting(s, c)
    size = 176
    while True:
        f = serif(size); hl = wrap(d, head, f, W - 170)
        head_end = 180 + len(hl) * int(size * 1.06)
        end = head_end + 84 + len(body) * 62
        fits = end <= H - 370 and len(hl) <= 4 and all(d.textlength(l, font=f) <= W - 160 for l in hl)
        if fits or size <= 72: break
        size -= 4
    y = 180
    for l in hl:
        d.text((86, y), l, font=f, fill=fg); y += int(size * 1.06)
    ry = max(head_end + 30, y - int(size * 1.06) + f.getbbox(hl[-1])[3] + 28)  # stay clear of descenders
    d.line((90, ry, 190, ry), fill=accent, width=3)
    y = ry + 42
    for l in body:
        d.text((90, y), l, font=serif_it(43), fill=fg); y += 62
    full = rgba(S + f"scenes/{c['scene']}.png"); ref = rgba(S + "scenes/heart_kilig.png").getbbox()
    art = full.crop(full.getbbox())
    k = min(330 / (ref[2] - ref[0]), 440 / art.width, 330 / art.height)
    art = art.resize((int(art.width * k), int(art.height * k)), Image.LANCZOS)
    paste(cv, art, W - art.width - 60, H - art.height - 60)
    lg = tint(logo(140), fg); paste(cv, lg, 90, H - lg.height - 118)
    d = ImageDraw.Draw(cv)
    d.text((90, H - 68), URL, font=sans(24, "SemiBold"), fill=accent, anchor="ls")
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
THEME_ART = {"work": ["laptop_work", "tired_slump", "coffee_scared"], "daily life": ["shrug", "thinking", "phone_scroll", "sleepy"], "december": ["xmas_lights", "xmas_gift"],
    "holiday": ["xmas_gift"], "pancho lore": ["wave_hi", "thinking", "celebrate"], "money": ["broke_wallet", "money_happy", "receipt_shock"], "feelings": ["thinking", "heartbreak", "tired_slump"],
    "food": ["rice_bowl"], "weekend": ["sleepy", "celebrate"], "family": ["heart_kilig", "wave_hi"], "weather": ["rain_umbrella"], "friends": ["celebrate", "phone_shock"],
    "commute": ["tired_slump", "phone_scroll"], "love": ["heart_kilig", "heartbreak"], "school": ["study"]}
THEME_BG = {"work": "#DCE4F5", "daily life": "#FBE9D3", "december": "#F6D7D2", "holiday": "#F6D7D2", "pancho lore": "#F9E3B8", "money": "#D9EBD9", "feelings": "#E6DBF5",
    "food": "#F9E3B8", "weekend": "#D9EBD9", "family": "#FBE9D3", "weather": "#DCE4F5", "friends": "#E6DBF5", "commute": "#DCE4F5", "love": "#F6D7D2", "school": "#FBE9D3"}
def wallpaper_v1(m):
    W, H = 1080, 2400; n = int(m["id"][3:])
    bg = hexc(THEME_BG.get(m["theme"], "#FBE9D3")); cv = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(cv)
    confetti(d, (60, 800, W - 60, 1000), n, [(255, 255, 255)], 14, (4, 8))
    f, ls, sz = fit_text(d, m["text"].replace("\n", " "), hand, 104, W - 180, 420, 1.2, 4, 56)
    y = block(d, ls, f, sz, W / 2, 1040, INK, 1.2)
    arts = THEME_ART.get(m["theme"], ["smile"]); sc = arts[n % len(arts)]
    art = fit(rgba(S + f"scenes/{sc}.png"), 640, 640); paste(cv, art, (W - art.width) / 2, max(y + 40, 1480))
    lg = logo(120); paste(cv, lg, W - lg.width - 60, 2130)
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
            if not day: continue
            cx, cy = gx + cw * c + cw / 2, gy + 74 + r * 92
            if hol(mi, day): d.ellipse((cx - 32, cy - 10, cx + 32, cy + 54), fill=(246, 215, 190))
            d.text((cx, cy), str(day), font=sans(38, "SemiBold"), fill=ORANGE if (c == 0 or hol(mi, day)) else INK, anchor="ma")
    hs = [f"{dd} {HOL[k]}" for k in sorted(HOL) if int(k[:2]) == mi for dd in [int(k[3:])]]
    if hs:
        f = sans(24, "SemiBold"); y = gy + 74 + len(weeks) * 92 + 6
        for t in hs[:4]: d.text((W // 2, y), t, font=f, fill=BROWN, anchor="ma"); y += 34
    fc = fit(rgba(S + f"faces/{face}.png"), 260, 260); paste(cv, fc, (W - fc.width) / 2, 1860)
    d.text((W // 2, 2160), URL, font=sans(28, "SemiBold"), fill=BROWN, anchor="ma")
    return cv
def do_phone():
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
            if day:
                h = hol(i + 1, day)
                if h: d.rectangle((x0 + 3, y0 + 3, x0 + cw - 3, y0 + rh - 3), fill=(252, 232, 210))
                d.text((x0 + 18, y0 + 12), str(day), font=sans(40, "Bold"), fill=ORANGE if (c == 0 or h) else INK)
                if h:
                    fl = sans(19, "SemiBold"); ls = wrap(d, h, fl, cw - 24)
                    for k, l in enumerate(ls[:3]): d.text((x0 + 14, y0 + rh - 22 - (len(ls[:3]) - k) * 24), l, font=fl, fill=BROWN)
    d.text((90, H - 150), "May kulay: holiday at special non-working day (Proclamation No. 1427).", font=sans(24, "SemiBold"), fill=BROWN)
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
MOODS = {m["id"]: m for m in POSTED["moods"]}
def bookmark_pages():
    W, H = A4; ids = C["bookmarks"]; pages = []
    bw, bh, gap = 340, 1500, 48; x0 = (W - 4 * bw - 3 * gap) // 2; y0 = 330
    for p in range(0, len(ids), 4):
        cv = Image.new("RGB", A4, (255, 255, 255)); d = ImageDraw.Draw(cv)
        d.text((W / 2, 120), "Bookmarks ni Pancho", font=title(96), fill=INK, anchor="ma")
        d.text((W / 2, 240), "i-print sa makapal na papel, gupitin sa guhit", font=hand(44), fill=BROWN, anchor="ma")
        for k, mid in enumerate(ids[p:p + 4]):
            m = MOODS[mid]; x = x0 + k * (bw + gap); bg = hexc(THEME_BG.get(m["theme"], "#FBE9D3"))
            d.rounded_rectangle((x, y0, x + bw, y0 + bh), 30, fill=bg, outline=(200, 190, 175), width=2)
            d.ellipse((x + bw / 2 - 18, y0 + 40, x + bw / 2 + 18, y0 + 76), outline=(170, 150, 130), width=3)
            f, ls, sz = fit_text(d, m["text"].replace("\n", " "), hand, 62, bw - 60, 620, 1.2, 9, 36)
            block(d, ls, f, sz, x + bw / 2, y0 + 140, INK, 1.2)
            arts = THEME_ART.get(m["theme"], ["smile"]); sc = arts[int(mid[3:]) % len(arts)]
            a = fit(rgba(S + f"scenes/{sc}.png"), bw - 40, bw - 40); paste(cv, a, x + (bw - a.width) / 2, y0 + bh - a.height - 150)
            lg = logo(130); paste(cv, lg, x + (bw - lg.width) / 2, y0 + bh - lg.height - 70)
            d.text((x + bw / 2, y0 + bh - 40), "fb.com/PanchoPandesalPH", font=sans(20, "SemiBold"), fill=BROWN, anchor="ma")
        foot(cv, d, W, H); pages.append(cv)
    return pages
def sticker_pages():
    W, H = A4; items = C["stickers"]; pages = []; cols, rows, cell = 3, 4, 470
    gx = (W - cols * cell) // 2; gy = 300
    for p in range(0, len(items), cols * rows):
        cv = Image.new("RGB", A4, (255, 255, 255)); d = ImageDraw.Draw(cv)
        d.text((W / 2, 110), "Stickers ni Pancho", font=title(96), fill=INK, anchor="ma")
        d.text((W / 2, 220), "i-print sa sticker paper o bond paper, gupitin sa guhit", font=hand(44), fill=BROWN, anchor="ma")
        for k, (label, art) in enumerate(items[p:p + cols * rows]):
            cx, cy = gx + (k % cols) * cell + cell / 2, gy + (k // cols) * cell + cell / 2
            r = cell / 2 - 18
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=hexc(["#F9E3B8", "#F6D7D2", "#D9EBD9", "#DCE4F5", "#E6DBF5", "#FBE9D3"][k % 6]), outline=(190, 180, 165), width=3)
            src = S + f"scenes/{art}.png" if os.path.exists(S + f"scenes/{art}.png") else S + f"faces/{art}.png"
            a = fit(rgba(src), int(r * 1.0), int(r * 1.0)); paste(cv, a, cx - a.width / 2, cy + r * .38 - a.height)
            f = hand(48)
            while d.textlength(label, font=f) > r * 1.7: f = hand(f.size - 2)
            d.rounded_rectangle((cx - r * .9, cy + r * .42, cx + r * .9, cy + r * .78), 30, fill=(255, 255, 255))
            d.text((cx, cy + r * .6), label, font=f, fill=INK, anchor="mm")
        foot(cv, d, W, H); pages.append(cv)
    return pages
def thumb(page, p, w=480):
    im = page.convert("RGB"); im.thumbnail((w, w * 2)); return save_jpg(im, p, 88)
def do_printables():
    pages = [wall_cover()] + [wall_month(i, n, t) for i, (n, t, _) in enumerate(C["calendar"])]
    pdf(pages, B + "printables/pancho-2027-wall-calendar.pdf"); thumb(pages[1], B + "printables/thumbs/calendar.jpg")
    b = budget(); pdf([b], B + "printables/pancho-budget-planner.pdf"); thumb(b, B + "printables/thumbs/budget.jpg")
    u = ulam(); pdf([u], B + "printables/pancho-ulam-planner.pdf"); thumb(u, B + "printables/thumbs/ulam.jpg", 679)
    bp = bookmark_pages(); pdf(bp, B + "printables/pancho-bookmarks.pdf"); thumb(bp[0], B + "printables/thumbs/bookmarks.jpg")
    sp = sticker_pages(); pdf(sp, B + "printables/pancho-stickers.pdf"); thumb(sp[0], B + "printables/thumbs/stickers.jpg")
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
def do_scenes():
    for f in sorted(os.listdir(S + "wallpapers")):
        im = Image.open(S + "wallpapers/" + f).convert("RGB")
        im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
        save_jpg(im, B + "wallpapers/pancho-wallpaper-" + f, 92)
    print("wallpaper scenes done")
def do_covers():
    for i, (t, sc, bg) in enumerate(C["covers"], 1):
        save_png(cover(i, t, sc, bg), B + f"covers/pancho-fb-cover-{i:02d}.png")
    print("covers done")

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for k, fn in [("cards", do_cards), ("phone", do_phone), ("scenes", do_scenes), ("wallart", do_wallart), ("printables", do_printables), ("covers", do_covers)]:  # ipon, pagbati, stickers, cast: see render_extra.py
        if what in (k, "all"): fn()

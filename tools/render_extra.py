"""Ipon Challenge, good morning / good night images, chat stickers and Buhay Pancho cast downloads.
Usage: python3 tools/render_extra.py [ipon|pagbati|stickers|cast|all]. Cast cut-outs in src/cast/ come from the 3D reel models."""
import sys
from PIL import Image, ImageDraw, ImageFilter
from render import *

def foot_url(d, x, y, s=28): d.text((x, y), URL, font=sans(s, "SemiBold"), fill=BROWN, anchor="ma")

# ---------------- Ipon Challenge 2027 (A4 PDF + lock screen)
MONTHS = ["Ene", "Peb", "Mar", "Abr", "May", "Hun", "Hul", "Ago", "Set", "Okt", "Nob", "Dis"]
def boxes(d, items, x0, y0, w, cols, rowh, fs):
    cw = w / cols
    for i, (a, b) in enumerate(items):
        x, y = x0 + (i % cols) * cw, y0 + (i // cols) * rowh
        d.rounded_rectangle((x + 6, y + 6, x + cw - 6, y + rowh - 6), 16, fill=(255, 253, 248), outline=LINE, width=3)
        d.text((x + 18, y + 14), a, font=sans(int(fs * .72), "SemiBold"), fill=BROWN)
        d.text((x + cw / 2, y + rowh - 18), b, font=sans(fs, "ExtraBold"), fill=INK, anchor="ms")
IPON = [
  ("52-linggo", "52-Week Ipon Challenge", "linggo 1 ₱10, linggo 2 ₱20, pataas nang ₱10. Sa dulo: ₱13,780.", "money_happy",
   [(f"Linggo {n}", f"₱{n * 10}") for n in range(1, 53)], 4, 13),
  ("20-araw-araw", "₱20 a Day Challenge", "beinte lang araw-araw. kulayan ang buwan kapag kumpleto. Sa dulo: ₱7,300.", "celebrate",
   [(m, f"₱{d * 20}") for m, d in zip(MONTHS, [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])], 3, 4),
  ("pang-sweldo", "Ipon Pang-Sweldo", "₱500 kada kinsenas at katapusan. unahin bago gumastos. Sa dulo: ₱12,000.", "receipt_shock",
   [(f"{m} {k}", "₱500") for m in MONTHS for k in ("15", "30")], 4, 6)]
def do_ipon():
    for key, name, sub, sc, items, cols, rows in IPON:
        W, H = A4; cv = Image.new("RGB", A4, CREAM); d = ImageDraw.Draw(cv)
        d.text((100, 100), name, font=title(104), fill=INK)
        d.text((104, 240), "2027 · " + ("Pangalan: ______________   Para saan: ______________"), font=sans(30, "SemiBold"), fill=BROWN)
        f, ls, sz = fit_text(d, sub, hand, 52, 1000, 140, 1.2, 2, 34)
        for i, l in enumerate(ls): d.text((104, 305 + i * int(sz * 1.2)), l, font=f, fill=BROWN)
        a = fit(rgba(S + f"scenes/{sc}.png"), 330, 330); paste(cv, a, W - a.width - 60, 130)
        rh = min(1500 // rows, 340); boxes(d, items, 90, 480, W - 180, cols, rh, 40 if rows > 8 else 58)
        d.text((100, H - 200), "Kulayan ang kahon kapag naitabi mo na. Kaya natin 'to.", font=hand(50), fill=ORANGE)
        foot(cv, d, W, H); pdf([cv], B + f"ipon/pancho-ipon-2027-{key}.pdf"); thumb(cv, B + f"ipon/thumbs/{key}.jpg", 679)
        W, H = 1080, 2400; cv = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(cv)
        d.text((W / 2, 560), name, font=title(80), fill=INK, anchor="ma")
        d.text((W / 2, 668), "2027 · i-screenshot at markahan kapag tapos na", font=sans(28, "SemiBold"), fill=BROWN, anchor="ma")
        rh = min(1300 // rows, 250); boxes(d, items, 80, 740, W - 160, cols, rh, 30 if rows > 8 else 48)
        foot_url(d, W / 2, 2200); stamp(cv, W / 2, 2185, 170)
        a = fit(rgba(S + f"scenes/{sc}.png"), 140, 140); paste(cv, a, W - a.width - 40, 2230)
        save_png(cv, B + f"ipon/pancho-ipon-2027-{key}-lockscreen.png")
    print("ipon done")

# ---------------- good morning / good night (one per day, on ChatGPT art with an empty middle band)
DAYS = ["lunes", "martes", "miyerkules", "huwebes", "biyernes", "sabado", "linggo"]
BANDS = {m["art"]: m.get("band") for m in POSTED["moods"] if m.get("art")}
ART = {m["id"]: m["art"] for m in POSTED["moods"] if m.get("art")}
PAGBATI = {"morning": ("Good morning!", [
    ("PM-0171", "Lunes na naman. Pero gising tayo, at panalo na 'yun."),
    ("PM-0177", "Happy Tuesday. Magkape ka muna bago sumagot kahit kanino."),
    ("PM-0179", "Miyerkules na. Dahan-dahan lang, nasa gitna ka na."),
    ("PM-0153", "Huwebes na. Konting tiis na lang, kain ka muna."),
    ("PM-0189", "Biyernes na! Ngumiti ka, kahit wala pang sweldo."),
    ("PM-0154", "Sabado na. Puwedeng bumangon kapag gusto mo na."),
    ("PM-0159", "Happy Sunday. Sana magaan ang araw mo at ng pamilya.")]),
  "night": ("Good night!", [
    ("PM-0152", "Tapos na ang Lunes. Ang galing mo, tulog na."),
    ("PM-0164", "Bukas mo na isipin 'yan. Pahinga ka muna."),
    ("PM-0188", "Ibaba mo na ang cellphone. Pagkatapos nito, ha."),
    ("PM-0170", "Patayin na ang ilaw. Pati ang overthinking."),
    ("PM-0194", "Walang alarm bukas. Matulog ka nang may ngiti."),
    ("PM-0176", "Sabado ng gabi. Isang video na lang daw. Sige."),
    ("PM-0158", "Salamat sa linggong ito. Matulog nang mahimbing.")])}
def do_pagbati():
    W, H = 1080, 1350
    for k, (head, rows) in PAGBATI.items():
        for i, (mid, line) in enumerate(rows):
            art = Image.open(S + "art/" + ART[mid]).convert("RGB").resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(art)
            b0, b1 = BANDS[ART[mid]] or [425, 835]; top, bot = b0 + 8, b1 - 8
            hs = 100; f, ls, sz = fit_text(d, line, hand, 66, W - 160, bot - top - 130, 1.2, 3, 40)
            h = 125 + len(ls) * int(sz * 1.2); y = top + max(0, (bot - top - h) / 2)
            d.text((W / 2, y), head, font=title(hs), fill=INK, anchor="ma"); block(d, ls, f, sz, W / 2, y + 125, INK, 1.2)
            lg = logo(140); paste(art, lg, W - lg.width - 32, H - lg.height - 28)
            d.text((32, H - 30), URL, font=sans(22, "SemiBold"), fill=INK, anchor="ls")
            save_jpg(art, B + f"pagbati/pancho-good-{k}-{i + 1}-{DAYS[i]}.jpg", 92)
    print("pagbati done")

# ---------------- chat stickers (transparent PNG, white die-cut edge)
def die(art, label, W=800):
    cv = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    a = fit(art, W - 150, W - 260)
    if a.height < W - 260 and a.width < W - 150:
        k = min((W - 150) / a.width, (W - 260) / a.height); a = art.resize((int(art.width * k), int(art.height * k)), Image.LANCZOS)
    cv.alpha_composite(a, ((W - a.width) // 2, 40 + (W - 260 - a.height) // 2))
    d = ImageDraw.Draw(cv); f = hand(76)
    while d.textlength(label, font=f) > W - 130: f = hand(f.size - 2)
    tw = d.textlength(label, font=f) / 2 + 44
    d.rounded_rectangle((W / 2 - tw, W - 190, W / 2 + tw, W - 74), 58, fill=(255, 255, 255, 255), outline=ORANGE + (255,), width=5)
    d.text((W / 2, W - 134), label, font=f, fill=INK, anchor="mm")
    d.text((W / 2, W - 46), "fb.com/PanchoPandesalPH", font=sans(22, "ExtraBold"), fill=BROWN, anchor="mm")
    edge = cv.getchannel("A").point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new("RGBA", (W, W), (255, 255, 255, 0)); out.paste((255, 255, 255, 255), (0, 0), edge); out.alpha_composite(cv)
    return out
def png_a(im, p): ensure(p); im.save(p, optimize=True); return p
def slugl(s): return "-".join("".join(c for c in s.lower() if c.isalnum() or c == " ").split())
def do_stickers():
    from render import circle, TITLES
    for i, (key, label) in enumerate(TITLES.items(), 1):
        W = 800; out = Image.new("RGBA", (W, W), (255, 255, 255, 0))
        m = Image.new("L", (W * 4, W * 4), 0); ImageDraw.Draw(m).ellipse((40, 40, W * 4 - 41, W * 4 - 41), fill=255)
        out.paste((255, 255, 255, 255), (0, 0), m.resize((W, W), Image.LANCZOS))
        out.alpha_composite(circle(key, W - 80), (40, 40))
        png_a(out, B + f"stickers/pancho-sticker-{i:02d}-{key}.png")
    print("stickers done")

# ---------------- Buhay Pancho cast (3D cut-outs): stickers, phone wallpapers, FB cover
CAST = [
 ("pancho", "Pancho", "Tamad minsan, kapos bago sweldo, overthinker, pero mabait.", "#F9E3B8",
  ["hi po!", "kilig ako", "ha?!", "pagod na ako"], ["kaya pa naman. konti na lang.", "sweldo, bilisan mo naman."]),
 ("monay", "Mama Monay", "Si Nanay: buong pangalan kung tumawag. Kumain ka na ba?", "#F6D7D2",
  ["kumain ka na?", "uwi na!", "nasaan ka na?", "ingat ha"], ["kumain ka muna bago ang lahat.", "anak, hindi hotel ang bahay."]),
 ("kape", "Kape", "Best friend na tasa. Laging nagbibirong isasawsaw si Pancho.", "#DCE4F5",
  ["kape muna", "HAHAHA", "sure ka?", "ano raw?!"], ["kape muna bago problema.", "nakikinig ako. medyo."]),
 ("ensay", "Ensay", "Ang pustura ng barkada. Laging may plano.", "#E6DBF5",
  ["tara, g?", "ayiee", "may chika ako", "awkward..."], ["may plano ako. sasama ka.", "maganda ang araw ko. ikaw?"]),
 ("hopia", "Sir Hopia", "Si boss. Ang reply niya: k.", "#D9EBD9",
  ["k", "noted", "ASAP?!", "see me"], ["k.", "quick meeting lang. isang oras."])]
def cut(k, n): return rgba(S + f"cast/{k}-{n}.png")
def do_cast():
    for k, name, bio, bg, labels, lines in CAST:
        for n, label in enumerate(labels, 1):
            png_a(die(cut(k, n), label), B + f"cast/stickers/pancho-{k}-sticker-{n}.png")
        for n, line in enumerate(lines, 1):
            W, H = 1080, 2400; cv = Image.new("RGB", (W, H), hexc(bg)); d = ImageDraw.Draw(cv)
            confetti(d, (60, 700, W - 60, 1100), len(name) * n, [(255, 255, 255)], 14, (4, 8))
            f, ls, sz = fit_text(d, line, hand, 110, W - 180, 420, 1.2, 3, 56)
            y = block(d, ls, f, sz, W / 2, 820, INK, 1.2)
            a = cut(k, n if n == 1 else 3); r = min(780 / a.width, 700 / a.height); a = a.resize((int(a.width * r), int(a.height * r)), Image.LANCZOS)
            paste(cv, a, (W - a.width) / 2, 2030 - a.height)
            d.text((W / 2, 2070), name, font=title(64), fill=INK, anchor="ma"); foot_url(d, W / 2, 2200)
            save_jpg(cv, B + f"cast/wallpapers/pancho-buhay-{k}-{n}.jpg", 90)
        a = cut(k, 1); tile = Image.new("RGB", (800, 800), hexc(bg)); r = min(660 / a.width, 660 / a.height)
        a = a.resize((int(a.width * r), int(a.height * r)), Image.LANCZOS); paste(tile, a, (800 - a.width) / 2, 740 - a.height)
        save_jpg(tile, B + f"cast/tiles/{k}.jpg", 90)
    def group(W, H, hmax, base):
        cv = Image.new("RGB", (W, H), hexc("#F9E3B8")); d = ImageDraw.Draw(cv)
        order = [("kape", 1.85), ("monay", 2.85), ("pancho", 2.3), ("ensay", 1.9), ("hopia", 2.3)]
        ims = []
        for k, hu in order:
            a = cut(k, 1); h = int(hmax * hu / 2.85); ims.append(a.resize((int(a.width * h / a.height), h), Image.LANCZOS))
        total = sum(i.width for i in ims); s = min(1, (W - 60) / total)
        ims = [i.resize((int(i.width * s), int(i.height * s)), Image.LANCZOS) for i in ims]
        x = (W - sum(i.width for i in ims)) // 2
        for i in ims: paste(cv, i, x, base - i.height); x += i.width
        return cv, d
    cv, d = group(1640, 624, 340, 530)
    d.text((820, 50), "Buhay Pancho", font=title(110), fill=INK, anchor="ma"); foot_url(d, 820, 560, 24)
    save_png(cv, B + "cast/pancho-buhay-fb-cover.png")
    cv, d = group(1080, 2400, 420, 1900)
    d.text((540, 900), "Buhay Pancho", font=title(150), fill=INK, anchor="ma")
    d.text((540, 1110), "ang barkada, kumpleto.", font=hand(70), fill=ORANGE, anchor="ma"); foot_url(d, 540, 2200)
    save_jpg(cv, B + "cast/wallpapers/pancho-buhay-barkada.jpg", 90)
    print("cast done")

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for k, fn in [("ipon", do_ipon), ("pagbati", do_pagbati), ("stickers", do_stickers), ("cast", do_cast)]:
        if what in (k, "all"): fn()

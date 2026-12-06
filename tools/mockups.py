"""Simple drawn mockups (4:5, 1000x1250) for the home tiles and category heroes, made from the real downloads.
Writes _build/mockups/<key>.jpg. If _build/mockups/photo/<key>.jpg exists (photoreal ChatGPT composite), build_site uses that instead.
"""
import glob, os
from PIL import Image, ImageDraw, ImageFilter, ImageOps

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = R + "/_build/"
W, H = 1000, 1250
def scene(wall=(246, 236, 220), table=(196, 150, 104), split=0.62):
    im = Image.new("RGB", (W, H), wall); d = ImageDraw.Draw(im)
    ty = int(H * split)
    for y in range(ty, H):  # table with a soft gradient
        t = (y - ty) / (H - ty); d.line((0, y, W, y), fill=tuple(int(c * (1 - .18 * t)) for c in table))
    for x in range(-200, W, 140): d.line((x, ty, x + 260, H), fill=tuple(int(c * .93) for c in table), width=2)
    for y in range(0, ty):  # light falloff on wall
        t = y / ty; d.line((0, y, W, y), fill=tuple(int(c * (1 - .06 * t)) for c in wall))
    return im
def shadow(im, obj, x, y, blur=22, off=(14, 22), alpha=110):
    m = obj.split()[-1] if obj.mode == "RGBA" else Image.new("L", obj.size, 255)
    sh = Image.new("RGBA", (obj.width + 120, obj.height + 120), (0, 0, 0, 0))
    sh.paste((40, 25, 10, alpha), (60, 60), m); sh = sh.filter(ImageFilter.GaussianBlur(blur))
    im.paste(sh, (int(x - 60 + off[0]), int(y - 60 + off[1])), sh)
    im.paste(obj, (int(x), int(y)), obj if obj.mode == "RGBA" else None)
def rot(img, deg): return img.convert("RGBA").rotate(deg, expand=True, resample=Image.BICUBIC)
def sized(p, w): im = Image.open(p).convert("RGB"); return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
def save(im, k): os.makedirs(B + "mockups", exist_ok=True); im.save(B + f"mockups/{k}.jpg", quality=88, optimize=True)

def cards():
    im = scene(split=.48)
    fs = sorted(glob.glob(B + "cards/pasko/*.png"))
    a, b = rot(sized(fs[0], 500), 6), rot(sized(fs[3], 500), -5)
    shadow(im, a, 40, 420); shadow(im, b, 430, 470)
    save(im, "cards")
def wallpapers():
    im = scene(wall=(236, 226, 244), split=.7)
    for i, (f, x, y, deg) in enumerate([(sorted(glob.glob(B + "wallpapers/*.jpg"))[4], 90, 170, 4), (sorted(glob.glob(B + "calendar/*.png"))[0], 520, 230, -4)]):
        scr = sized(f, 360); ph = Image.new("RGBA", (scr.width + 36, scr.height + 36), (0, 0, 0, 0))
        dd = ImageDraw.Draw(ph); dd.rounded_rectangle((0, 0, ph.width - 1, ph.height - 1), 54, fill=(28, 26, 30, 255))
        mk = Image.new("L", scr.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, scr.width - 1, scr.height - 1), 40, fill=255)
        ph.paste(scr, (18, 18), mk); dd.rounded_rectangle((ph.width // 2 - 50, 32, ph.width // 2 + 50, 56), 12, fill=(28, 26, 30, 255))
        shadow(im, rot(ph, deg), x, y)
    save(im, "wallpapers")
def frame(p, w, mat=40, border=26, col=(120, 82, 50)):
    art = sized(p, w); fw, fh = art.width + 2 * (mat + border), art.height + 2 * (mat + border)
    fr = Image.new("RGBA", (fw, fh), col + (255,)); d = ImageDraw.Draw(fr)
    d.rectangle((border, border, fw - border - 1, fh - border - 1), fill=(250, 248, 244, 255))
    fr.paste(art, (border + mat, border + mat)); d.rectangle((0, 0, fw - 1, fh - 1), outline=tuple(int(c * .7) for c in col), width=4)
    return fr
def wallart():
    im = scene(wall=(238, 232, 222), table=(170, 128, 90), split=.86)
    fs = sorted(glob.glob(B + "wallart/*8x10.jpg"))
    shadow(im, frame(fs[1], 330), 90, 210, off=(10, 18)); shadow(im, frame(fs[4], 330), 540, 160, off=(10, 18))
    shadow(im, frame(fs[7], 240, 30, 20), 360, 720, off=(8, 14))
    save(im, "wall-art")
def printables():
    im = scene(wall=(242, 234, 220), split=.58)
    cal = sized(B + "printables/thumbs/calendar.jpg", 420).convert("RGBA")
    d = ImageDraw.Draw(cal); d.rectangle((0, 0, cal.width - 1, cal.height - 1), outline=(220, 210, 196, 255), width=2)
    shadow(im, cal, 290, 60, off=(8, 12)); ImageDraw.Draw(im).rounded_rectangle((470, 40, 530, 90), 10, fill=(60, 60, 66))
    bud = rot(sized(B + "printables/thumbs/budget.jpg", 380), -8); shadow(im, bud, 70, 640)
    pen = Image.new("RGBA", (360, 22), (0, 0, 0, 0)); ImageDraw.Draw(pen).rounded_rectangle((0, 0, 359, 21), 10, fill=(214, 122, 40, 255))
    shadow(im, rot(pen, 30), 560, 880, blur=6, off=(4, 6))
    save(im, "printables")
def covers():
    im = scene(wall=(232, 238, 246), table=(186, 142, 100), split=.66)
    scr = sized(sorted(glob.glob(B + "covers/*.png"))[0], 760)
    lw, lh = scr.width + 40, scr.height + 160
    lap = Image.new("RGBA", (lw + 120, lh + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(lap)
    d.rounded_rectangle((60, 0, 60 + lw, lh), 24, fill=(36, 36, 40, 255))
    lap.paste(scr, (80, 20)); d.rectangle((80, 20 + scr.height, 80 + scr.width, lh - 20), fill=(245, 246, 248, 255))
    d.polygon([(0, lh + 8), (lw + 120, lh + 8), (lw + 80, lh + 56), (40, lh + 56)], fill=(190, 192, 198, 255))
    shadow(im, lap, 40, 520)
    save(im, "facebook-covers")
if __name__ == "__main__":
    cards(); wallpapers(); wallart(); printables(); covers(); print("mockups done")

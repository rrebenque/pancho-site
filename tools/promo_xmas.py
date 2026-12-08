"""Christmas announcement post image (1080x1350). Output: _build/promo/pancho-site-xmas.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *
RED, GREEN = (196, 52, 52), (46, 120, 74)
W, H = 1080, 1350
cv = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(cv)
rnd = random.Random(12)
for _ in range(90):  # soft snow
    x, y, r = rnd.randint(0, W), rnd.randint(0, 640), rnd.randint(3, 8)
    if 140 < x < 940 and 150 < y < 560: continue
    d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 222, 205))
for k in range(0, W, 54):  # string of lights
    y = 22 + int(10 * ((k // 54) % 2))
    d.ellipse((k + 18, y, k + 36, y + 26), fill=[RED, GREEN, (240, 190, 90), (90, 140, 210)][(k // 54) % 4])
d.line((0, 26, W, 26), fill=(120, 90, 60), width=3)
d.rounded_rectangle((70, 80, 420, 155), 38, fill=RED)
d.text((245, 117), "100% LIBRE", font=sans(40, "Black"), fill=(255, 255, 255), anchor="mm")
d.rounded_rectangle((660, 80, 1010, 155), 38, fill=GREEN)
d.text((835, 117), "PASKO EDITION", font=sans(34, "Black"), fill=(255, 255, 255), anchor="mm")
d.text((W / 2, 170), "FREE!", font=title(220), fill=INK, anchor="ma")
d.text((W / 2, 400), "UNLI-DOWNLOAD", font=sans(76, "Black"), fill=RED, anchor="ma")
d.text((W / 2, 495), "pamasko ni Pancho: walang bayad, walang sign-up", font=hand(46), fill=BROWN, anchor="ma")
pan = fit(rgba(S + "scenes/xmas_gift.png"), 380, 380); paste(cv, pan, 670, 600)
items = [("Pasko at Bagong Taon cards", "(may pangalan pa!)"), ("Christmas wallpapers", None), ("2027 calendar (may holidays)", None), ("Stickers at FB covers", None)]
y = 600
for t, sub in items:
    d.ellipse((92, y + 20, 116, y + 44), fill=[RED, GREEN][len(t) % 2])
    d.text((136, y), t, font=hand(48), fill=INK); y += 64
    if sub: d.text((140, y - 6), sub, font=hand(38), fill=BROWN); y += 54
d.rounded_rectangle((70, 1060, W - 70, 1180), 60, fill=INK)
d.text((W / 2, 1120), "pancho-pandesal.pages.dev", font=sans(54, "ExtraBold"), fill=(255, 255, 255), anchor="mm")
d.text((70, 1236), "link sa comments", font=hand(42), fill=RED)
lg = logo(170); paste(cv, lg, W - lg.width - 60, H - lg.height - 40)
d.text((70, 1300), URL, font=sans(24, "SemiBold"), fill=BROWN)
os.makedirs(B + "promo", exist_ok=True); cv.save(B + "promo/pancho-site-xmas.png", optimize=True)
print("ok")

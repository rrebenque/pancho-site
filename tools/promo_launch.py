"""Launch post image for the Pancho downloads site (1080x1350). Output: _build/promo/pancho-site-launch.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *

W, H = 1080, 1350
cv = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(cv)
COLS = [(240, 190, 90), (225, 120, 100), (150, 190, 230), (150, 200, 150)]
confetti(d, (470, 40, W - 40, 160), 1, COLS, 22, (5, 10))
confetti(d, (30, 200, 150, 400), 2, COLS, 8, (5, 10)); confetti(d, (930, 200, W - 30, 400), 3, COLS, 8, (5, 10))
confetti(d, (640, 575, W - 40, 640), 4, COLS, 10, (4, 8))
# sticker badge
d.rounded_rectangle((70, 70, 420, 150), 40, fill=ORANGE)
d.text((245, 110), "100% LIBRE", font=sans(40, "Black"), fill=(255, 255, 255), anchor="mm")
d.text((W / 2, 175), "FREE!", font=title(230), fill=INK, anchor="ma")
d.text((W / 2, 418), "UNLI-DOWNLOAD", font=sans(74, "Black"), fill=ORANGE, anchor="ma")
d.text((W / 2, 512), "walang bayad. walang sign-up. walang limit.", font=hand(50), fill=BROWN, anchor="ma")
pan = fit(rgba(S + "scenes/celebrate.png"), 430, 430); paste(cv, pan, 600, 560)
items = ["Pasko at birthday cards", "(may pangalan pa!)", "Phone wallpapers", "2027 calendar", "Wall art at planners", "FB cover photos"]
y = 610
for i, t in enumerate(items):
    sub = t.startswith("(")
    if not sub:
        d.ellipse((92, y + 20, 116, y + 44), fill=ORANGE)
    d.text((136 if not sub else 140, y), t, font=hand(48 if not sub else 38), fill=INK if not sub else BROWN)
    y += 66 if not sub else 58
d.rounded_rectangle((70, 1060, W - 70, 1180), 60, fill=INK)
d.text((W / 2, 1120), "pancho-pandesal.pages.dev", font=sans(54, "ExtraBold"), fill=(255, 255, 255), anchor="mm")
d.text((70, 1240), "link sa caption", font=hand(40), fill=BROWN)
lg = logo(170); paste(cv, lg, W - lg.width - 60, H - lg.height - 40)
d.text((70, 1300), URL, font=sans(24, "SemiBold"), fill=BROWN)
os.makedirs(B + "promo", exist_ok=True); cv.save(B + "promo/pancho-site-launch.png", optimize=True)
print("ok")

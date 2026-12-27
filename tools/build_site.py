"""Builds the whole Pancho Pandesal downloads site into the repo (pages, previews, downloads, zips, sitemap).
Adapted from the Hangad site's build_site.py. Inputs: tools/content.json, tools/posted.json, _build/ (from render.py + mockups.py).
Usage: python3 tools/render.py all && python3 tools/render_extra.py all && python3 tools/mockups.py && python3 tools/build_site.py && python3 tools/prune.py
"""
import glob, html, json, os, random, re, shutil, sys, zipfile
from datetime import date
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = R + "/_build/"
SITE = "https://pancho-pandesal.pages.dev"
FB = "https://www.facebook.com/PanchoPandesalPH/"
TODAY = date.today().isoformat()
E = html.escape
C = json.load(open(R + "/tools/content.json"))
POSTED = json.load(open(R + "/tools/posted.json"))
sets = C["sets"]
PAGES = []

def slug(s):
    s = s.lower().replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")
def ensure(p): os.makedirs(os.path.dirname(p), exist_ok=True)
def write(path, text):
    p = os.path.join(R, path.lstrip("/"))
    if p.endswith("/"): p += "index.html"
    ensure(p); open(p, "w").write(text)
def preview(src, rel, size):
    """jpg + webp preview; returns rel path without extension."""
    base = os.path.join(R, rel); ensure(base)
    jpg, webp = base + ".jpg", base + ".webp"
    if not (os.path.exists(jpg) and os.path.exists(webp) and os.path.getmtime(jpg) >= os.path.getmtime(src)):
        im = Image.open(src).convert("RGB"); im.thumbnail(size, Image.LANCZOS)
        im.save(jpg, quality=82, optimize=True); im.save(webp, quality=78, method=5)
    return "/" + rel
def dims(rel):
    return Image.open(R + rel + ".jpg").size
def pic(rel, alt, w=None, h=None, cls="", lazy=True):
    if w is None: w, h = dims(rel)
    l = ' loading="lazy"' if lazy else ""
    c = f' class="{cls}"' if cls else ""
    return f'<picture><source srcset="{rel}.webp" type="image/webp"><img src="{rel}.jpg" alt="{E(alt)}" width="{w}" height="{h}"{l}{c}></picture>'
def copy(src, rel):
    dst = os.path.join(R, rel.lstrip("/")); ensure(dst)
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src): shutil.copy2(src, dst)
    return "/" + rel.lstrip("/")
def make_zip(files, rel):
    dst = os.path.join(R, rel.lstrip("/")); ensure(dst)
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files: z.write(f, os.path.basename(f))
    return "/" + rel.lstrip("/")

DL = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>'
TOP_AD = f'<div class="ad-top">May bagong mood at joke si Pancho araw-araw. <a href="{FB}" rel="noopener">Bisitahin si Pancho sa Facebook</a></div>'
NAV = [("/", "Downloads"), ("/cards/", "Cards"), ("/wallpapers/", "Wallpapers"), ("/pagbati/", "Good Morning"), ("/ipon/", "Ipon"), ("/buhay-pancho/", "Buhay Pancho"), ("/para-kanino/", "Para kanino?")]

def page(path, title, desc, og, body, crumbs=True, jsonld=None, full_title=None, parent=None):
    PAGES.append(path)
    nav = "".join(f'<a href="{u}"{" aria-current=\"page\"" if u == path or (u != "/" and path.startswith(u)) else ""}>{t}</a>' for u, t in NAV)
    back = '' if path == "/" or not crumbs else '<p class="crumb"><a href="/">← Lahat ng libreng downloads</a></p>'
    if parent and crumbs:
        back = f'<p class="crumb"><a href="/">Downloads</a> / <a href="{parent[0]}">{E(parent[1])}</a></p>'
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    t = full_title or f"{title} | Pancho Pandesal"
    return f'''<!doctype html>
<html lang="tl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(t)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{SITE}{og}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:site_name" content="Pancho Pandesal">
<meta name="theme-color" content="#FBF3E6">
<link rel="icon" href="/assets/icon-192.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/icon-180.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="preload" href="/assets/fonts/patrick-hand.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css">
{ld}
</head>
<body>
{TOP_AD}
<header class="top">
<div class="wrap">
<a class="brand" href="/"><img src="/assets/logo.png" alt="Pancho Pandesal" width="176" height="96"></a>
<nav class="nav" aria-label="Pangunahing menu">{nav}</nav>
</div>
</header>
<main class="wrap">
{back}
{body}
<section class="sharebar" aria-label="Ibahagi ang page">
<p>Para sa taong kailangang matawa ngayon:</p>
<div class="row"><button class="btn ghost" type="button" data-pageshare>Share link</button><button class="btn ghost" type="button" data-copylink>Copy link</button></div>
</section>
{BANNER}
</main>
<footer class="foot">
<div class="wrap">
<p>Libre ang lahat ng nasa site na ito para sa personal na gamit at pagpapadala. Pakiusap, huwag ibenta. © 2026 Pancho Pandesal</p>
<nav class="footnav" aria-label="Iba pang page"><a href="/tungkol/">Tungkol kay Pancho</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="{FB}" rel="noopener">Pancho sa Facebook →</a></nav>
</div>
</footer>
<script src="/assets/site.js"></script>
</body>
</html>
'''

# ---------------- static brand assets (logo, icons, banner image)
from PIL import Image as _I
logo = _I.open(R + "/src/brand/logo.png"); logo.save(R + "/assets/logo.png", optimize=True)
prof = _I.open(R + "/src/brand/master-profile.jpg").convert("RGB")
for s in (180, 192, 512): prof.resize((s, s), _I.LANCZOS).save(R + f"/assets/icon-{s}.png", optimize=True)
preview(R + "/src/brand/master-profile.jpg", "img/banner-fb", (480, 480))
preview(R + "/src/brand/fb-cover.jpg", "img/og-cover", (1200, 630))
BANNER = f'''<a class="ad-banner" href="{FB}" rel="noopener">
{pic("/img/banner-fb", "Si Pancho Pandesal", 480, 480)}
<div class="in"><small>Pancho Pandesal sa Facebook</small><b>Tahimik na pandesal. Totoong saloobin.</b><span>Doon unang lumalabas ang bawat bagong mood, joke at libreng download.</span><span class="go">Bisitahin ang page</span></div>
</a>'''

ITEMS = []  # (key, url, img_rel, alt, title, desc, meta)
NEW = {"cards", "ipon", "pagbati", "stickers", "buhay-pancho"}

# ---------------- seasonal content moves to the front while in season and to the back afterwards (site.js repeats this by Manila date)
SEASON = {"pasko": "11-01:12-25", "bagong-taon": "11-15:01-05", "valentines": "01-20:02-14"}
def season_rank(r):
    if not r: return 0
    a, b = r.split(":"); md = TODAY[5:]
    return -1 if ((a <= md <= b) if a <= b else (md >= a or md <= b)) else 1
def by_season(seq, key): return sorted(seq, key=lambda x: season_rank(key(x)))
def season_attr(r): return f' data-season="{r}"' if r else ""
def set_chips(tail=""): return "".join(f'<a class="chip" href="/cards/{k}/"{season_attr(SEASON.get(k))}>{E(sets[k]["title"].replace(" Cards", "") if tail else sets[k]["title"])}</a>' for k in by_season(sets, SEASON.get))

# ---------------- mockups: photoreal composite if present (_build/mockups/photo/<k>.jpg), else the drawn one
def mock_src(k):
    p = B + f"mockups/photo/{k}.jpg"
    return p if os.path.exists(p) else B + f"mockups/{k}.jpg"
MOCKALT = {"cards": "Halimbawa: birthday cards ni Pancho Pandesal na naka-print, nakapatong sa mesa",
           "wallpapers": "Halimbawa: phone wallpaper at lock screen calendar ni Pancho sa phone",
           "wall-art": "Halimbawa: wall art ni Pancho na naka-frame sa pader",
           "printables": "Halimbawa: 2027 wall calendar at budget planner ni Pancho",
           "facebook-covers": "Halimbawa: Facebook cover ni Pancho sa laptop",
           "ipon": "Halimbawa: Ipon Challenge tracker ni Pancho na may mga barya",
           "pagbati": "Halimbawa: good morning at good night images ni Pancho",
           "stickers": "Halimbawa: mga sticker ni Pancho"}
MOCKHERO, MOCKTILE = {}, {}
for k in MOCKALT:
    src = mock_src(k)
    rel = preview(src, f"img/mockups/{k}", (1000, 1250))
    MOCKHERO[k] = f'<div class="mockrow n1"><figure class="mock">{pic(rel, MOCKALT[k])}</figure></div>'
    im = Image.open(src).convert("RGB"); w, h = im.size; tw = min(w, int(h * .8)); th = int(tw / .8)
    os.makedirs(B + "mockups/tiles", exist_ok=True); tp = B + f"mockups/tiles/{k}.jpg"
    im.crop(((w - tw) // 2, max(0, (h - th) // 2), (w - tw) // 2 + tw, max(0, (h - th) // 2) + th)).save(tp, quality=90)
    MOCKTILE[k] = preview(tp, f"img/mockups/tile-{k}", (720, 900))

# ---------------- card sets
CARD_SETS = []
for k, s in sets.items():
    d = s.get("dir", k); files, figs = [], []
    for c in s["cards"]:
        src = B + f"cards/{k}/pancho-{k}-{c['id']}.png"
        png = copy(src, f"downloads/{d}/pancho-{k}-{c['id']}.png"); files.append(src)
        prev = preview(src, f"img/{k}/{c['id']}", (720, 900))
        v = c["verse"].replace("\n", " ")
        figs.append(f'''<figure class="card" id="{k}-{c['id']}" data-png="{png}" data-file="pancho-{k}-{c['id']}">
<p class="label">{E(c['label'])}</p>
{pic(prev, f"{s['title']}, {c['label']}: {v}", 720, 900)}
<label class="pname"><span>Lagyan ng pangalan (optional)</span><input type="text" maxlength="28" placeholder="hal. Mama Lorna" autocomplete="off"></label>
<div class="row">
<a class="btn" href="{png}" download data-dl>I-download</a>
<button class="btn ghost" type="button" data-share="{png}">Share</button>
</div>
</figure>''')
    z = make_zip(files, f"downloads/{s['zip']}"); n = len(s["cards"])
    body = f'''<section class="section" style="padding-bottom:16px">
<h1>{E(s['title'])}</h1>
<p class="lead">{E(s['lead'])}</p>
<p class="note">Puwede mong ilagay ang pangalan ng padadalhan mo. Isulat ito sa ilalim ng card, tapos i-download o ipadala. Sa phone mo lang ito ginagawa; walang naise-save sa amin.</p>
<a class="btn" href="{z}" download style="align-self:flex-start">{DL}I-download lahat ({n} cards, ZIP)</a>
</section>
<section class="cards" aria-label="Mga card">
{chr(10).join(figs)}
</section>
<section class="how">
<h2>Paano ipadala sa Messenger?</h2>
<p>I-tap ang "Share" sa ilalim ng card, piliin ang Messenger, tapos ang taong gusto mong batiin. Kung walang lumabas, i-tap ang "I-download", tapos i-attach ang larawan mula sa Gallery o Photos.</p>
</section>'''
    write(f"/cards/{k}/", page(f"/cards/{k}/", s["title"], s["desc"], f"/img/{k}/{s['cards'][0]['id']}.jpg", body, parent=("/cards/", "Greeting Cards")))
    CARD_SETS.append((k, n))
    ITEMS.append((k, f"/cards/{k}/", f"/img/{k}/{s['cards'][0]['id']}", s["title"], s["title"], s["lead"].split(".")[0] + ".", f"{n} cards · lagyan ng pangalan"))

# ---------------- phone wallpapers: posted mood lines with their art, grouped by theme + 2027 lock-screen calendar
def phone_fig(label, alt, src, rel_dir, name):
    f = copy(src, f"downloads/{rel_dir}/{name}{os.path.splitext(src)[1]}")
    prev = preview(src, f"img/{rel_dir}/{name}", (432, 960))
    return f'''<figure class="phone">
{pic(prev, alt, 432, 960)}
<p class="label">{E(label)}</p>
<div class="row"><a class="btn" href="{f}" download>I-download</a><button class="btn ghost" type="button" data-share="{f}">Share</button></div>
</figure>'''
HOWTO = '''<section class="how">
<h2>Paano gawing wallpaper?</h2>
<p>I-download ang image. Sa Android: buksan sa Gallery, i-tap ang three dots, tapos "Set as wallpaper" at piliin ang Lock screen. Sa iPhone: buksan sa Photos, pindutin ang Share, tapos "Use as Wallpaper".</p>
</section>'''
cal_figs, cal_files = [], []
for i, (name, text, _) in enumerate(C["calendar"], 1):
    n = f"pancho-2027-{i:02d}-{name.lower()}"; src = B + f"calendar/{n}.png"
    cal_figs.append(phone_fig(name, f"{name} 2027 lock screen calendar ni Pancho: {text.replace('|', ' ')}", src, "kalendaryo-2027", n)); cal_files.append(src)
zc = make_zip(cal_files, "downloads/pancho-kalendaryo-2027.zip")
body = f'''<section class="section" style="padding-bottom:16px">
<h1>2027 Lock Screen Calendar</h1>
<p class="lead">Isang kalendaryo bawat buwan para sa lock screen mo, kasama si Pancho at ang hugot niya para sa buwang iyon.</p>
<p class="note">May bilog ang mga holiday at special non-working day ayon sa Proclamation No. 1427 (s. 2026). Hiwalay pang ipoproklama ang Eid'l Fitr at Eid'l Adha.</p>
<p class="note">Gusto mo ng naka-print? Nasa <a href="/printables/">Calendars at Planners</a> ang A4 wall calendar.</p>
<p class="dlall"><a class="btn" href="{zc}" download>{DL}I-download lahat (12 buwan, ZIP)</a></p>
</section>
<section class="phones">{"".join(cal_figs)}</section>
{HOWTO}'''
write("/wallpapers/kalendaryo-2027/", page("/wallpapers/kalendaryo-2027/", "2027 Lock Screen Calendar", "Libreng 2027 lock screen calendar ni Pancho Pandesal: 12 buwan, may nakakatawang linya bawat buwan.", "/img/kalendaryo-2027/pancho-2027-01-enero.jpg", body, parent=("/wallpapers/", "Phone Wallpapers")))

moods = POSTED["moods"]
hub, nw = [], 0
for g, lead, themes in C["wallpaper_groups"]:
    ms = [m for m in moods if m["theme"] in themes]
    if not ms: continue
    sg = slug(g); figs, files = [], []
    for m in ms:
        name = f"pancho-wallpaper-{m['id'].lower()}"; src = B + f"wallpapers/{name}.jpg"
        txt = m["text"].replace("\n", " ")
        figs.append(phone_fig(txt, "Phone wallpaper ni Pancho: " + txt, src, "wallpapers", name)); files.append(src)
    nw += len(ms)
    z = make_zip(files, f"downloads/pancho-wallpapers-{sg}.zip")
    others = "".join(f'<a class="chip" href="/wallpapers/{slug(o)}/">{E(o)}</a>' for o, *_ in C["wallpaper_groups"] if o != g)
    body = f'''<section class="section" style="padding-bottom:16px">
<h1>Wallpapers: {E(g)}</h1>
<p class="lead">{len(ms)} phone wallpapers mula sa mga mood post ni Pancho. {E(lead)}</p>
<p class="dlall"><a class="btn" href="{z}" download>{DL}I-download lahat ({len(ms)}, ZIP)</a></p>
</section>
<section class="phones">{"".join(figs)}</section>
<section class="section"><h2>Iba pang wallpapers</h2><div class="chips"><a class="chip" href="/wallpapers/kalendaryo-2027/">2027 Calendar</a>{others}</div></section>
{HOWTO}'''
    write(f"/wallpapers/{sg}/", page(f"/wallpapers/{sg}/", f"Wallpapers: {g}", f"{len(ms)} libreng phone wallpaper ni Pancho Pandesal: {g.lower()}. {lead}", f"/img/wallpapers/pancho-wallpaper-{ms[0]['id'].lower()}.jpg", body, parent=("/wallpapers/", "Phone Wallpapers")))
    sr = "11-01:12-31" if g == "Pasko at Disyembre" else ""
    hub.append((sr, f'''<section class="section wgroup"{season_attr(sr)}><div class="subhead"><h2><a href="/wallpapers/{sg}/">{E(g)}</a> <span class="sub-count">{len(ms)}</span></h2><a href="/wallpapers/{sg}/" class="more">See more →</a></div>
<p class="note" style="margin-top:0">{E(lead)}</p>
<section class="phones">{"".join(figs[:4])}</section></section>'''))
chips = "".join(f'<a class="chip" href="/wallpapers/{slug(g)}/"{season_attr("11-01:12-31" if g == "Pasko at Disyembre" else "")}>{E(g)}</a>' for g, *_ in by_season(C["wallpaper_groups"], lambda w: "11-01:12-31" if w[0] == "Pasko at Disyembre" else ""))
body = f'''<section class="section" style="padding-bottom:8px">
<h1>Phone Wallpapers</h1>
<p class="lead">{nw} wallpapers mula sa mga mood post ni Pancho, at 2027 lock screen calendar. Para sa mga araw na gusto mo lang ng kasamang pandesal.</p>
{MOCKHERO["wallpapers"]}
<div class="chips"><a class="chip" href="/wallpapers/kalendaryo-2027/">2027 Calendar</a>{chips}</div>
</section>
<section class="section wgroup"><div class="subhead"><h2><a href="/wallpapers/kalendaryo-2027/">2027 Lock Screen Calendar</a> <span class="sub-count">12</span></h2><a href="/wallpapers/kalendaryo-2027/" class="more">See more →</a></div>
<p class="note" style="margin-top:0">Isang kalendaryo bawat buwan, kasama si Pancho.</p>
<section class="phones">{"".join(cal_figs[:4])}</section></section>
<div>{"".join(h for _, h in by_season(hub, lambda h: h[0]))}</div>
{HOWTO}'''
write("/wallpapers/", page("/wallpapers/", "Phone Wallpapers", f"Libreng phone wallpapers ni Pancho Pandesal: {nw} mood wallpapers at 2027 lock screen calendar.", MOCKTILE["wallpapers"] + ".jpg", body))
ITEMS.append(("wallpapers", "/wallpapers/", "", "Phone Wallpapers ni Pancho", "Phone Wallpapers", "Mood ni Pancho sa lock screen mo, plus 2027 calendar.", f"{nw} wallpapers · 12-month calendar"))

# ---------------- wall art (posted jokes as posters)
JOKES = {j["id"]: j for j in POSTED["jokes"]}
WA_SZ = [("8x10", "8x10"), ("a4", "A4"), ("11x14", "11x14")]
figs, allf = [], []
for jid in C["wallart"]:
    j = JOKES[jid]; t = j["text"].replace("\n", " ")
    prev = preview(B + f"wallart/pancho-wallart-{jid.lower()}-8x10.jpg", f"img/wall-art/{jid.lower()}", (480, 600))
    links = "".join(f'<a class="btn{" ghost" if i else ""}" href="{copy(B + f"wallart/pancho-wallart-{jid.lower()}-{sz}.jpg", f"downloads/wall-art/pancho-wallart-{jid.lower()}-{sz}.jpg")}" download>{lab}</a>' for i, (sz, lab) in enumerate(WA_SZ))
    allf += [B + f"wallart/pancho-wallart-{jid.lower()}-{sz}.jpg" for sz, _ in WA_SZ]
    figs.append(f'<figure class="wart">{pic(prev, "Wall art ni Pancho: " + t, 480, 600)}<div class="wsz">{links}</div></figure>')
z8 = make_zip([f for f in allf if f.endswith("-8x10.jpg")], "downloads/wall-art/pancho-wall-art-8x10.zip")
za4 = make_zip([f for f in allf if f.endswith("-a4.jpg")], "downloads/wall-art/pancho-wall-art-a4.zip")
body = f'''<section class="section" style="padding-bottom:16px">
<h1>Wall Art</h1>
<p class="lead">{len(C["wallart"])} posters ng mga joke ni Pancho, para sa kwarto, opisina o kusina. May 8x10, A4 at 11x14, 300 dpi para malinaw kahit naka-print.</p>
{MOCKHERO["wall-art"]}
<div class="row" style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn" href="{z8}" download>{DL}Lahat, 8x10 (ZIP)</a><a class="btn ghost" href="{za4}" download>{DL}Lahat, A4 (ZIP)</a></div>
</section>
<section class="cards">{"".join(figs)}</section>
<section class="how"><h2>Paano i-print?</h2><p>Dalhin sa photo print shop o i-print sa bahay. Ang 8x10 ay bagay sa karaniwang frame, ang A4 sa bond o photo paper, at ang 11x14 sa mas malaking frame. Piliin ang "fit to page" kapag magpi-print.</p></section>'''
write("/wall-art/", page("/wall-art/", "Wall Art", f"{len(C['wallart'])} libreng wall art posters ng mga joke ni Pancho Pandesal. 8x10, A4 at 11x14, 300 dpi.", f"/img/wall-art/{C['wallart'][0].lower()}.jpg", body))
ITEMS.append(("wall-art", "/wall-art/", "", "Wall Art ni Pancho", "Wall Art", "Mga joke ni Pancho na puwedeng i-frame.", f"{len(C['wallart'])} posters · 8x10, A4, 11x14"))

# ---------------- calendars & planners
def cp_card(title, desc, thumb, btns):
    prev = preview(B + "printables/thumbs/" + thumb, "img/printables/" + thumb[:-4], (679, 679))
    links = "".join(f'<a class="btn{" ghost" if i else ""}" href="{copy(B + "printables/" + f, "downloads/printables/" + f)}" download>{lab}</a>' for i, (lab, f) in enumerate(btns))
    return f'<figure class="cp">{pic(prev, title)}<p class="label"><b>{E(title)}</b><br><span>{E(desc)}</span></p><div class="wsz">{links}</div></figure>'
pc = [cp_card("2027 Wall Calendar", "13 pages, A4. Isang buwan bawat pahina, kasama si Pancho at ang hugot niya.", "calendar.jpg", [("I-download (PDF)", "pancho-2027-wall-calendar.pdf")]),
      cp_card("Budget Planner", "Hati sa kinsenas at katapusan, may linya para sa ipon. Isang pahina, A4.", "budget.jpg", [("I-download (PDF)", "pancho-budget-planner.pdf")]),
      cp_card("Ulam Planner", "Almusal, tanghalian at hapunan sa buong linggo, may listahan para sa palengke. A4 landscape.", "ulam.jpg", [("I-download (PDF)", "pancho-ulam-planner.pdf")]),
      cp_card("Bookmarks", f"{len(C['bookmarks'])} bookmarks na may linya ni Pancho, 4 bawat pahina. I-print sa makapal na papel at gupitin.", "bookmarks.jpg", [("I-download (PDF)", "pancho-bookmarks.pdf")]),
      cp_card("Sticker Sheets", f"{len(C['stickers'])} stickers ni Pancho: lunes na naman, sweldo, kape muna, at iba pa. I-print sa sticker paper.", "stickers.jpg", [("I-download (PDF)", "pancho-stickers.pdf")])]
body = f'''<section class="section" style="padding-bottom:8px">
<h1>Calendars, Planners at Printables</h1>
<p class="lead">2027 wall calendar (may holidays na), budget planner, ulam planner, bookmarks at sticker sheets ni Pancho. Libre lahat, PDF na handang i-print.</p>
{MOCKHERO["printables"]}
</section>
<section class="cards">{"".join(pc)}</section>
<p class="note">Gusto mo ng calendar sa phone? Nasa <a href="/wallpapers/kalendaryo-2027/">Phone Wallpapers</a> ang 2027 lock screen calendar.</p>'''
write("/printables/", page("/printables/", "Calendars at Planners", "Libreng 2027 wall calendar na may PH holidays, budget planner (kinsenas at katapusan), ulam planner, bookmarks at sticker sheets mula kay Pancho Pandesal. PDF, A4.", "/img/printables/calendar.jpg", body))
ITEMS.append(("printables", "/printables/", "", "Calendars, planners at printables ni Pancho", "Calendars at Printables", "2027 calendar, planners, bookmarks at stickers.", f"{len(pc)} downloads · PDF"))

# ---------------- Facebook covers
covers = sorted(glob.glob(B + "covers/*.png")); cf = []
for i, p in enumerate(covers):
    nm = os.path.basename(p)[:-4]; png = copy(p, f"downloads/facebook-covers/{nm}.png")
    prev = preview(p, f"img/facebook-covers/{nm}", (820, 312))
    txt = C["covers"][i][0].replace("|", " ")
    sr = "11-01:12-25" if txt.startswith("Pasko") else "12-15:01-05" if txt.startswith("Bagong taon") else ""
    cf.append((sr, f'<figure class="cover"{season_attr(sr)}>{pic(prev, "Facebook cover ni Pancho: " + txt, 820, 312)}<div class="row"><a class="btn" href="{png}" download>I-download</a></div></figure>'))
zc = make_zip(covers, "downloads/pancho-facebook-covers.zip")
body = f'''<section class="section" style="padding-bottom:16px">
<h1>Facebook Cover Photos</h1>
<p class="lead">Si Pancho sa cover photo mo. Nasa gitna ang sulat para hindi maputol sa phone.</p>
{MOCKHERO["facebook-covers"]}
<a class="btn" href="{zc}" download style="align-self:flex-start">{DL}I-download lahat ({len(covers)}, ZIP)</a>
</section>
<section class="covers">{"".join(f for _, f in by_season(cf, lambda f: f[0]))}</section>
<section class="how"><h2>Paano gawing cover photo?</h2><p>I-download ang image. Sa Facebook, pumunta sa profile mo, i-tap ang camera icon sa cover photo, tapos "Upload photo" at piliin ang na-download mo.</p></section>'''
write("/facebook-covers/", page("/facebook-covers/", "Facebook Cover Photos", "Libreng Facebook cover photos ni Pancho Pandesal.", f"/img/facebook-covers/{os.path.basename(covers[0])[:-4]}.jpg", body))
ITEMS.append(("facebook-covers", "/facebook-covers/", "", "Facebook Cover Photos ni Pancho", "Facebook Covers", "Si Pancho sa cover photo mo.", f"{len(covers)} covers · PNG"))

# ---------------- Ipon Challenge
def dl(src, rel): return copy(src, "downloads/" + rel)
ic, ifiles = [], []
for key, name, desc in [("52-linggo", "52-Week Ipon Challenge", "Linggo 1 ₱10, pataas nang ₱10 kada linggo. ₱13,780 sa dulo ng taon."),
                        ("20-araw-araw", "₱20 a Day Challenge", "Beinte lang araw-araw, kulayan kada buwan. ₱7,300 sa dulo ng taon."),
                        ("pang-sweldo", "Ipon Pang-Sweldo", "₱500 kada kinsenas at katapusan. ₱12,000 sa dulo ng taon.")]:
    pf = dl(B + f"ipon/pancho-ipon-2027-{key}.pdf", f"ipon/pancho-ipon-2027-{key}.pdf")
    lk = dl(B + f"ipon/pancho-ipon-2027-{key}-lockscreen.png", f"ipon/pancho-ipon-2027-{key}-lockscreen.png")
    ifiles += [R + pf, R + lk]
    prev = preview(B + f"ipon/thumbs/{key}.jpg", f"img/ipon/{key}", (679, 960))
    ic.append(f'''<figure class="cp">{pic(prev, name + " ni Pancho")}<p class="label"><b>{E(name)}</b><br><span>{E(desc)}</span></p><div class="wsz"><a class="btn" href="{pf}" download>I-print (PDF)</a><a class="btn ghost" href="{lk}" download>Lock screen</a></div></figure>''')
zi = make_zip(ifiles, "downloads/ipon/pancho-ipon-challenge-2027.zip")
write("/ipon/", page("/ipon/", "2027 Ipon Challenge", "Libreng 2027 Ipon Challenge printables ni Pancho Pandesal: 52-week, ₱20 a day at pang-sweldo. PDF at lock screen.", "/img/ipon/52-linggo.jpg",
    f'''<section class="section" style="padding-bottom:8px"><h1>2027 Ipon Challenge</h1>
<p class="lead">Pumili ng isa na kaya mo. I-print at idikit sa ref, o gawing lock screen para lagi mong nakikita.</p>
{MOCKHERO["ipon"]}
<a class="btn" href="{zi}" download style="align-self:flex-start">{DL}I-download lahat (ZIP)</a></section>
<section class="cards">{"".join(ic)}</section>
<section class="how"><h2>Paano gamitin?</h2><p>Kada naitabi mo ang halaga sa kahon, kulayan o ekisan ito. Kung may nalaktawan, ituloy lang sa susunod. Puwede mong simulan kahit anong buwan.</p></section>'''))
ITEMS.append(("ipon", "/ipon/", "/img/ipon/52-linggo", "2027 Ipon Challenge ni Pancho", "2027 Ipon Challenge", "52-week, ₱20 a day at pang-sweldo.", "3 trackers · PDF at lock screen"))

# ---------------- good morning / good night
def tile_fig(src, rel_dir, alt, label, size=(720, 900), attr="", cls="card"):
    name = os.path.splitext(os.path.basename(src))[0]; ext = os.path.splitext(src)[1]
    f = dl(src, f"{rel_dir}/{name}{ext}"); prev = preview(src, f"img/{rel_dir}/{name}", size)
    lab = f'<p class="label">{E(label)}</p>' if label else ""
    return f'<figure class="{cls}"{attr}>{lab}{pic(prev, alt)}<div class="row"><a class="btn" href="{f}" download>I-download</a><button class="btn ghost" type="button" data-share="{f}">Share</button></div></figure>'
DAYN = ["Lunes", "Martes", "Miyerkules", "Huwebes", "Biyernes", "Sabado", "Linggo"]
secs = []
for key, head in [("morning", "Good morning"), ("night", "Good night")]:
    fs = sorted(glob.glob(B + f"pagbati/pancho-good-{key}-*.jpg"), key=lambda p: int(p.split(f"-{key}-")[1].split("-")[0]))
    figs = "".join(tile_fig(f, "pagbati", f"{head} mula kay Pancho, {DAYN[i]}", DAYN[i], attr=f' data-day="{(i + 1) % 7}"') for i, f in enumerate(fs))
    z = make_zip(fs, f"downloads/pagbati/pancho-good-{key}.zip")
    secs.append(f'<section class="section" id="{key}" style="padding-bottom:0"><h2>{head}</h2><a class="btn ghost" href="{z}" download style="align-self:flex-start">{DL}Buong linggo (ZIP)</a></section><section class="cards">{figs}</section>')
pb_og = "/img/pagbati/" + os.path.basename(sorted(glob.glob(B + "pagbati/*morning-5*"))[0])[:-4]
write("/pagbati/", page("/pagbati/", "Good Morning at Good Night", "Libreng good morning at good night images ni Pancho Pandesal, isa bawat araw. Ipadala sa family GC.", pb_og + ".jpg",
    f'<section class="section" style="padding-bottom:0"><h1>Good Morning at Good Night</h1><p class="lead">Isa bawat araw ng linggo, para sa family GC. May marka ang para sa araw na ito.</p>{MOCKHERO["pagbati"]}<div class="chips"><a class="chip" href="#morning">Good morning</a><a class="chip" href="#night">Good night</a></div></section>{"".join(secs)}'))
ITEMS.append(("pagbati", "/pagbati/", pb_og, "Good morning at good night ni Pancho", "Good Morning at Good Night", "Para sa family GC, isa bawat araw.", "14 images"))

# ---------------- chat stickers
def stick(src, rel_dir, alt):
    name = os.path.basename(src)[:-4]; f = dl(src, f"{rel_dir}/{name}.png")
    base = os.path.join(R, f"img/{rel_dir}/{name}"); ensure(base)
    im = Image.open(src).convert("RGBA"); bg = Image.new("RGBA", im.size, (245, 230, 208, 255)); bg.alpha_composite(im); bg = bg.convert("RGB"); bg.thumbnail((360, 360), Image.LANCZOS)
    bg.save(base + ".jpg", quality=84, optimize=True); bg.save(base + ".webp", quality=80, method=5)
    return f'<figure class="stk">{pic(f"/img/{rel_dir}/{name}", alt, 360, 360)}<div class="row"><a class="btn" href="{f}" download>I-download</a><button class="btn ghost" type="button" data-share="{f}">Share</button></div></figure>'
st = sorted(glob.glob(B + "stickers/*.png"))
figs = "".join(stick(f, "stickers", "Pancho sticker: " + C["stickers"][i][0]) for i, f in enumerate(st))
zs = make_zip(st, "downloads/pancho-chat-stickers.zip")
write("/stickers/", page("/stickers/", "Chat Stickers", f"{len(st)} libreng Pancho Pandesal stickers (transparent PNG) para sa Messenger at Viber.", "/img/og-cover.jpg",
    f'''<section class="section" style="padding-bottom:8px"><h1>Chat Stickers</h1><p class="lead">{len(st)} stickers ni Pancho na transparent PNG. Ipadala bilang larawan sa Messenger o Viber.</p>
{MOCKHERO["stickers"]}
<a class="btn" href="{zs}" download style="align-self:flex-start">{DL}I-download lahat (ZIP)</a></section><section class="stks">{figs}</section>
<section class="how"><h2>Paano gamitin?</h2><p>I-tap ang "Share" at piliin ang chat. Puwede ring i-download muna, tapos i-attach mula sa Gallery o Photos. Gusto mo ng naka-print? Nasa <a href="/printables/">Calendars at Printables</a> ang sticker sheet.</p></section>'''))
ITEMS.append(("stickers", "/stickers/", "/img/stickers/" + os.path.basename(st[1])[:-4], "Chat stickers ni Pancho", "Chat Stickers", "Para sa Messenger at Viber.", f"{len(st)} stickers · PNG"))

# ---------------- Buhay Pancho cast
from render_extra import CAST
REELS = FB + "reels/"
secs, chips, allc = [], "", []
for k, name, bio, *_ in CAST:
    sts = sorted(glob.glob(B + f"cast/stickers/pancho-{k}-sticker-*.png")); wps = sorted(glob.glob(B + f"cast/wallpapers/pancho-buhay-{k}-*.jpg")); allc += sts + wps
    ph = "".join(phone_fig(name, f"Phone wallpaper ni {name}", w, "buhay-pancho", os.path.basename(w)[:-4]) for w in wps)
    sk = "".join(stick(f, "buhay-pancho/stickers", f"Sticker ni {name}") for f in sts)
    chips += f'<a class="chip" href="#{k}">{E(name)}</a>'
    secs.append(f'<section class="section" id="{k}" style="padding-bottom:0"><h2>{E(name)}</h2><p class="note">{E(bio)}</p></section><section class="stks">{sk}</section><section class="phones">{ph}</section>')
gw = B + "cast/wallpapers/pancho-buhay-barkada.jpg"; cv_ = B + "cast/pancho-buhay-fb-cover.png"; allc += [gw, cv_]
zb = make_zip(allc, "downloads/buhay-pancho/pancho-buhay-pancho-pack.zip")
gph = phone_fig("Ang barkada", "Phone wallpaper ng barkada ni Pancho", gw, "buhay-pancho", "pancho-buhay-barkada")
cov = dl(cv_, "buhay-pancho/pancho-buhay-fb-cover.png"); covp = preview(cv_, "img/buhay-pancho/cover", (820, 312))
write("/buhay-pancho/", page("/buhay-pancho/", "Buhay Pancho", "Kilalanin ang barkada ni Pancho Pandesal: Mama Monay, Kape, Ensay at Sir Hopia. Libreng stickers at wallpapers.", covp + ".jpg",
    f'''<section class="section" style="padding-bottom:8px"><h1>Buhay Pancho</h1><p class="lead">Ang 3D cartoon series ni Pancho sa Facebook, kasama ang barkada. Kilalanin sila at iuwi ang stickers at wallpapers.</p>
{pic(covp, "Ang cast ng Buhay Pancho", 820, 312)}
<div class="row" style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn" href="{REELS}" rel="noopener">Panoorin ang Buhay Pancho</a><a class="btn ghost" href="{zb}" download>{DL}Buong pack (ZIP)</a><a class="btn ghost" href="{cov}" download>FB cover</a></div>
<div class="chips">{chips}</div></section>{"".join(secs)}
<section class="section" style="padding-bottom:0"><h2>Buong barkada</h2></section><section class="phones">{gph}</section>'''))
ITEMS.append(("buhay-pancho", "/buhay-pancho/", "/img/buhay-pancho/tile", "Buhay Pancho stickers at wallpapers", "Buhay Pancho", "Si Pancho at ang barkada, mula sa reels.", f"{len(CAST)} characters · stickers at wallpapers"))
_t = Image.new("RGB", (720, 900), (249, 227, 184)); _c = Image.open(B + "cast/tiles/pancho.jpg").resize((720, 720), Image.LANCZOS); _t.paste(_c, (0, 130))
os.makedirs(B + "cast/tiles", exist_ok=True); _t.save(B + "cast/tiles/home.jpg", quality=92); preview(B + "cast/tiles/home.jpg", "img/buhay-pancho/tile", (720, 900))

# ---------------- para kanino
WHO = [("Nanay", ["nanay", "solo-parent"]), ("Tatay", ["tatay", "tumatayong-ama"]), ("Asawa o mahal", ["mahal", "asawa", "ldr"]), ("Crush", ["crush"]), ("Kaibigan", ["kaibigan"]), ("Kapatid", ["kapatid"]),
       ("Lolo at Lola", ["lolo-lola", "lolo", "lola"]), ("Inaanak", ["inaanak"]), ("Katrabaho", ["katrabaho"]), ("Teacher", ["teacher", "adviser", "prof", "retired", "nagtuturo"]), ("Graduate", ["graduate", "pumasa", "anak", "pamangkin"]),
       ("May bagong trabaho", ["bagong-trabaho", "promotion"]), ("Nasa malayo", ["malayo"]), ("Sarili", ["sarili"]), ("Kahit sino", ["kahit-sino", "bagong-bahay", "tita", "ninong", "magulang"])]
groups, wchips = [], []
for who, ids in WHO:
    hits = [(k, c) for k in sets for c in sets[k]["cards"] if c["id"] in ids]
    if not hits: continue
    sid = slug(who); wchips.append(f'<a class="chip" href="#{sid}">{E(who)}</a>')
    tiles = "".join(f'<a class="tile" href="/cards/{k}/#{k}-{c["id"]}"{season_attr(SEASON.get(k))}>{pic(f"/img/{k}/{c["id"]}", c["label"], 720, 900)}<span>{E(sets[k]["title"])}</span></a>' for k, c in by_season(hits, lambda h: SEASON.get(h[0])))
    groups.append(f'<section class="who" id="{sid}"><h2>Para kay/sa {E(who)}</h2><div class="tiles">{tiles}</div></section>')
body = f'''<section class="section" style="padding-bottom:8px">
<h1>Para kanino?</h1>
<p class="lead">Piliin kung para kanino, at makikita mo ang lahat ng card ni Pancho para sa kanya.</p>
<div class="chips">{"".join(wchips)}</div>
</section>
{"".join(groups)}'''
write("/para-kanino/", page("/para-kanino/", "Para kanino?", "Hanapin ang libreng card ni Pancho para kay Nanay, Tatay, mahal, kaibigan, kapatid, inaanak, katrabaho, at iba pa.", "/img/kaarawan/nanay.jpg", body))

# ---------------- cards hub
total = sum(n for _, n in CARD_SETS); by0 = {i[0]: i for i in ITEMS}; ctiles = []
for k, _ in by_season(CARD_SETS, lambda c: SEASON.get(c[0])):
    _, url, img, alt, t, desc, meta = by0[k]
    ctiles.append(f'<a class="item" href="{url}"{season_attr(SEASON.get(k))}>{pic(img, alt, 720, 900)}<div class="in"><b>{E(t)}</b><span>{E(desc)}</span><small>{E(meta)}</small></div></a>')
body = f'''<section class="section" style="padding-bottom:8px">
<h1>Greeting Cards</h1>
<p class="lead">Mga card ni Pancho na may konting kilig at maraming tawa. Pumili ng okasyon, lagyan ng pangalan kung gusto mo, tapos i-download o i-share.</p>
{MOCKHERO["cards"]}
<div class="chips">{set_chips()}</div>
</section>
<section class="section" aria-label="Mga okasyon"><div class="grid">{"".join(ctiles)}</div></section>
<p class="note">Hanapin ayon sa tao: <a href="/para-kanino/">Para kanino?</a></p>'''
write("/cards/", page("/cards/", "Greeting Cards", f"{total} libreng nakakatawang card ni Pancho Pandesal: birthday, salamat, congrats, Bagong Taon, Valentine's at iba pa. May pangalan pa.", f"/img/kaarawan/{sets['kaarawan']['cards'][0]['id']}.jpg", body))
ITEMS.append(("cards", "/cards/", "", "Greeting Cards ni Pancho", "Greeting Cards", "Birthday, salamat, congrats, Bagong Taon, Valentine's at iba pa.", f"{len(CARD_SETS)} okasyon · {total} cards"))

# ---------------- home
ITEMS = [(it[0], it[1], MOCKTILE.get(it[0], it[2]) or it[2]) + tuple(it[3:]) for it in ITEMS]
by = {i[0]: i for i in ITEMS}
order = ["cards", "ipon", "pagbati", "buhay-pancho", "stickers", "wallpapers", "wall-art", "printables", "facebook-covers"]
grid = []
for k in order:
    _, url, img, alt, t, desc, meta = by[k]
    grid.append(f'<a class="item" href="{url}">{"<span class=new>Bago</span>" if k in NEW else ""}{pic(img, alt, 720, 900)}<div class="in"><b>{E(t)}</b><span>{E(desc)}</span><small>{E(meta)}</small></div></a>')
rng = random.Random(date.today().toordinal())
pool = [m for m in POSTED["moods"] if len(m["text"]) < 80]; rng.shuffle(pool)
lines = "".join(f'<li class="line"><p>{E(m["text"].replace(chr(10), " "))}</p><button class="copy" type="button" data-copy="{E(m["text"].replace(chr(10), " "))}">Copy</button></li>' for m in pool[:6])
_pb = Image.open(R + "/src/brand/pancho_base.png").convert("RGBA"); _bg = Image.new("RGBA", _pb.size, (251, 243, 230, 255)); _bg.alpha_composite(_pb)
os.makedirs(B + "brand", exist_ok=True); _bg.convert("RGB").save(B + "brand/pancho-hero.jpg", quality=92)
pb = preview(B + "brand/pancho-hero.jpg", "img/pancho", (300, 300))
hero_src = B + "cards/pasko/pancho-pasko-nanay.png"
hero = preview(hero_src, "img/pasko/hero", (1080, 1350))
who_chips = "".join(f'<a class="chip" href="/para-kanino/#{slug(w)}">{E(w)}</a>' for w, _ in WHO[:9])
# Home feature follows the calendar: (from MM-DD, to MM-DD, tag, heading, text, button, url, image)
def ci(k, c): return f"/img/{k}/{c}"
FEATURES = [
    ("11-01", "12-25", "Ngayong Disyembre", "Pasko 2026 Cards", f"{len(sets['pasko']['cards'])} nakakatawang card para kay Nanay, Tatay, sa mahal mo, inaanak, katrabaho, nasa malayo, at sa sarili mo.", "Tingnan ang mga card", "/cards/pasko/", hero),
    ("12-26", "01-05", "Bagong Taon", "Salubungin ang 2027", "Bagong Taon cards na may pangalan, at 2027 Ipon Challenge para sa panibagong simula.", "Bagong Taon cards", "/cards/bagong-taon/", ci("bagong-taon", sets["bagong-taon"]["cards"][0]["id"])),
    ("01-06", "01-19", "Ngayong Enero", "2027 Ipon Challenge", "52-week, ₱20 a day, o pang-sweldo. Pumili ng kaya mo at simulan na.", "Simulan ang ipon", "/ipon/", "/img/ipon/52-linggo"),
    ("01-20", "02-14", "Ngayong Pebrero", "Valentine's Cards", "Para sa mahal mo, sa crush mo, o sa sarili mong matagal nang single.", "Tingnan ang mga card", "/cards/valentines/", ci("valentines", sets["valentines"]["cards"][0]["id"])),
    ("03-01", "04-20", "Graduation season", "Graduation Cards", "Para sa nakaraos sa puyat, thesis at group project.", "Batiin ang graduate", "/cards/graduation/", ci("graduation", "anak")),
    ("04-21", "05-10", "Ngayong Mayo", "Mother's Day Cards", "Para kay Nanay, Lola, Tita at sa lahat ng nagpapakananay.", "Batiin si Nanay", "/cards/mothers-day/", ci("mothers-day", "nanay")),
    ("06-01", "06-21", "Ngayong Hunyo", "Father's Day Cards", "Para kay Tatay, Lolo at sa mga tumatayong ama.", "Batiin si Tatay", "/cards/fathers-day/", ci("fathers-day", "tatay")),
    ("09-15", "10-06", "Ngayong Oktubre", "Teacher's Day Cards", "Pasasalamat para sa mga guro.", "Batiin si Teacher", "/cards/teachers-day/", ci("teachers-day", "teacher")),
    ("", "", "Araw-araw", "Good Morning at Good Night", "Isang larawan bawat araw para sa family GC.", "Tingnan", "/pagbati/", pb_og),
]
def in_range(md, a, b): return bool(a) and ((a <= md <= b) if a <= b else (md >= a or md <= b))
_md = TODAY[5:]
_on = next((n for n, f in enumerate(FEATURES) if in_range(_md, f[0], f[1])), len(FEATURES) - 1)
features = "".join(f'''<div class="feature" data-from="{a}" data-to="{b}"{"" if n == _on else " hidden"}>
{pic(img, h, lazy=n != _on)}
<div class="in"><span class="tag">{E(tg)}</span><h2>{E(h)}</h2><p>{E(tx)}</p><a class="btn light" href="{u}" style="align-self:flex-start">{E(bt)}</a></div>
</div>''' for n, (a, b, tg, h, tx, bt, u, img) in enumerate(FEATURES))
body = f'''<section class="hero">
<div class="text">
{pic(pb, "Si Pancho Pandesal", cls="pancho", lazy=False)}
<p class="eyebrow">Libreng downloads</p>
<h1>Konting tawa, para sa mga taong mahalaga sa’yo.</h1>
<p class="lead">Cards, wallpapers, posters, planners at stickers ni Pancho Pandesal. Libre lahat, walang sign-up. Puwede mo pang ilagay ang pangalan ng padadalhan mo.</p>
</div>
{features}
</section>
<section class="section" aria-labelledby="okasyon" style="padding-bottom:0">
<h2 id="okasyon">Cards para sa bawat okasyon</h2>
<div class="chips">{set_chips("short")}</div>
</section>
<section class="section" aria-labelledby="kanino" style="padding-bottom:8px">
<h2 id="kanino">Para kanino?</h2>
<div class="chips">{who_chips}<a class="chip" href="/para-kanino/">Iba pa →</a></div>
</section>
<section class="section" aria-labelledby="lahat">
<h2 id="lahat">Lahat ng libreng downloads</h2>
<div class="grid">{"".join(grid)}</div>
</section>
<section class="section" aria-labelledby="linya">
<div class="subhead"><h2 id="linya">Mga linya ni Pancho ngayong araw</h2><a class="more" href="/wallpapers/">Gawing wallpaper →</a></div>
<p class="note" style="margin-top:0">Mula sa mga mood post ni Pancho. I-copy para sa caption o My Day.</p>
<ul class="lines">{lines}</ul>
</section>'''
ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "Pancho Pandesal", "url": SITE + "/", "inLanguage": "tl",
      "publisher": {"@type": "Organization", "name": "Pancho Pandesal", "sameAs": [FB]}}
write("/", page("/", "Pancho Pandesal: Libreng Downloads", "Libreng nakakatawang greeting cards, good morning images, chat stickers, phone wallpapers, 2027 ipon challenge, calendar at planners mula kay Pancho Pandesal.", "/img/og-cover.jpg", body, jsonld=ld, full_title="Pancho Pandesal: libreng cards, wallpapers at printables"))

# ---------------- about / privacy / terms / 404
write("/tungkol/", page("/tungkol/", "Tungkol kay Pancho", "Si Pancho Pandesal ay isang maliit na tinapay na may malalaking saloobin, sa Facebook.", "/img/og-cover.jpg", f'''<section class="section prose">
<h1>Tungkol kay Pancho</h1>
<p>Si Pancho Pandesal ay isang tahimik na pandesal na may totoong saloobin: tungkol sa lunes, sweldo, kanin, traffic, pamilya, at sa mga araw na gusto mo lang humiga.</p>
<p>Ang site na ito ang tahanan ng mga libreng download ni Pancho: mga card, wallpaper, wall art, calendar at planner. Libre lahat, at walang kailangang sign-up.</p>
<h2>Makipag-ugnayan</h2>
<p>Mag-message kay <a href="{FB}" rel="noopener">Pancho Pandesal sa Facebook</a>.</p>
</section>'''))
write("/privacy/", page("/privacy/", "Privacy", "Paano pinangangalagaan ng site ni Pancho Pandesal ang privacy mo.", "/img/og-cover.jpg", '''<section class="section prose">
<h1>Privacy</h1>
<p>Walang account, walang sign-up, at hindi kami humihingi ng email.</p>
<p><b>Pangalan sa card.</b> Kapag naglagay ka ng pangalan sa card, sa phone o computer mo lang ginagawa ang larawan. Hindi ito ipinapadala o sine-save sa amin.</p>
<p><b>Cookies.</b> Hindi gumagamit ang site ng sarili nitong cookies o ng advertising trackers.</p>
<p><b>Hosting.</b> Naka-host ang site sa Cloudflare Pages. Gaya ng lahat ng website, may teknikal na record ang server ng mga pagbisita (hal. oras at uri ng browser) para gumana at maprotektahan ang site.</p>
<p><b>Mga link.</b> May mga link papunta sa Facebook. May sariling privacy policy ang site na iyon.</p>
<p>Huling na-update: ''' + TODAY + '''</p>
</section>'''))
write("/terms/", page("/terms/", "Terms", "Mga patakaran sa paggamit ng libreng downloads ni Pancho Pandesal.", "/img/og-cover.jpg", '''<section class="section prose">
<h1>Terms</h1>
<p><b>Libre para sa personal na gamit.</b> Puwede mong i-download, i-print, gamiting wallpaper o cover photo, at ipadala sa pamilya at kaibigan ang lahat ng nasa site na ito.</p>
<p><b>Huwag ibenta.</b> Bawal ibenta o gamitin sa produkto (hal. damit, tasa, naka-print na card na ibinebenta) si Pancho, ang mga linya, larawan at file nang walang pahintulot ng Pancho Pandesal.</p>
<p><b>Huwag alisin ang credit.</b> Pakiusap, huwag tanggalin ang logo ni Pancho at ang facebook.com/PanchoPandesalPH sa mga file.</p>
<p>© 2026 Pancho Pandesal.</p>
<p>Huling na-update: ''' + TODAY + '''</p>
</section>'''))
nf = page("/404.html", "Hindi mahanap", "Hindi mahanap ang page.", "/img/og-cover.jpg", '''<section class="section">
<h1>Naku, wala dito ang page na ito.</h1>
<p class="lead">Baka naubos na, parang pandesal sa umaga. Narito ang mga pinakabinibisita:</p>
<div class="chips"><a class="chip" href="/cards/">Greeting Cards</a><a class="chip" href="/cards/kaarawan/">Birthday cards</a><a class="chip" href="/wallpapers/">Wallpapers</a><a class="chip" href="/wall-art/">Wall Art</a><a class="chip" href="/printables/">Calendars at Printables</a></div>
</section>''', crumbs=False)
PAGES.remove("/404.html"); open(os.path.join(R, "404.html"), "w").write(nf)

# ---------------- headers, redirects, manifest, robots, sitemap
open(os.path.join(R, "_headers"), "w").write("/downloads/*\n  Content-Disposition: attachment\n  Cache-Control: public, max-age=3600\n/assets/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n")
open(os.path.join(R, "_redirects"), "w").write("".join(f"/{k}/ /cards/{k}/ 301\n/{k} /cards/{k}/ 301\n" for k, _ in CARD_SETS)
    + "/birthday/ /cards/kaarawan/ 301\n/birthday /cards/kaarawan/ 301\n/kalendaryo-2027 /wallpapers/kalendaryo-2027/ 301\n/kalendaryo-2027/ /wallpapers/kalendaryo-2027/ 301\n/calendar /printables/ 301\n/planners /printables/ 301\n")
open(os.path.join(R, "manifest.webmanifest"), "w").write(json.dumps({
    "name": "Pancho Pandesal: Libreng Downloads", "short_name": "Pancho", "start_url": "/", "display": "standalone",
    "background_color": "#FBF3E6", "theme_color": "#FBF3E6", "lang": "tl",
    "icons": [{"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, ensure_ascii=False, indent=1))
open(os.path.join(R, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
urls = "".join(f"<url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod></url>" for p in sorted(set(PAGES)))
open(os.path.join(R, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
print("built", len(PAGES), "pages; card sets:", [k for k, _ in CARD_SETS], "wallpapers:", nw)

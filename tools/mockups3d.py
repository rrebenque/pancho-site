"""Photo-style mockups (4:5) rendered in Blender Cycles from the real downloads, into _build/mockups/photo/<key>.jpg,
which build_site.py prefers over the drawn ones. Needs `pip install bpy` (Python 3.13). Usage: python tools/mockups3d.py [keys...]"""
import bpy, bmesh, glob, math, os, random, sys
from mathutils import Vector

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = R + "/_build/"
def g(p): return sorted(glob.glob(B + p))

def lin(h):
    h = h.lstrip("#")
    return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)) + (1,)
def mat(name, color="#ffffff", rough=.6, metal=0.0, img=None, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img); t.extension = "CLIP"; t.interpolation = "Cubic"
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if emit:
            b.inputs["Base Color"].default_value = (0, 0, 0, 1); nt.links.remove(b.inputs["Base Color"].links[0])
            nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m
def wood(c1="#c9935c", c2="#a8713f", scale=1.0):
    m = bpy.data.materials.new("wood"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    b = nt.nodes["Principled BSDF"]; tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.35 * scale, 5 * scale, 1)
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 9; nz.inputs["Distortion"].default_value = 1.2
    rp = N("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].position = .38; e[0].color = lin(c2); e[1].position = .66; e[1].color = lin(c1)
    bm = N("ShaderNodeBump"); bm.inputs["Strength"].default_value = .12; bm.inputs["Distance"].default_value = .05
    L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs["Vector"], nz.inputs["Vector"]); L(nz.outputs["Fac"], rp.inputs["Fac"])
    L(rp.outputs["Color"], b.inputs["Base Color"]); L(nz.outputs["Fac"], bm.inputs["Height"]); L(bm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = .45
    return m
def plaster(color):
    m = mat("plaster", color, .9); nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 14; nz.inputs["Detail"].default_value = 8
    bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = .18; bm.inputs["Distance"].default_value = .08
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return m

def link(o): bpy.context.collection.objects.link(o); return o
def obj(name, bm, m, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; return o
def rrect(w, h, r, seg=8):
    pts = []
    for cx, cy, a0 in [(w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)]:
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts
def slab(w, h, t, r, m, loc, rot=(0, 0, 0), bevel=.02):
    bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in rrect(w, h, r)]; f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, t), verts=[v for v in ex["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj("slab", bm, m, loc, rot)
    if bevel:
        mod = o.modifiers.new("b", "BEVEL"); mod.width = min(bevel, t * .45); mod.segments = 3; mod.limit_method = "ANGLE"
    return o
def sheet(img, w, loc, rot=(0, 0, 0), curl=0.0, r=.02, rough=.55, emit=0.0, h=None, parent=None):
    """A printed sheet (or screen) showing img, lying in its local XY plane."""
    im = bpy.data.images.load(img); h = h or w * im.size[1] / im.size[0]
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("u"); nx, ny = 24, 30; grid = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx, j / ny; z = curl * (max(0, u - .65) / .35) ** 2 * (1 - v) if curl else 0
            row.append(bm.verts.new(((u - .5) * w, (v - .5) * h, z)))
        grid.append(row)
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uv].uv = (a / nx, b / ny)
    o = obj("sheet", bm, mat("print", "#ffffff", rough, img=img, emit=emit), loc, rot, smooth=True)
    if parent: o.parent = parent
    return o
def sticker(img, w, loc, rz=0):
    o = sheet(img, w, loc, (0, 0, rz), rough=.35)
    m = o.data.materials[0]; nt = m.node_tree; t = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    nt.links.new(t.outputs["Alpha"], nt.nodes["Principled BSDF"].inputs["Alpha"]); return o
def lathe(profile, m, loc, seg=48):
    bm = bmesh.new(); rings = []
    for r, z in profile: rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj("lathe", bm, m, loc, smooth=True)
def mug(x, y, s=1.0, color="#f4f1ea"):
    m = mat("enamel", color, .18)
    lathe([(.001, 0), (.52 * s, 0), (.58 * s, .06 * s), (.6 * s, 1.15 * s), (.57 * s, 1.18 * s), (.53 * s, 1.15 * s), (.52 * s, .2 * s), (.001, .16 * s)], m, (x, y, 0))
    lathe([(.001, .92 * s), (.525 * s, .92 * s)], mat("coffee", "#3b2012", .1), (x, y, 0))
    bpy.ops.mesh.primitive_torus_add(major_radius=.34 * s, minor_radius=.085 * s, location=(x + .68 * s, y, .62 * s), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth()
def pandesal(x, y, s=1.0, z=0.0, seed=1):
    rnd = random.Random(seed)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, location=(x, y, z + .33 * s))
    o = bpy.context.object; o.scale = (.62 * s, .48 * s, .36 * s); o.rotation_euler.z = rnd.uniform(0, 3); bpy.ops.object.shade_smooth()
    for v in o.data.vertices:
        if v.co.z < -.6: v.co.z = -.6 + (v.co.z + .6) * .2
    tex = bpy.data.textures.new("crumb", "CLOUDS"); tex.noise_scale = .35; d = o.modifiers.new("d", "DISPLACE"); d.texture = tex; d.strength = .09
    m = mat("crust", "#d99a45", .62); nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.5; nz.inputs["Detail"].default_value = 10
    rp = nt.nodes.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].position = .4; e[0].color = lin("#b4702a"); e[1].position = .68; e[1].color = lin("#eebd68")
    bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = .5; bm.inputs["Distance"].default_value = .05
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 28
    bs = nt.nodes["Principled BSDF"]; nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(n2.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], bs.inputs["Normal"]); o.data.materials.append(m)
    cm = mat("crumbs", "#f3d39a", .85); rz = o.rotation_euler.z; ca, sa = math.cos(rz), math.sin(rz)
    cb = bmesh.new(); bmesh.ops.create_icosphere(cb, subdivisions=1, radius=1); me = bpy.data.meshes.new("cr"); cb.to_mesh(me); cb.free(); me.materials.append(cm)
    for i in range(420):
        u, a = rnd.uniform(.3, 1), rnd.uniform(0, 6.283); h = math.sqrt(1 - u * u)
        px, py = h * math.cos(a) * .62 * s, h * math.sin(a) * .48 * s
        c = link(bpy.data.objects.new("cr", me)); c.location = (x + px * ca - py * sa, y + px * sa + py * ca, z + .33 * s + u * .36 * s + .012 * s)
        c.scale = (rnd.uniform(.005, .011) * s,) * 2 + (rnd.uniform(.008, .016) * s,)
def bread(*items):
    """Pandesal (x, y, size, seed) served on a small ceramic saucer."""
    cx = sum(i[0] for i in items) / len(items); cy = sum(i[1] for i in items) / len(items)
    r = max(math.hypot(i[0] - cx, i[1] - cy) + .66 * i[2] for i in items) + .16
    lathe([(.001, 0), (r * .66, 0), (r * .72, .05), (r * .98, .17), (r, .2), (r * .97, .215), (r * .74, .12), (r * .66, .1), (.001, .1)], mat("ceramic", "#f6f2ea", .16), (cx, cy, 0), 72)
    for x, y, s, seed in items: pandesal(x, y, s, .09, seed)
def pencil(x, y, rz, color="#d67a28"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=.085, depth=3.0, location=(x, y, .1), rotation=(0, math.pi / 2, math.radians(rz)))
    bpy.context.object.data.materials.append(mat("pencil", color, .35))
    d = Vector((math.cos(math.radians(rz)), math.sin(math.radians(rz)), 0))
    for depth, r1, r2, off, c, rough in [(.34, .085, .012, 1.67, "#e8c08c", .7), (.16, .09, .09, -1.55, "#b9bcc2", .3), (.2, .088, .088, -1.72, "#e2857f", .7)]:
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r1, radius2=r2, depth=depth, location=Vector((x, y, .1)) + d * off, rotation=(0, math.pi / 2, math.radians(rz)))
        bpy.context.object.data.materials.append(mat("tip", c, rough, .9 if c == "#b9bcc2" else 0))
def plant(x, y, z=0, s=1.0):
    lathe([(.001, 0), (.42 * s, 0), (.56 * s, .8 * s), (.5 * s, .8 * s), (.001, .72 * s)], mat("pot", "#c46f4a", .7), (x, y, z))
    rnd = random.Random(4); m = mat("leaf", "#5c8a4a", .5)
    for i in range(46):
        a, el = rnd.uniform(0, 6.28), rnd.uniform(.25, 1.35); d = rnd.uniform(.35, .8) * s
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, location=(x + d * math.cos(a) * math.cos(el), y + d * math.sin(a) * math.cos(el), z + .8 * s + d * math.sin(el)))
        o = bpy.context.object; o.scale = (.26 * s, .13 * s, .025 * s); o.rotation_euler = (rnd.uniform(-.5, .5), -el * .6, a); o.data.materials.append(m); bpy.ops.object.shade_smooth()
def phone(img, x, y, rz, w=2.7):
    im = bpy.data.images.load(img); sh = w * 2400 / 1080
    slab(w + .2, sh + .2, .24, .38, mat("body", "#1d1c21", .28, .6), (x, y, .0), (0, 0, rz), .07)
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("u"); pts = rrect(w, sh, .3, 10)
    f = bm.faces.new([bm.verts.new((px, py, 0)) for px, py in pts])
    for lp, (px, py) in zip(f.loops, pts): lp[uv].uv = (px / w + .5, py / sh + .5)
    obj("screen", bm, mat("screen", img=img, rough=.12, emit=1.0), (x, y, .252), (0, 0, rz))
    a = math.radians(rz); oy = sh / 2 - .22
    slab(.8, .2, .012, .09, mat("notch", "#0c0c0e", .3), (x - oy * math.sin(a), y + oy * math.cos(a), .253), (0, 0, rz), 0)
def clip(x, y, z=0):
    slab(1.1, .34, .16, .06, mat("clip", "#3c3c44", .3, .7), (x, y, z))

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def camera(pos, target, lens=60, fstop=2.0, focus=None):
    c = bpy.data.cameras.new("c"); c.lens = lens; c.sensor_fit = "VERTICAL"; c.sensor_height = 30
    o = link(bpy.data.objects.new("c", c)); o.location = pos
    o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    c.dof.use_dof = True; c.dof.focus_distance = focus or (Vector(target) - Vector(pos)).length; c.dof.aperture_fstop = fstop
    bpy.context.scene.camera = o
def lights(key=(-7, 3, 9), e=900, warm=(1, .9, .78)):
    for pos, en, size, col in [(key, e, 3.5, warm), ((8, -4, 6), e * .22, 8, (.82, .88, 1)), ((2, 9, 7), e * .25, 4, (1, .96, .9))]:
        l = bpy.data.lights.new("l", "AREA"); l.energy = en; l.size = size; l.color = col; o = link(bpy.data.objects.new("l", l)); o.location = pos
        o.rotation_euler = (-Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (1, .95, .88, 1); bg.inputs["Strength"].default_value = .32
def table(m=None): slab(60, 60, .5, .1, m or wood(), (0, 0, -.5), bevel=0)
def render(key, samples=80):
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02
    s.render.resolution_x, s.render.resolution_y = 1000, 1250; s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 90
    os.makedirs(B + "mockups/photo", exist_ok=True); s.render.filepath = B + f"mockups/photo/{key}.jpg"; bpy.ops.render.render(write_still=True); print("MOCK", key, flush=True)

def flat(tilt=38, dist=20, look=(0, 0, 0), lens=70):
    a = math.radians(tilt)
    camera((look[0], look[1] - dist * math.sin(a), dist * math.cos(a)), look, lens, 1.2)

def cards():
    table(wood("#d2a06a", "#b47c48")); c = g("cards/kaarawan/*.png")
    sheet(c[5], 4.3, (-1.5, .5, .02), (0, 0, 9)); sheet(c[1], 4.3, (1.3, -.7, .06), (0, 0, -7), curl=.22)
    mug(-2.6, 3.6, 1.1); bread((2.05, 3.6, 1.1, 3), (3.0, 3.05, .95, 5)); pencil(-2.3, -3.9, 18)
    lights(); flat(32, 27, (0, .2, 0))
def tall(k):
    """9:20 centre crop of a wallpaper, to fit the mockup phone screen (cropped by the system Python, which has PIL)."""
    import subprocess
    src, out = g(f"wallpapers/pancho-wallpaper-{k}.jpg")[0], f"/tmp/mock-{k}.jpg"
    subprocess.run(["python3", "-c", "import sys;from PIL import Image;im=Image.open(sys.argv[1]).convert('RGB');w=round(im.height*9/20);x=(im.width-w)//2;im.crop((x,0,x+w,im.height)).save(sys.argv[2],quality=94)", src, out], check=True)
    return out
def wallpapers():
    table(wood("#8a6248", "#6b4630")); phone(tall("cozy-ulan"), -1.55, -.1, 7); phone(tall("clay-panaderya"), 1.6, .2, -8)
    mug(2.7, 4.9, 1.0, "#cfd8ee"); bread((-2.6, 4.7, 1.05, 8))
    lights(e=700); flat(30, 27, (0, .1, 0))
def wall_art():
    slab(40, 40, .4, .1, plaster("#e9dfd0"), (0, 1.0, 8), (90, 0, 0), 0)
    slab(16, 3.4, .35, .05, wood("#b98556", "#95653a"), (0, -.9, -.35), bevel=.05)
    def frame(img, w, x, z, col, y=0.0):
        im = bpy.data.images.load(img); h = w * im.size[1] / im.size[0]
        slab(w + .9, h + .9, .16, .03, mat("fr", col, .4), (x, y + .32, z), (90, 0, 0), .04)
        slab(w + .62, h + .62, .06, .01, mat("mat", "#faf8f3", .8), (x, y + .165, z), (90, 0, 0), 0)
        sheet(img, w, (x, y + .09, z), (90, 0, 0))
    f = g("wallart/*8x10.jpg")
    frame(f[1], 3.1, -1.75, 5.5, "#6f4a2c"); frame(f[4], 3.1, 2.25, 6.2, "#2e2a28"); frame(f[7], 2.2, 1.0, 1.55, "#b08355", -.9)
    plant(-2.5, -.9, 0, 1.15); mug(3.4, -1.3, .8)
    lights((-8, -8, 12), 1500); camera((0, -24, 5.4), (0, 0, 3.9), 66, 1.6)
def printables():
    table(wood("#cfa679", "#ad8052")); sheet(B + "printables/thumbs/calendar.jpg", 4.4, (.5, .9, .03), (0, 0, -2)); clip(.6, 3.95, .03)
    sheet(B + "printables/thumbs/budget.jpg", 3.8, (-1.7, -1.9, .09), (0, 0, 11), curl=.15); sheet(B + "printables/thumbs/bookmarks.jpg", 2.9, (2.5, -2.4, .06), (0, 0, -13))
    pencil(.9, -3.9, 24); mug(-3.1, 3.0, 1.0); bread((3.1, 3.5, 1.0, 11))
    lights(); flat(30, 29, (0, -.1, 0))
def facebook_covers():
    table(wood("#b98a61", "#936541")); slab(30, .5, 16, .1, plaster("#dfe7ee"), (0, 7.2, 0), bevel=0)
    al = mat("alu", "#c4c7cd", .32, .85); slab(7.6, 4.8, .2, .25, al, (0, -.4, 0))
    for r in range(5):
        for c in range(13): slab(.46, .4, .04, .08, mat("key", "#2b2b30", .5), (-3.3 + c * .55, 1.45 - r * .52, .2), bevel=.012)
    slab(2.7, 1.45, .012, .12, mat("pad", "#b3b6bd", .25, .8), (0, -1.85, .2), bevel=0)
    tilt = 102; hy = 2.1
    lid = link(bpy.data.objects.new("lid", None)); lid.location = (0, hy, .2); lid.rotation_euler.x = math.radians(tilt)
    s = slab(7.6, 4.9, .16, .25, al, (0, 2.45, -.16)); s.parent = lid
    bz = slab(7.3, 4.6, .012, .15, mat("bz", "#15151a", .25), (0, 2.45, .0), bevel=0); bz.parent = lid
    ui = slab(6.9, 4.2, .006, .02, mat("ui", "#f0f2f5", .3, emit=0), (0, 2.45, .013), bevel=0); ui.parent = lid
    um = ui.data.materials[0].node_tree.nodes["Principled BSDF"]; um.inputs["Base Color"].default_value = (0, 0, 0, 1)
    um.inputs["Emission Color"].default_value = lin("#f0f2f5"); um.inputs["Emission Strength"].default_value = 1
    sheet(g("covers/*.png")[0], 6.9, (0, 3.27, .022), emit=1.0, parent=lid, rough=.2)
    av = g("cast/tiles/pancho.jpg")[0]; sheet(av, 1.25, (-2.55, 1.9, .03), emit=1.0, parent=lid)
    for w, x, y in [(2.4, -.4, 1.75), (1.7, -.75, 1.4)]:
        bar = slab(w, .17, .004, .08, mat("bar", "#b9bec7", .5), (x, y, .022), bevel=0); bar.parent = lid
    mug(-4.5, -1.4, .95); bread((4.4, -2.2, .9, 2))
    lights((-8, -5, 10), 1000); camera((0, -18.5, 9.4), (0, .7, 1.8), 47, 1.6)
def ipon():
    table(wood("#c7955f", "#a4713f")); sheet(B + "ipon/thumbs/52-linggo.jpg", 5.0, (.2, .2, .03), (0, 0, -4), curl=.18)
    coin = mat("coin", "#d9b25a", .28, 1.0); silver = mat("coin2", "#c9ccd1", .25, 1.0); rnd = random.Random(9)
    for x, y, n in [(-3.2, -2.9, 7), (-2.5, -3.9, 4), (-3.7, -4.0, 2), (3.3, 2.6, 5)]:
        for i in range(n): lathe([(.001, 0), (.42, 0), (.43, .03), (.42, .09), (.001, .085)], coin if x < 0 else silver, (x + rnd.uniform(-.06, .06), y + rnd.uniform(-.06, .06), i * .095))
    lathe([(.001, 0), (.42, 0), (.43, .03), (.42, .09), (.001, .085)], coin, (2.4, -3.4, 0))
    pencil(2.9, -1.6, 74, "#4f7d5a"); mug(-2.9, 3.4, 1.0, "#cfe3d3"); bread((2.6, 4.0, 1.0, 4))
    lights(); flat(30, 27, (0, 0, 0))
def stickers():
    table(mat("paper", "#e9ded0", .85)); slab(7.4, 9.6, .04, .3, mat("sheet", "#fbfaf7", .5), (0, 0, 0), (0, 0, -3), 0)
    st = g("stickers/*.png"); pick = [st[i] for i in (0, 2, 4, 5, 7, 10, 11, 15, 19)] if len(st) >= 20 else st[:9]
    rnd = random.Random(3)
    for k, p in enumerate(pick):
        sticker(p, 2.3, (-2.3 + (k % 3) * 2.3 + rnd.uniform(-.08, .08), 2.8 - (k // 3) * 2.8, .06 + k * .001), rnd.uniform(-8, 8))
    cs = g("cast/stickers/*monay-sticker-1.png") + g("cast/stickers/*hopia-sticker-1.png")
    sticker(cs[0], 2.0, (-4.0, -4.6, .09), 14); sticker(cs[1], 2.0, (4.0, 4.4, .09), -14)
    pencil(3.0, -5.2, 32, "#c4515f")
    lights(e=800); flat(22, 28, (0, 0, 0))

SCENES = {"cards": cards, "wallpapers": wallpapers, "wall-art": wall_art, "printables": printables, "facebook-covers": facebook_covers, "ipon": ipon, "stickers": stickers}
if __name__ == "__main__":
    for k in (sys.argv[1:] or SCENES):
        reset(); SCENES[k](); render(k, int(os.environ.get("SPP", 80)))

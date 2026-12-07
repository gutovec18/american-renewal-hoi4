"""Turn downloaded public-domain photos into HOI4-style art.

  focus icons    96x88 PNG: a duotone photo in a bronze medallion with a
                 laurel wreath, tinted by branch (politics red, industry
                 amber, navy blue, ...). The frame is drawn here, not copied.
  event pictures 210x176 PNG: the photo cropped to fit. Real colour photos
                 keep their colour; black-and-white ones get a warm period
                 tint. Vignette, grain and a dark inner edge.

Inputs (downloads; treated as untrusted data, only decoded by Pillow):
  <art>/raw_focus/<FOCUS_ID>.<ext> and raw_focus_2/   <art>/raw_events/usar_<N>.<ext>
Outputs (in usa_rework/):
  gfx/interface/goals/usar/*.png, gfx/event_pictures/usar/*.png,
  interface/usar_goals.gfx, interface/usar_eventpictures.gfx,
  focus `icon =` and event `picture =` lines for everything that has art.

Run from the session root, after the focus generators (they rewrite icons):
  python3 -I tools/make_art.py <art dir>
"""
import sys, os, re, glob, math, random
sys.path.append(os.path.expanduser('~/Library/Python/3.9/lib/python/site-packages'))
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance, ImageChops

Image.MAX_IMAGE_PIXELS = 80_000_000
ART = sys.argv[1]
MOD = 'usa_rework'
FOCUS_FILE = f'{MOD}/common/national_focus/usa_rework_focus.txt'
SS = 4                      # supersampling
FW, FH = 96, 88             # focus icon
EW, EH = 210, 176           # event picture

# Branch tints by focus column: (dark, light) for the duotone background.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from focus_layout import branch_at, focus_positions
TINTS = {   # branch -> (dark, light) duotone
    'politics': ((70, 12, 14), (226, 196, 170)),
    'new_deal': ((22, 56, 30), (220, 214, 180)),
    'industry': ((74, 44, 12), (236, 208, 160)),
    'foreign': ((14, 52, 58), (210, 222, 210)),
    'army': ((48, 52, 22), (222, 214, 176)), 'high_command': ((48, 52, 22), (222, 214, 176)), 'armor': ((48, 52, 22), (222, 214, 176)),
    'air': ((24, 44, 70), (214, 220, 226)),
    'navy': ((12, 26, 64), (206, 214, 230)),
    'science': ((40, 22, 58), (220, 206, 226)), 'intel': ((40, 22, 58), (220, 206, 226)),
    'postwar': ((16, 50, 92), (220, 228, 236)),
}

def tint_for(xy):
    return TINTS.get(branch_at(*xy), ((40, 40, 40), (220, 220, 220)))

def load(path):
    im = Image.open(path)
    im.draft('RGB', (1200, 1200))
    im = ImageOps.exif_transpose(im)
    return im.convert('RGB')

def cover(im, w, h, ybias=0.42):
    """Scale and crop to fill w x h, crop centred a little above the middle."""
    s = max(w / im.width, h / im.height)
    im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
    x = (im.width - w) // 2
    y = int((im.height - h) * ybias)
    return im.crop((x, y, x + w, y + h))

def duotone(im, dark, light, contrast=1.35):
    g = ImageOps.autocontrast(im.convert('L'), cutoff=1)
    g = ImageEnhance.Contrast(g).enhance(contrast)
    return ImageOps.colorize(g, dark, light)

# ------------------------------------------------------------------ focus icons
def leaf(size, angle, col):
    w, h = size
    L = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.ellipse((w - w // 2, h - h // 2 - h // 3, w + w // 2, h + h // 2 + h // 3), fill=(40, 26, 10, 255))
    d.ellipse((w - w // 2 + SS, h - h // 2 - h // 3 + SS, w + w // 2 - SS, h + h // 2 + h // 3 - SS), fill=col)
    d.line((w, h - h // 2, w, h + h // 2), fill=(90, 62, 24, 255), width=max(1, SS // 2))
    return L.rotate(angle, resample=Image.BICUBIC, expand=True)

def bronze_ring(size, cx, cy, r, width):
    ring = Image.new('RGBA', size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    for i in range(width):
        t = i / max(1, width - 1)
        c = (int(118 + 70 * math.sin(t * math.pi)), int(80 + 50 * math.sin(t * math.pi)), int(30 + 24 * math.sin(t * math.pi)), 255)
        d.ellipse((cx - r + i, cy - r + i, cx + r - i, cy + r - i), outline=c, width=2)
    # light from the top-left
    hl = Image.new('L', size, 0)
    ImageDraw.Draw(hl).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    grad = Image.linear_gradient('L').rotate(45, expand=False).resize(size)
    shade = ImageChops.multiply(hl, grad)
    ring_rgb = ring.convert('RGB')
    lit = ImageEnhance.Brightness(ring_rgb).enhance(1.35)
    dark = ImageEnhance.Brightness(ring_rgb).enhance(0.65)
    mixed = Image.composite(dark, lit, shade)
    mixed.putalpha(ring.getchannel('A'))
    return mixed

def star(d, cx, cy, r, fill, outline):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline)

def focus_icon(src, x):
    W, H = FW * SS, FH * SS
    cx, cy, r = W // 2, int(H * 0.47), int(H * 0.40)
    dark, light = tint_for(x)
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))

    # laurel wreath behind the medallion
    wreath = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    rng = random.Random(str(x))
    for side in (-1, 1):
        for k in range(9):
            a = math.radians(200 - k * 16) if side < 0 else math.radians(-20 + k * 16)
            a = math.pi - a if side < 0 else a
            ang = math.radians(110 + k * 16) if side < 0 else math.radians(70 - k * 16)
            lx = cx + (r + 5 * SS) * math.cos(ang)
            ly = cy + (r + 5 * SS) * math.sin(ang)
            if ly < cy - r * 0.55: continue
            col = (138 + rng.randint(-14, 14), 102 + rng.randint(-10, 10), 44, 255)
            lf = leaf((7 * SS, 11 * SS), -math.degrees(ang) + (90 if side < 0 else -90) + side * 35, col)
            wreath.alpha_composite(lf, (int(lx - lf.width / 2), int(ly - lf.height / 2)))

    # photo disc
    photo = duotone(cover(load(src), 2 * r, 2 * r), dark, light)
    vign = Image.new('L', photo.size, 0)
    ImageDraw.Draw(vign).ellipse((0, 0, photo.width, photo.height), fill=255)
    vign = vign.filter(ImageFilter.GaussianBlur(r * 0.35))
    photo = Image.composite(photo, Image.new('RGB', photo.size, dark), vign)
    mask = Image.new('L', photo.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, photo.width - 1, photo.height - 1), fill=255)
    disc = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    disc.paste(photo, (cx - r, cy - r), mask)

    ring = bronze_ring((W, H), cx, cy, r + 2 * SS, 5 * SS)
    d = ImageDraw.Draw(ring)
    d.ellipse((cx - r - 2 * SS, cy - r - 2 * SS, cx + r + 2 * SS, cy + r + 2 * SS), outline=(34, 22, 8, 255), width=SS)
    d.ellipse((cx - r + 3 * SS, cy - r + 3 * SS, cx + r - 3 * SS, cy + r - 3 * SS), outline=(34, 22, 8, 200), width=SS)
    star(d, cx, cy - r - SS, 6 * SS, (214, 176, 96, 255), (40, 26, 10, 255))

    canvas.alpha_composite(wreath)
    canvas.alpha_composite(disc)
    canvas.alpha_composite(ring)
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = canvas.getchannel('A').filter(ImageFilter.GaussianBlur(3 * SS))
    shadow.putalpha(sh.point(lambda v: v * 0.6))
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.alpha_composite(shadow.crop((0, 0, W - SS, H - 2 * SS)), (SS, 2 * SS))
    out.alpha_composite(canvas)
    return out.resize((FW, FH), Image.LANCZOS)

# ------------------------------------------------------------------ event pictures
def is_colour(im):
    hsv = im.resize((64, 64)).convert('HSV')
    sat = sum(hsv.getchannel('S').getdata()) / 4096
    return sat > 38

def event_picture(src, seed):
    im = cover(load(src), EW * 2, EH * 2, ybias=0.4)
    if is_colour(im):
        im = ImageEnhance.Color(im).enhance(0.85)
        im = ImageEnhance.Contrast(im).enhance(1.08)
        warm = Image.new('RGB', im.size, (255, 236, 200))
        im = Image.blend(im, ImageChops.multiply(im, warm), 0.35)
    else:
        im = duotone(im, (34, 24, 14), (238, 220, 186), contrast=1.15)
    # vignette
    v = Image.new('L', im.size, 0)
    ImageDraw.Draw(v).rectangle((im.width * 0.06, im.height * 0.06, im.width * 0.94, im.height * 0.94), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(im.width * 0.08))
    im = Image.composite(im, ImageEnhance.Brightness(im).enhance(0.45), v)
    # grain
    rng = random.Random(seed)
    noise = Image.effect_noise(im.size, 18).convert('RGB')
    im = Image.blend(im, ImageChops.overlay(im, noise), 0.12)
    im = im.resize((EW, EH), Image.LANCZOS)
    ImageDraw.Draw(im).rectangle((0, 0, EW - 1, EH - 1), outline=(22, 18, 12), width=2)
    return im

# Downloads numbered for an earlier draft of the Nuremberg events.
# raw photo number -> event it is used for (the photo list was drawn up before the
# Nuremberg events were renumbered); None = photo not used
EVENT_ALIAS = {'404': '402', '402': '403', '403': None, '407': '408', '408': '410'}

def commons(title):
    t = title if title.startswith('File:') else 'File:' + title
    return 'https://commons.wikimedia.org/wiki/' + t.replace(' ', '_')

def write_credits(done_f, done_e):
    """CREDITS.md from the source records the sourcing step wrote (<art>/focus_sources.json, event_sources.json)."""
    import json, html
    def J(p):
        try: return {d['id']: d for d in json.load(open(os.path.join(ART, p)))}
        except Exception: return {}
    full, ev = {**J('focus_sources.json'), **J('focus_sources_2.json')}, J('event_sources.json')
    rev = {v: k for k, v in EVENT_ALIAS.items() if v}
    def cell(x): return html.unescape(str(x or '')).replace('|', '/').replace('\n', ' ')
    def row(key, d):
        if not d: return f'| {key} | (source record missing) | |'
        return f"| {key} | [{cell(d.get('title') or 'source')}]({d['source_page_url']}) | {cell(d.get('license'))}; {cell(d.get('author_or_agency'))}. {cell(d.get('notes'))} |"
    out = ['# Image credits', '',
           'All focus icons and event pictures in `gfx/interface/goals/usar/` and `gfx/event_pictures/usar/` are',
           'derived from public-domain images (U.S. government works, FSA/OWI photographs, and other public-domain',
           'files on Wikimedia Commons, most of them copies of Library of Congress and NARA holdings). They were',
           'cropped, tinted and framed by `tools/make_art.py`. Each source page states its public-domain rationale.', '',
           '## Focus icons', '', '| Focus | Source | License, author, notes |', '|---|---|---|']
    out += [row(f, full.get(f)) for f in sorted(done_f)]
    out += ['', '## Event pictures', '', '| Event | Source | License, author, notes |', '|---|---|---|']
    out += [row(f'usar.{n}', ev.get(f'usar.{rev.get(n, n)}')) for n in sorted(done_e, key=int)]
    open(f'{MOD}/CREDITS.md', 'w').write('\n'.join(out) + '\n')
    return sum('(source record missing)' in l for l in out)

# ------------------------------------------------------------------ main

def shine_gfx(names):
    def anim(path, rot):
        return (f'\t\tanimation = {{\n\t\t\tanimationmaskfile = "{path}"\n'
                f'\t\t\tanimationtexturefile = "gfx/interface/goals/shine_overlay.dds"\n'
                f'\t\t\tanimationrotation = {rot}\n\t\t\tanimationlooping = no\n\t\t\tanimationtime = 0.75\n'
                f'\t\t\tanimationdelay = 0\n\t\t\tanimationblendmode = "add"\n\t\t\tanimationtype = "scrolling"\n'
                f'\t\t\tanimationrotationoffset = {{ x = 0.0 y = 0.0 }}\n\t\t\tanimationtexturescale = {{ x = 1.0 y = 1.0 }}\n\t\t}}\n')
    out = ['spriteTypes = {']
    for f in names:
        path = f'gfx/interface/goals/usar/{f}.png'
        out.append(f'\tSpriteType = {{\n\t\tname = "GFX_focus_{f}_shine"\n\t\ttexturefile = "{path}"\n'
                   f'\t\teffectFile = "gfx/FX/buttonstate.lua"\n' + anim(path, '-90.0') + anim(path, '90.0') +
                   '\t\tlegacy_lazy_load = no\n\t}')
    out.append('}')
    return '\n'.join(out) + '\n'

def main():
    focus_text = open(FOCUS_FILE).read()
    fx = focus_positions(focus_text)   # focus id -> grid (x, y)
    out_g = f'{MOD}/gfx/interface/goals/usar'; out_e = f'{MOD}/gfx/event_pictures/usar'
    os.makedirs(out_g, exist_ok=True); os.makedirs(out_e, exist_ok=True)

    done_f, skipped = [], []
    for p in sorted(glob.glob(f'{ART}/raw_focus/*') + glob.glob(f'{ART}/raw_focus_2/*')):   # second batch: military and postwar
        fid = os.path.splitext(os.path.basename(p))[0]
        if fid not in fx: skipped.append(fid); continue
        try: focus_icon(p, fx[fid]).save(f'{out_g}/{fid}.png')
        except Exception as e: print('focus fail', fid, e); continue
        done_f.append(fid)

    events_text = {f: open(f, encoding='utf-8-sig').read() for f in glob.glob(f'{MOD}/events/*.txt')}
    all_ev = set(re.findall(r'id = (usar\.\d+)', ''.join(events_text.values())))
    done_e = []
    for p in sorted(glob.glob(f'{ART}/raw_events/*')):
        m = re.match(r'usar_(\d+)$', os.path.splitext(os.path.basename(p))[0])
        n = EVENT_ALIAS.get(m.group(1), m.group(1)) if m else None
        if not m or n is None or f'usar.{n}' not in all_ev: skipped.append(os.path.basename(p)); continue
        try: event_picture(p, int(n)).save(f'{out_e}/usar_{n}.png')
        except Exception as e: print('event fail', p, e); continue
        done_e.append(n)

    gfx = ['spriteTypes = {'] + [f'\tspriteType = {{ name = "GFX_focus_{f}" texturefile = "gfx/interface/goals/usar/{f}.png" }}' for f in done_f] + ['}']
    open(f'{MOD}/interface/usar_goals.gfx', 'w').write('\n'.join(gfx) + '\n')
    # A focus that can be started is drawn with <icon>_shine (vanilla goals_shine.gfx). Without it the game
    # shows a "?" medallion on every available focus.
    open(f'{MOD}/interface/usar_goals_shine.gfx', 'w').write(shine_gfx(done_f))
    gfx = ['spriteTypes = {'] + [f'\tspriteType = {{ name = "GFX_report_event_usar_{n}" texturefile = "gfx/event_pictures/usar/usar_{n}.png" }}' for n in done_e] + ['}']
    open(f'{MOD}/interface/usar_eventpictures.gfx', 'w').write('\n'.join(gfx) + '\n')

    # point focuses and events at the new art
    for fid in done_f:
        focus_text = re.sub(rf'(\t\tid = {fid}\n\t\ticon = )\S+', rf'\1GFX_focus_{fid}', focus_text)
    open(FOCUS_FILE, 'w').write(focus_text)
    for f, t in events_text.items():
        for n in done_e:
            t = re.sub(rf'(\tid = usar\.{n}\n(?:\t[^\n]*\n)*?\tpicture = )\S+', rf'\1GFX_report_event_usar_{n}', t, count=1)
        open(f, 'w', encoding='utf-8-sig').write(t)
    print('credits missing:', write_credits(done_f, done_e))
    print(f'focus icons {len(done_f)}, event pictures {len(done_e)}, skipped {len(skipped)}: {skipped[:20]}')

if __name__ == '__main__':
    main()

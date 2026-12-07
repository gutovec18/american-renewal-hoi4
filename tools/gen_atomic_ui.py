"""American Renewal - the Manhattan Project panel in the decisions tab.

A decision category, "The Manhattan Project", appears once the Manhattan
Project focus is started. It holds the Hiroshima / Nagasaki / surrender
decisions (tools/gen_atomic.py) and a scripted GUI panel drawn in the game's
own style: its art is composited from the vanilla decision-view textures
(category header, decision panels, the teal decision progress bar, portrait
frames, the government-in-exile sockets) and real photographs of the project,
toned like the vanilla decision-category pictures.

    header      metal title strip, a wide Trinity photo with the current phase
    three sites Oak Ridge (U-235), Los Alamos (the bomb designs), Hanford (Pu-239):
                photo, progress bar, status line with days left
    two bombs   Little Boy and Fat Man, photographed; the photo shows the state:
                dark (not started), grey (awaiting material), gold frame (ready),
                red-toned (used)
    milestones  14 sockets, lit as the program advances (tooltips name each step)

The category also gets a vanilla-style picture (shown when it is opened) and a
medallion icon.

Progress is kept in variables by a daily tick (on_daily_USA -> USAR_atomic_tick).

Writes:
  common/decisions/categories/usar_atomic_categories.txt
  common/scripted_guis/usar_atomic_scripted_gui.txt
  common/scripted_effects/usar_atomic_effects.txt
  common/scripted_localisation/usar_atomic_scripted_loc.txt
  common/on_actions/usar_atomic_on_actions.txt
  interface/usar_atomic_ui.gui, interface/usar_atomic_ui.gfx
  gfx/interface/usar/atomic_*.png
  localisation/english/usar_atomic_ui_l_english.yml

The photographs are downloads (untrusted data, only decoded by Pillow), so run
with -I, from the session root:
    python3 -I tools/gen_atomic_ui.py <art dir>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.expanduser('~/Library/Python/3.9/lib/python/site-packages'))
from gen_atomic import U235_DAYS, PU_DAYS
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageEnhance, ImageChops

MOD = 'usa_rework'
ART = f'{MOD}/gfx/interface/usar'
GAME = os.path.expanduser('~/Library/Application Support/Steam/steamapps/common/Hearts of Iron IV')
W = 500
HEAD_H = 46                          # metal title strip
HERO = (6, 50, 488, 92)              # x, y, w, h of the Trinity photo
CARD_Y, CARD_W, CARD_H = 150, 160, 166
PHOTO_W, PHOTO_H = 148, 80
BAR_W, BAR_H = 148, 16
CARDS = [   # key, x, photo, centering, bar variable
    ('oak', 6, 'raw_focus_2/USAR_oak_ridge.jpg', (0.5, 0.45), 'USAR_u235_frame'),
    ('lab', 170, 'raw_focus_2/USAR_los_alamos.jpg', (0.5, 0.30), 'USAR_la_frame'),
    ('han', 334, 'raw_focus_2/USAR_hanford.jpg', (0.5, 0.40), 'USAR_pu_frame'),
]
BOMB_Y, BOMB_W, BOMB_H = 322, 241, 84
BOMB_PH = (116, 72)
BOMBS = [   # key, x, photo, crop box (fractions), centering, focus for the tooltip
    ('lb', 6, 'raw_focus_2/USAR_little_boy.jpg', (0.0, 0.07, 1.0, 0.90), (0.62, 0.55), 'USAR_little_boy'),
    ('fm', 253, 'raw_focus_2/USAR_fat_man.jpg', (0.0, 0.25, 0.75, 0.95), (0.45, 0.5), 'USAR_fat_man'),
]
MILESTONES = [   # (tooltip loc key, trigger)
    ('USAR_manhattan_project', 'has_completed_focus = USAR_manhattan_project'),
    ('USAR_oak_ridge', 'has_completed_focus = USAR_oak_ridge'),
    ('USAR_los_alamos', 'has_completed_focus = USAR_los_alamos'),
    ('USAR_hanford', 'has_completed_focus = USAR_hanford'),
    ('USAR_little_boy', 'has_completed_focus = USAR_little_boy'),
    ('USAR_fat_man', 'has_completed_focus = USAR_fat_man'),
    ('USAR_trinity', 'has_completed_focus = USAR_trinity'),
    ('USAR_silverplate', 'has_completed_focus = USAR_silverplate'),
    ('USAR_project_alberta', 'has_completed_focus = USAR_project_alberta'),
    ('USAR_interim_committee', 'has_completed_focus = USAR_interim_committee'),
    ('USAR_the_decision', 'has_completed_focus = USAR_the_decision'),
    ('USAR_pac_hiroshima', 'has_country_flag = USAR_hiroshima'),
    ('USAR_pac_nagasaki', 'has_country_flag = USAR_nagasaki'),
    ('usar.805.t', 'has_country_flag = USAR_japan_surrendered'),
]
MS_Y, MS_H = 412, 34                 # milestone strip
SOCKET = 22
H = MS_Y + MS_H + 2
def ms_x(i): return round(100 + i * (W - 100 - 30) / (len(MILESTONES) - 1))   # socket centre

# ------------------------------------------------------------------ vanilla textures
def van(path):
    return Image.open(f'{GAME}/gfx/interface/{path}').convert('RGBA')

def nine(im, size, b):
    """Stretch a texture to size keeping its borders (l, t, r, b) unscaled."""
    w, h = im.size; W_, H_ = size; l, t, r, bt = b
    out = Image.new('RGBA', size, (0, 0, 0, 0))
    xs = [(0, l, 0, l), (l, w - r, l, W_ - r), (w - r, w, W_ - r, W_)]
    ys = [(0, t, 0, t), (t, h - bt, t, H_ - bt), (h - bt, h, H_ - bt, H_)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if sx1 > sx0 and sy1 > sy0 and dx1 > dx0 and dy1 > dy0:
                out.alpha_composite(im.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.LANCZOS), (dx0, dy0))
    return out

def panel(size):        # the dark decision panel with its corner frame, on a dark fill so text reads
    w, h = size; out = Image.new('RGBA', size, (0, 0, 0, 0))
    ImageDraw.Draw(out).rectangle([2, 2, w - 3, h - 3], fill=(13, 15, 16, 236))
    tex = nine(van('decisionview/decision_description_bg.dds'), size, (14, 14, 14, 14))
    out.alpha_composite(ImageEnhance.Brightness(tex).enhance(0.55))
    return out

def photo_frame(size, gold=False):   # metal portrait frame, hollow
    if gold:
        return nine(van('unitcontrol/group_leader_portrait_frame.dds').crop((0, 0, 76, 92)), size, (7, 7, 7, 7))
    return nine(van('unitcontrol/unit_leader_portrait_frame.dds').crop((0, 0, 71, 101)), size, (7, 7, 7, 7))

# ------------------------------------------------------------------ photographs
DARK, MID, LIGHT = (20, 18, 15), (118, 106, 88), (228, 220, 200)   # vanilla category-picture tones

def tone(im, size, centering=(0.5, 0.5), box=None, vignette=0.55):
    """A photograph toned like the vanilla decision pictures: warm grey, soft vignette."""
    im = im.convert('RGB')
    if box:
        w, h = im.size; im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    im = ImageOps.fit(im, size, Image.LANCZOS, centering=centering)
    g = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=1)
    g = ImageEnhance.Contrast(g).enhance(1.08)
    out = ImageOps.colorize(g, DARK, LIGHT, MID).convert('RGBA')
    if vignette:
        w, h = size; m = Image.new('L', (w * 2, h * 2), 0)
        ImageDraw.Draw(m).ellipse([-w * 0.35, -h * 0.5, w * 2.35, h * 2.5], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(min(w, h) * 0.35)).resize(size)
        dark = Image.new('RGBA', size, (8, 7, 6, 255))
        out = Image.composite(out, Image.blend(out, dark, vignette), m)
    return out

def framed(img, gold=False, pad=4):
    w, h = img.size
    out = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    out.alpha_composite(img, (pad, pad))
    out.alpha_composite(photo_frame(out.size, gold))
    return out

# ------------------------------------------------------------------ art
def bar_frame(fill):
    """The decision progress bar: dark track, the teal 'good' fill, a metal frame."""
    out = Image.new('RGBA', (BAR_W, BAR_H), (0, 0, 0, 0))
    inner = (BAR_W - 6, BAR_H - 6)
    track = van('decisionview/decision_progress_bg.dds').crop((0, 8, 503, 32)).resize(inner, Image.LANCZOS)
    out.alpha_composite(track, (3, 3))
    n = round(inner[0] * fill)
    if n:
        good = van('decisionview/decision_progress_good.dds').crop((0, 8, 503, 32)).resize(inner, Image.LANCZOS)
        good = ImageEnhance.Brightness(good).enhance(1.25)
        out.alpha_composite(good.crop((0, 0, n, inner[1])), (3, 3))
        tip = Image.new('RGBA', (1, inner[1]), (200, 245, 235, 150)); out.alpha_composite(tip, (2 + n, 3))
    out.alpha_composite(nine(van('production_progressbar_frame2.dds'), (BAR_W, BAR_H), (7, 7, 7, 7)))
    return out

def bars(frames=21):
    im = Image.new('RGBA', (BAR_W * frames, BAR_H), (0, 0, 0, 0))
    for f in range(frames):
        im.alpha_composite(bar_frame(f / (frames - 1)), (BAR_W * f, 0))
    return im

def bomb_states(raw, box, centering):
    """1 not started, 2 awaiting material, 3 ready, 4 used."""
    base = tone(raw, BOMB_PH, centering, box, vignette=0.45)
    dim = ImageEnhance.Brightness(ImageOps.grayscale(base).convert('RGBA')).enhance(0.38)
    grey = ImageEnhance.Brightness(ImageOps.colorize(ImageOps.grayscale(base), (14, 16, 18), (196, 200, 204)).convert('RGBA')).enhance(0.9)
    ready = ImageEnhance.Brightness(base).enhance(1.08)
    used = ImageOps.colorize(ImageOps.grayscale(base), (22, 8, 6), (226, 150, 120), (128, 52, 40)).convert('RGBA')
    states = [framed(dim), framed(grey), framed(ready, gold=True), framed(used)]
    fw, fh = states[0].size
    im = Image.new('RGBA', (fw * 4, fh), (0, 0, 0, 0))
    for i, s in enumerate(states): im.alpha_composite(s, (fw * i, 0))
    return im

def socket():
    return van('government_in_exile/government_in_exile_progressbar_bg.dds').crop((14, 1, 42, 29)).resize((SOCKET, SOCKET), Image.LANCZOS)

def lit_socket():
    s = SOCKET * 2; im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    glow = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([s * 0.2, s * 0.2, s * 0.8, s * 0.8], fill=(110, 220, 200, 170))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(5)))
    o = (s - SOCKET) // 2
    im.alpha_composite(socket(), (o, o))
    lamp = Image.new('RGBA', (s, s), (0, 0, 0, 0)); c = s / 2; r = SOCKET * 0.27
    d = ImageDraw.Draw(lamp)
    d.ellipse([c - r, c - r, c + r, c + r], fill=(80, 190, 170, 255), outline=(30, 80, 72, 255))
    d.ellipse([c - r * 0.5, c - r * 0.7, c + r * 0.2, c - r * 0.05], fill=(215, 255, 245, 230))
    im.alpha_composite(lamp)
    return im

def background(art):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # body: the generic dark overlay panel the game uses behind decision lists
    im.alpha_composite(nine(van('tiles/tiled_generic_overlay_bg1_small.dds'), (W, H - 4), (30, 30, 30, 30)), (0, 4))
    # title strip
    im.alpha_composite(nine(van('decisionview/category_header_bg.dds'), (W, HEAD_H + 6), (60, 10, 60, 10)), (0, 0))
    # hero photo: Trinity, 16 July 1945
    x, y, w, h = HERO
    hero = Image.new('RGBA', (w, h), (8, 8, 7, 255))
    fire = tone(Image.open(f'{art}/raw_focus_2/USAR_trinity.jpg'), (300, h), (0.5, 0.5), (0.08, 0.36, 0.92, 0.72), vignette=0.15)
    fire = ImageEnhance.Brightness(fire).enhance(1.12)
    fade = Image.new('L', fire.size, 255); fd = ImageDraw.Draw(fade)
    for i in range(140): fd.line([(i, 0), (i, h)], fill=int(255 * (i / 140) ** 1.4))
    hero.paste(fire, (w - 300, 0), fade)
    im.alpha_composite(framed(hero), (x - 4, y - 4))
    # site cards
    for key, cx, raw, cen, _ in CARDS:
        im.alpha_composite(panel((CARD_W, CARD_H)), (cx, CARD_Y))
        im.alpha_composite(framed(tone(Image.open(f'{art}/{raw}'), (PHOTO_W, PHOTO_H), cen)), (cx + 2, CARD_Y + 2))
    # bomb cards
    for key, bx, *_ in BOMBS:
        im.alpha_composite(panel((BOMB_W, BOMB_H)), (bx, BOMB_Y))
    # milestone strip
    im.alpha_composite(nine(van('header_bg.dds'), (W - 8, MS_H), (20, 8, 20, 8)), (4, MS_Y))
    for i in range(len(MILESTONES)):
        im.alpha_composite(socket(), (ms_x(i) - SOCKET // 2, MS_Y + MS_H // 2 - SOCKET // 2))
    return im

def category_picture(art):
    """114x101, like the vanilla decision_cat_picture_* art."""
    pic = tone(Image.open(f'{art}/raw_events/usar_800.jpg'), (108, 95), (0.5, 0.35), vignette=0.5)
    out = Image.new('RGBA', (114, 101), (0, 0, 0, 0))
    m = Image.new('L', (108, 95), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 107, 94], 6, fill=255)
    out.paste(pic, (3, 3), m)
    ImageDraw.Draw(out).rounded_rectangle([2, 2, 111, 98], 7, outline=(40, 36, 30, 255), width=2)
    return out

def category_icon(art):
    """50x40 medallion: the vanilla category ring with the Trinity cloud in it."""
    icon = Image.open(f'{GAME}/gfx/interface/decisions/decision_category_generic_industry.dds').convert('RGBA')
    c, r = (26, 18), 13
    pic = tone(Image.open(f'{art}/raw_events/usar_800.jpg'), (2 * r, 2 * r), (0.5, 0.3), vignette=0.2)
    pic = ImageEnhance.Brightness(pic).enhance(1.15)
    m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    icon.paste(pic, (c[0] - r, c[1] - r), m)
    return icon

def font(size, bold=True):
    for n in (('Arial Narrow Bold.ttf' if bold else 'Arial Narrow.ttf'), 'Arial Bold.ttf'):
        try: return ImageFont.truetype(f'/System/Library/Fonts/Supplemental/{n}', size)
        except OSError: pass
    return ImageFont.load_default()

# ------------------------------------------------------------------ script
def gui():
    T = lambda name, x, y, text, fnt='hoi_16mbs', w=150, fmt='left', hgt=20: (
        f'\t\tinstantTextBoxType = {{ name = "{name}" position = {{ x = {x} y = {y} }} font = "{fnt}" text = "{text}" '
        f'maxWidth = {w} maxHeight = {hgt} format = {fmt} fixedsize = yes alwaystransparent = yes }}')
    I = lambda name, x, y, sprite, tip=None: (
        f'\t\ticonType = {{ name = "{name}" position = {{ x = {x} y = {y} }} spriteType = "{sprite}"' + (f' pdx_tooltip = "{tip}"' if tip else '') + ' }')
    hx, hy, hw, hh = HERO
    out = ['# GENERATED by tools/gen_atomic_ui.py', 'guiTypes = {', '\tcontainerWindowType = {',
           '\t\tname = "usar_atomic_ui_window"', '\t\tposition = { x = 0 y = 0 }', f'\t\tsize = {{ width = {W} height = {H + 4} }}',
           '\t\tclipping = no',
           I('panel_bg', 0, 0, 'GFX_usar_atomic_bg'),
           T('title', 18, 12, 'USAR_atomic_ui_title', 'hoi_24header', 330, hgt=30),
           T('subtitle', hx + 10, hy + 8, 'USAR_atomic_ui_subtitle', 'hoi_16mbs', 260),
           T('phase', hx + 10, hy + hh - 30, 'USAR_atomic_ui_phase', 'hoi_18mbs', 300, hgt=22)]
    for key, x, raw, cen, _ in CARDS:
        out += [T(f'{key}_title', x, CARD_Y + 92, f'USAR_atomic_ui_{key}_title', 'hoi_18mbs', CARD_W, 'center', 22),
                T(f'{key}_sub', x, CARD_Y + 110, f'USAR_atomic_ui_{key}_sub', 'hoi_16mbs', CARD_W, 'center'),
                I(f'{key}_bar', x + 6, CARD_Y + 128, f'GFX_usar_atomic_bar'),
                T(f'{key}_status', x + 2, CARD_Y + 145, f'USAR_atomic_ui_{key}_status', 'hoi_16mbs', CARD_W - 4, 'center')]
    for k, x, raw, box, cen, focus in BOMBS:
        tx = x + BOMB_PH[0] + 16
        out += [I(f'{k}_bomb', x + 2, BOMB_Y + 2, f'GFX_usar_atomic_{k}', f'{focus}_desc'),
                T(f'{k}_name', tx, BOMB_Y + 10, f'USAR_atomic_ui_{k}_name', 'hoi_18mbs', BOMB_W - tx + x - 6, hgt=22),
                T(f'{k}_type', tx, BOMB_Y + 32, f'USAR_atomic_ui_{k}_type', 'hoi_16mbs', BOMB_W - tx + x - 6),
                T(f'{k}_status', tx, BOMB_Y + 54, f'USAR_atomic_ui_{k}_status', 'hoi_16mbs', BOMB_W - tx + x - 6)]
    out.append(T('ms_label', 14, MS_Y + 9, 'USAR_atomic_ui_milestones', 'hoi_16mbs', 80))
    cy = MS_Y + MS_H // 2
    for i, (tip, _) in enumerate(MILESTONES):
        out += [I(f'ms_{i}', ms_x(i) - SOCKET // 2, cy - SOCKET // 2, 'GFX_usar_atomic_ms_hit', tip),
                I(f'ms_{i}_lit', ms_x(i) - SOCKET, cy - SOCKET, 'GFX_usar_atomic_ms_lit', tip)]
    out += ['\t}', '}']
    return '\n'.join(out) + '\n'

GFX = '''# GENERATED by tools/gen_atomic_ui.py
spriteTypes = {
	spriteType = { name = "GFX_usar_atomic_bg" texturefile = "gfx/interface/usar/atomic_bg.png" }
	spriteType = { name = "GFX_usar_atomic_bar" texturefile = "gfx/interface/usar/atomic_bar.png" noOfFrames = 21 }
	spriteType = { name = "GFX_usar_atomic_lb" texturefile = "gfx/interface/usar/atomic_little_boy.png" noOfFrames = 4 }
	spriteType = { name = "GFX_usar_atomic_fm" texturefile = "gfx/interface/usar/atomic_fat_man.png" noOfFrames = 4 }
	spriteType = { name = "GFX_usar_atomic_ms_lit" texturefile = "gfx/interface/usar/atomic_marker.png" }
	spriteType = { name = "GFX_usar_atomic_ms_hit" texturefile = "gfx/interface/usar/atomic_marker_hit.png" }
	spriteType = { name = "GFX_decision_category_USAR_atomic" texturefile = "gfx/interface/usar/atomic_category.png" }
	spriteType = { name = "GFX_decision_cat_picture_USAR_atomic" texturefile = "gfx/interface/usar/atomic_category_picture.png" }
}
'''

def scripted_gui():
    props = '\n'.join(f'\t\t\t{k}_bar = {{ frame = {v} }}' for k, *_, v in CARDS)
    props += '\n\t\t\tlb_bomb = { frame = USAR_lb_state }\n\t\t\tfm_bomb = { frame = USAR_fm_state }'
    trig = '\n'.join(f'\t\t\tms_{i}_lit_visible = {{ {t} }}' for i, (_, t) in enumerate(MILESTONES))
    return f'''# GENERATED by tools/gen_atomic_ui.py
scripted_gui = {{
	USAR_atomic_ui = {{
		context_type = decision_category
		window_name = "usar_atomic_ui_window"
		properties = {{
{props}
		}}
		triggers = {{
{trig}
		}}
	}}
}}
'''

def pct(var, days_var, total, frame, left):
    return f'''	set_variable = {{ {var} = {days_var} }}
	multiply_variable = {{ {var} = 100 }}
	divide_variable = {{ {var} = {total} }}
	clamp_variable = {{ var = {var} min = 0 max = 100 }}
	round_variable = {var}
	set_variable = {{ {left} = {total} }}
	subtract_from_variable = {{ {left} = {days_var} }}
	clamp_variable = {{ var = {left} min = 0 max = {total} }}
	set_variable = {{ {frame} = {var} }}
	divide_variable = {{ {frame} = 5 }}
	round_variable = {frame}
	add_to_variable = {{ {frame} = 1 }}
'''

EFFECTS = f'''# GENERATED by tools/gen_atomic_ui.py
# Daily, for the USA (common/on_actions/usar_atomic_on_actions.txt): progress for the Manhattan Project panel.
USAR_atomic_tick = {{
	if = {{
		limit = {{
			OR = {{
				has_completed_focus = USAR_manhattan_project
				focus_progress = {{ focus = USAR_manhattan_project progress > 0 }}
			}}
			NOT = {{ has_country_flag = USAR_japan_surrendered }}
		}}
		if = {{ limit = {{ has_country_flag = USAR_oak_ridge_running }} add_to_variable = {{ USAR_u235_days = 1 }} }}
		if = {{ limit = {{ has_country_flag = USAR_hanford_running }} add_to_variable = {{ USAR_pu_days = 1 }} }}
{pct('USAR_u235_pct', 'USAR_u235_days', U235_DAYS, 'USAR_u235_frame', 'USAR_u235_left')}
{pct('USAR_pu_pct', 'USAR_pu_days', PU_DAYS, 'USAR_pu_frame', 'USAR_pu_left')}
		set_variable = {{ USAR_la_pct = 0 }}
''' + ''.join(f'\t\tif = {{ limit = {{ has_completed_focus = {f} }} add_to_variable = {{ USAR_la_pct = 20 }} }}\n'
              for f in ('USAR_los_alamos', 'USAR_little_boy', 'USAR_fat_man', 'USAR_trinity', 'USAR_the_decision')) + '''		set_variable = { USAR_la_frame = USAR_la_pct }
		divide_variable = { USAR_la_frame = 5 }
		add_to_variable = { USAR_la_frame = 1 }
		set_variable = { USAR_lb_state = 1 }
		if = { limit = { has_country_flag = USAR_oak_ridge_running } set_variable = { USAR_lb_state = 2 } }
		if = { limit = { has_country_flag = USAR_little_boy } set_variable = { USAR_lb_state = 3 } }
		if = { limit = { has_country_flag = USAR_hiroshima } set_variable = { USAR_lb_state = 4 } }
		set_variable = { USAR_fm_state = 1 }
		if = { limit = { has_country_flag = USAR_hanford_running } set_variable = { USAR_fm_state = 2 } }
		if = { limit = { has_country_flag = USAR_fat_man } set_variable = { USAR_fm_state = 3 } }
		if = { limit = { has_country_flag = USAR_nagasaki } set_variable = { USAR_fm_state = 4 } }
	}
}
'''

ON_ACTIONS = '''# GENERATED by tools/gen_atomic_ui.py
on_actions = {
	on_daily_USA = {
		effect = { USAR_atomic_tick = yes }
	}
}
'''

def defined(name, cases):
    body = ''.join(f'\ttext = {{\n\t\ttrigger = {{ {t} }}\n\t\tlocalization_key = {k}\n\t}}\n' for t, k in cases if t)
    default = next(k for t, k in cases if not t)
    return f'defined_text = {{\n\tname = {name}\n{body}\ttext = {{ localization_key = {default} }}\n}}\n'

SCRIPTED_LOC = '# GENERATED by tools/gen_atomic_ui.py\n' + ''.join([
    defined('GetUSARAtomicPhase', [
        ('has_country_flag = USAR_japan_surrendered', 'USAR_atomic_phase_surrender'),
        ('has_country_flag = USAR_nagasaki', 'USAR_atomic_phase_nagasaki'),
        ('has_country_flag = USAR_hiroshima', 'USAR_atomic_phase_hiroshima'),
        ('has_completed_focus = USAR_the_decision', 'USAR_atomic_phase_decision'),
        ('has_completed_focus = USAR_trinity', 'USAR_atomic_phase_trinity'),
        ('OR = { has_country_flag = USAR_oak_ridge_running has_country_flag = USAR_hanford_running }', 'USAR_atomic_phase_material'),
        ('has_completed_focus = USAR_manhattan_project', 'USAR_atomic_phase_plants'),
        (None, 'USAR_atomic_phase_start')]),
    defined('GetUSARAtomicOak', [
        ('NOT = { has_country_flag = USAR_oak_ridge_running }', 'USAR_atomic_oak_none'),
        ('check_variable = { USAR_u235_pct > 99 }', 'USAR_atomic_oak_done'),
        (None, 'USAR_atomic_oak_running')]),
    defined('GetUSARAtomicHan', [
        ('NOT = { has_country_flag = USAR_hanford_running }', 'USAR_atomic_han_none'),
        ('check_variable = { USAR_pu_pct > 99 }', 'USAR_atomic_han_done'),
        (None, 'USAR_atomic_han_running')]),
    defined('GetUSARAtomicLab', [
        ('NOT = { has_completed_focus = USAR_los_alamos }', 'USAR_atomic_lab_none'),
        ('has_completed_focus = USAR_the_decision', 'USAR_atomic_lab_decision'),
        ('has_completed_focus = USAR_trinity', 'USAR_atomic_lab_trinity'),
        (None, 'USAR_atomic_lab_running')]),
    defined('GetUSARAtomicLB', [
        ('has_country_flag = USAR_hiroshima', 'USAR_atomic_lb_used'),
        ('has_country_flag = USAR_little_boy', 'USAR_atomic_bomb_ready'),
        ('has_country_flag = USAR_oak_ridge_running', 'USAR_atomic_lb_waiting'),
        (None, 'USAR_atomic_bomb_none')]),
    defined('GetUSARAtomicFM', [
        ('has_country_flag = USAR_nagasaki', 'USAR_atomic_fm_used'),
        ('has_country_flag = USAR_fat_man', 'USAR_atomic_bomb_ready'),
        ('has_country_flag = USAR_hanford_running', 'USAR_atomic_fm_waiting'),
        (None, 'USAR_atomic_bomb_none')]),
])

CATEGORY = '''# GENERATED by tools/gen_atomic_ui.py
USAR_atomic_category = {
	icon = USAR_atomic
	picture = GFX_decision_cat_picture_USAR_atomic
	allowed = { original_tag = USA }
	visible = {
		OR = {
			has_completed_focus = USAR_manhattan_project
			focus_progress = { focus = USAR_manhattan_project progress > 0 }
		}
	}
	visible_when_empty = yes
	scripted_gui = USAR_atomic_ui
	priority = 60
}
'''

LOC = {
    'USAR_atomic_category': 'The Manhattan Project',
    'USAR_atomic_category_desc': 'The Manhattan Engineer District: three secret cities, 130,000 people and two billion dollars, to build a weapon before the enemy does.',
    'USAR_atomic_ui_title': '§YTHE MANHATTAN PROJECT§!',
    'USAR_atomic_ui_subtitle': 'Manhattan Engineer District · S-1',
    'USAR_atomic_ui_phase': '[GetUSARAtomicPhase]',
    'USAR_atomic_phase_start': 'Phase: §Ythe project is being organized§!',
    'USAR_atomic_phase_plants': 'Phase: §Ybuilding the plants§!',
    'USAR_atomic_phase_material': 'Phase: §Yproducing fissile material§!',
    'USAR_atomic_phase_trinity': 'Phase: §Gthe bomb works§! - preparing for use',
    'USAR_atomic_phase_decision': 'Phase: §Ythe President has decided§!',
    'USAR_atomic_phase_hiroshima': 'Phase: §RHiroshima§!',
    'USAR_atomic_phase_nagasaki': 'Phase: §RHiroshima and Nagasaki§!',
    'USAR_atomic_phase_surrender': 'Phase: §GJapan has surrendered§!',
    'USAR_atomic_ui_oak_title': 'Oak Ridge',
    'USAR_atomic_ui_oak_sub': 'Uranium-235 · Tennessee',
    'USAR_atomic_ui_lab_title': 'Los Alamos',
    'USAR_atomic_ui_lab_sub': 'Bomb design · New Mexico',
    'USAR_atomic_ui_han_title': 'Hanford',
    'USAR_atomic_ui_han_sub': 'Plutonium · Washington',
    'USAR_atomic_ui_oak_status': '[GetUSARAtomicOak]',
    'USAR_atomic_ui_lab_status': '[GetUSARAtomicLab]',
    'USAR_atomic_ui_han_status': '[GetUSARAtomicHan]',
    'USAR_atomic_oak_none': '§gNot yet built§!',
    'USAR_atomic_oak_running': '§Y[?USAR_u235_pct|0]%§! · [?USAR_u235_left|0] days left',
    'USAR_atomic_oak_done': '§GU-235 for one bomb§!',
    'USAR_atomic_han_none': '§gNot yet built§!',
    'USAR_atomic_han_running': '§Y[?USAR_pu_pct|0]%§! · [?USAR_pu_left|0] days left',
    'USAR_atomic_han_done': '§GPlutonium for one bomb§!',
    'USAR_atomic_lab_none': '§gNot yet founded§!',
    'USAR_atomic_lab_running': 'Designing the bombs',
    'USAR_atomic_lab_trinity': '§GTrinity: it works§!',
    'USAR_atomic_lab_decision': '§GThe bombs are on Tinian§!',
    'USAR_atomic_ui_lb_name': 'Little Boy',
    'USAR_atomic_ui_lb_type': '§gGun-type · U-235§!',
    'USAR_atomic_ui_fm_type': '§gImplosion · Pu-239§!',
    'USAR_atomic_ui_milestones': 'Milestones',
    'USAR_atomic_ui_fm_name': 'Fat Man',
    'USAR_atomic_ui_lb_status': '[GetUSARAtomicLB]',
    'USAR_atomic_ui_fm_status': '[GetUSARAtomicFM]',
    'USAR_atomic_bomb_none': '§gNot started§!',
    'USAR_atomic_lb_waiting': 'Awaiting U-235',
    'USAR_atomic_fm_waiting': 'Awaiting plutonium',
    'USAR_atomic_bomb_ready': '§GReady§!',
    'USAR_atomic_lb_used': '§RHiroshima§!',
    'USAR_atomic_fm_used': '§RNagasaki§!',
}

def preview(bg):
    """The panel with sample state and the text drawn roughly as the game would, for checking the art."""
    pv = bg.copy(); d = ImageDraw.Draw(pv)
    YEL, WHT, GRN, GRY = (255, 210, 80), (232, 228, 214), (120, 220, 110), (150, 150, 150)
    hx, hy, hw, hh = HERO
    d.text((18, 13), 'THE MANHATTAN PROJECT', font=font(22), fill=YEL)
    d.text((hx + 10, hy + 8), 'Manhattan Engineer District · S-1', font=font(14, False), fill=WHT)
    d.text((hx + 10, hy + hh - 28), 'Phase: ', font=font(16), fill=WHT)
    d.text((hx + 10 + d.textlength('Phase: ', font=font(16)), hy + hh - 28), 'producing fissile material', font=font(16), fill=YEL)
    bar = Image.open(f'{ART}/atomic_bar.png')
    sample = {'oak': (13, '62% · 205 days left', WHT), 'lab': (9, 'Designing the bombs', WHT), 'han': (21, 'Plutonium for one bomb', GRN)}
    titles = {'oak': ('Oak Ridge', 'Uranium-235 · Tennessee'), 'lab': ('Los Alamos', 'Bomb design · New Mexico'), 'han': ('Hanford', 'Plutonium · Washington')}
    for key, x, *_ in CARDS:
        f, st, col = sample[key]
        d.text((x + CARD_W / 2, CARD_Y + 102), titles[key][0], font=font(17), fill=WHT, anchor='mm')
        d.text((x + CARD_W / 2, CARD_Y + 119), titles[key][1], font=font(13, False), fill=GRY, anchor='mm')
        pv.alpha_composite(bar.crop((BAR_W * (f - 1), 0, BAR_W * f, BAR_H)), (x + 6, CARD_Y + 128))
        d.text((x + CARD_W / 2, CARD_Y + 154), st, font=font(13), fill=col, anchor='mm')
    for (k, x, *_), state, name, typ, st, col in zip(BOMBS, (2, 3), ('Little Boy', 'Fat Man'), ('Gun-type · U-235', 'Implosion · Pu-239'),
                                                     ('Awaiting U-235', 'Ready'), (WHT, GRN)):
        sp = Image.open(f'{ART}/atomic_{"little_boy" if k == "lb" else "fat_man"}.png'); fw = sp.size[0] // 4
        pv.alpha_composite(sp.crop((fw * (state - 1), 0, fw * state, sp.size[1])), (x + 2, BOMB_Y + 2))
        tx = x + BOMB_PH[0] + 16
        d.text((tx, BOMB_Y + 10), name, font=font(17), fill=WHT)
        d.text((tx, BOMB_Y + 33), typ, font=font(13, False), fill=GRY)
        d.text((tx, BOMB_Y + 55), st, font=font(14), fill=col)
    d.text((14, MS_Y + 9), 'Milestones', font=font(14), fill=WHT)
    lit = Image.open(f'{ART}/atomic_marker.png')
    for i in range(7): pv.alpha_composite(lit, (ms_x(i) - SOCKET, MS_Y + MS_H // 2 - SOCKET))
    return pv

def main():
    if len(sys.argv) < 2:
        sys.exit('usage: python3 -I tools/gen_atomic_ui.py <art dir>')
    art = sys.argv[1]
    os.makedirs(ART, exist_ok=True)
    for old in ('atomic_bar_cyan.png', 'atomic_bar_amber.png'):
        if os.path.exists(f'{ART}/{old}'): os.remove(f'{ART}/{old}')
    bg = background(art); bg.save(f'{ART}/atomic_bg.png')
    bars().save(f'{ART}/atomic_bar.png')
    for k, x, raw, box, cen, focus in BOMBS:
        bomb_states(Image.open(f'{art}/{raw}'), box, cen).save(f'{ART}/atomic_{"little_boy" if k == "lb" else "fat_man"}.png')
    lit_socket().save(f'{ART}/atomic_marker.png')
    Image.new('RGBA', (SOCKET, SOCKET), (0, 0, 0, 1)).save(f'{ART}/atomic_marker_hit.png')   # invisible: carries the tooltip
    category_icon(art).save(f'{ART}/atomic_category.png')
    category_picture(art).save(f'{ART}/atomic_category_picture.png')
    W_ = lambda p, s, bom=False: (os.makedirs(os.path.dirname(f'{MOD}/{p}'), exist_ok=True),
                                  open(f'{MOD}/{p}', 'w', encoding='utf-8-sig' if bom else 'utf-8').write(s))
    W_('interface/usar_atomic_ui.gui', gui())
    W_('interface/usar_atomic_ui.gfx', GFX)
    W_('common/scripted_guis/usar_atomic_scripted_gui.txt', scripted_gui())
    W_('common/scripted_effects/usar_atomic_effects.txt', EFFECTS)
    W_('common/on_actions/usar_atomic_on_actions.txt', ON_ACTIONS)
    W_('common/scripted_localisation/usar_atomic_scripted_loc.txt', SCRIPTED_LOC)
    W_('common/decisions/categories/usar_atomic_categories.txt', CATEGORY)
    q = lambda s: s.replace('"', '\\"')
    W_('localisation/english/usar_atomic_ui_l_english.yml',
       'l_english:\n # GENERATED by tools/gen_atomic_ui.py\n' + ''.join(f' {k}:0 "{q(v)}"\n' for k, v in LOC.items()), bom=True)
    preview(bg).save('previews/atomic_panel_preview.png')
    print('atomic panel written')

if __name__ == '__main__':
    main()

"""American Renewal - focus tree layout: six framed sections with shortcut buttons.

The generators and the hand-written focuses use *design* columns: every branch
side by side in one long row (x 0-129, y 0-9). This module maps those onto six
sections, each drawn with a frame and a title banner, in three rows:

    Industry and Economy                 The New Deal | Industry | Science
    US Army | US Navy | USAF             Army, High Command, Armor | Navy | Air
    Intelligence | War and Politics      Intelligence | Politics, Foreign Policy, After the War

  place(x, y)       design coordinates -> grid coordinates (the generators call it)
  branch_at(x, y)   grid coordinates -> branch key (tools/make_art.py tints by it)

Run from the session root:  python3 tools/focus_layout.py
  - moves every focus to the current layout if the layout changed (the layout in
    force is recorded on the "# Layout:" line of the focus file)
  - rewrites the shortcut buttons (one per section), continuous_focus_position
    and the section frames: focus inlay windows (common/focus_inlay_windows,
    interface/usar_sections.gui/.gfx, gfx/interface/usar/section_*.png)
The frames are drawn with alwaystransparent backgrounds, so clicks pass through.
"""
import json, os, re

MOD = 'usa_rework'
FOCUS_FILE = f'{MOD}/common/national_focus/usa_rework_focus.txt'
LOC_FILE = f'{MOD}/localisation/english/usar_focus_shortcuts_l_english.yml'
MARK_RE = re.compile(r'^# Layout: .*\n', re.M)

# key, title, design columns (lo..hi), the left edge the branch's offsets count from
BRANCHES = [
    ('politics', 'Politics', 0, 7, 1),
    ('new_deal', 'The New Deal', 8, 17, 9),
    ('industry', 'Industry', 18, 37, 18),
    ('foreign', 'Foreign Policy', 38, 52, 40),
    ('army', 'The Army', 53, 62, 53),
    ('high_command', 'High Command', 63, 70, 63),
    ('armor', 'Armor', 71, 78, 72),
    ('air', 'Air Forces', 79, 89, 80),
    ('navy', 'The Navy', 90, 104, 91),
    ('science', 'Science', 105, 110, 105),
    ('intel', 'Intelligence', 111, 116, 111),
    ('postwar', 'After the War', 117, 140, 117),
]
WIDTH = {'politics': 5, 'new_deal': 7, 'industry': 19, 'foreign': 12, 'army': 9, 'high_command': 7,
         'armor': 5, 'air': 9, 'navy': 13, 'science': 5, 'intel': 5, 'postwar': 12}
DEPTH = {'politics': 8, 'new_deal': 6, 'industry': 9, 'foreign': 7, 'army': 8, 'high_command': 7,
         'armor': 7, 'air': 7, 'navy': 7, 'science': 9, 'intel': 4, 'postwar': 8}   # rows used (design y < depth)

SECTIONS = {   # key: (title, branches left to right)
    'industry_economy': ('Industry and Economy', ['new_deal', 'industry', 'science']),
    'us_army': ('US Army', ['army', 'high_command', 'armor']),
    'us_navy': ('US Navy', ['navy']),
    'usaf': ('USAF', ['air']),
    'intelligence': ('Intelligence', ['intel']),
    'war_politics': ('War and Politics', ['politics', 'foreign', 'postwar']),
}
ROWS = [   # sections left to right; first column (None = centered)
    (['industry_economy'], 9),          # the continuous focus panel sits to its left
    (['us_army', 'us_navy', 'usaf'], None),
    (['intelligence', 'war_politics'], None),
]
GAP = 2          # empty columns between branches in a section
SECTION_GAP = 2  # empty columns between sections
MARGIN = 1       # empty columns left of the widest row
# A row of sections: one empty header row (the banner sits there), then the focus rows.

# Pixels. A focus at grid (x, y) is drawn with its 165x128 item box at (x*96, y*130) + ORIGIN_PX.
X_PX, Y_PX = 96, 130
ORIGIN_PX = (0, 0)
# Measured in game (1.20): a focus at grid (x, y) has its icon centre at (x*96 + 134, y*130 + 69) on the
# inlay canvas, and its name plate reaches about 82 px either side and 72 px below that centre.
FRAME_PAD = (-12, 26, 256, 169)   # left, top, right, bottom: frame edges relative to x*96, y*130
BANNER_H = 44

def section_width(s):
    bs = SECTIONS[s][1]
    return sum(WIDTH[b] for b in bs) + GAP * (len(bs) - 1)

def _layout():
    total = max(sum(section_width(s) for s in ss) + SECTION_GAP * (len(ss) - 1) for ss, _ in ROWS)
    origin, boxes, y = {}, {}, 0
    for ss, first in ROWS:
        depth = max(DEPTH[b] for s in ss for b in SECTIONS[s][1])
        w = sum(section_width(s) for s in ss) + SECTION_GAP * (len(ss) - 1)
        x = MARGIN + (first if first is not None else (total - w) // 2)
        for s in ss:
            sd = max(DEPTH[b] for b in SECTIONS[s][1])
            boxes[s] = (x, y + 1, section_width(s), sd)       # grid box of the focus rows
            bx = x
            for b in SECTIONS[s][1]:
                origin[b] = (bx, y + 1); bx += WIDTH[b] + GAP
            x += section_width(s) + SECTION_GAP
        y += depth + 1
    return origin, boxes, total + MARGIN
ORIGIN, SECTION_BOX, TOTAL_WIDTH = _layout()

def design_branch(x):
    for key, _, lo, hi, _ in BRANCHES:
        if lo <= x <= hi: return key
    raise ValueError(f'design column {x} is in no branch')

def place(x, y):
    key = design_branch(x)
    left = next(b[4] for b in BRANCHES if b[0] == key)
    ox, oy = ORIGIN[key]
    return ox + x - left, oy + y

def _branch_at(x, y, origin, height=None):
    for key, (ox, oy) in origin.items():
        if ox <= x < ox + WIDTH[key] and oy <= y < oy + (height or DEPTH[key]):
            return key
    return None

def branch_at(x, y):
    """Grid coordinates -> branch key (None if outside every branch)."""
    return _branch_at(x, y, ORIGIN)

def unplace(x, y, origin):
    """Grid coordinates under an earlier layout -> design coordinates."""
    key = _branch_at(x, y, origin, 10 if origin is V1_ORIGIN else None)
    assert key, (x, y)
    left = next(b[4] for b in BRANCHES if b[0] == key)
    ox, oy = origin[key]
    return x - ox + left, y - oy

# the first grid layout (bands), in force before the layout was recorded in the file
V1_ORIGIN = {'politics': (2, 0), 'new_deal': (9, 0), 'industry': (18, 0), 'foreign': (0, 11), 'army': (14, 11),
             'high_command': (25, 11), 'armor': (34, 11), 'air': (0, 21), 'navy': (11, 21), 'science': (26, 21),
             'intel': (33, 21), 'postwar': (14, 30)}

def _blocks(text):
    for m in re.finditer(r'\n\tfocus = \{', text):
        i = m.end(); d = 1
        while d: d += (text[i] == '{') - (text[i] == '}'); i += 1
        yield m.start(), i

def relayout(text):
    m = MARK_RE.search(text)
    if not m:
        raise SystemExit('the focus file has no "# Layout:" line; it was never laid out')
    line = m.group(0)
    old = V1_ORIGIN if line.startswith('# Layout: grid') else {k: tuple(v) for k, v in json.loads(line.split('origins ', 1)[1]).items()}
    new_mark = '# Layout: sections (tools/focus_layout.py) origins ' + json.dumps({k: list(v) for k, v in ORIGIN.items()}, separators=(',', ':')) + '\n'
    if old == ORIGIN:
        return text.replace(line, new_mark), 0
    out, last, moved = [], 0, 0
    for s, e in _blocks(text):
        blk = text[s:e]
        x = int(re.search(r'\n\t\tx = (-?\d+)', blk).group(1)); y = int(re.search(r'\n\t\ty = (-?\d+)', blk).group(1))
        nx, ny = place(*unplace(x, y, old))
        blk = re.sub(r'\n\t\tx = -?\d+', f'\n\t\tx = {nx}', blk, count=1)
        blk = re.sub(r'\n\t\ty = -?\d+', f'\n\t\ty = {ny}', blk, count=1)
        out += [text[last:s], blk]; last = e; moved += 1
    text = ''.join(out) + text[last:]
    return text.replace(line, new_mark), moved

def focus_positions(text):
    out = {}
    for s, e in _blocks(text):
        blk = text[s:e]
        fid = re.search(r'\n\t\tid = (\w+)', blk).group(1)
        out[fid] = (int(re.search(r'\n\t\tx = (-?\d+)', blk).group(1)), int(re.search(r'\n\t\ty = (-?\d+)', blk).group(1)))
    return out

def section_px(s):
    """Pixel box (x, y, w, h) of a section's frame on the focus tree canvas."""
    gx, gy, w, d = SECTION_BOX[s]
    l, t, r, b = FRAME_PAD
    x0 = gx * X_PX + ORIGIN_PX[0] - l; y0 = gy * Y_PX + ORIGIN_PX[1] - t
    x1 = (gx + w - 1) * X_PX + ORIGIN_PX[0] + r; y1 = (gy + d - 1) * Y_PX + ORIGIN_PX[1] + b
    return x0, y0, x1 - x0, y1 - y0

# ------------------------------------------------------------------ frames
def make_art():
    from PIL import Image, ImageDraw
    os.makedirs(f'{MOD}/gfx/interface/usar', exist_ok=True)
    gold, dark, light = (201, 168, 92, 255), (16, 18, 22, 210), (238, 214, 150, 255)
    # frame: a 9-slice tile (corneredTileSpriteType), transparent inside
    S, B = 96, 32
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, S - 1, S - 1], fill=(8, 10, 14, 46), outline=dark, width=6)   # faint shade inside
    d.rectangle([2, 2, S - 3, S - 3], outline=gold, width=2)
    d.rectangle([7, 7, S - 8, S - 8], outline=(201, 168, 92, 150), width=1)
    for cx, cy in ((4, 4), (S - 5, 4), (4, S - 5), (S - 5, S - 5)):   # corner studs
        d.polygon([(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)], fill=light, outline=dark)
    im.save(f'{MOD}/gfx/interface/usar/section_frame.png')
    # banner: dark navy plate with a gold rule
    W, H = 96, BANNER_H
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], fill=(20, 30, 52, 240), outline=dark, width=2)
    d.rectangle([3, 3, W - 4, H - 4], outline=gold, width=2)
    d.line([(8, H - 9), (W - 9, H - 9)], fill=(201, 168, 92, 110), width=1)
    im.save(f'{MOD}/gfx/interface/usar/section_banner.png')
    gfx = f'''spriteTypes = {{
	# GENERATED by tools/focus_layout.py
	corneredTileSpriteType = {{
		name = "GFX_usar_section_frame"
		size = {{ x = 400 y = 400 }}
		textureFile = "gfx/interface/usar/section_frame.png"
		borderSize = {{ x = {B} y = {B} }}
		tilingCenter = yes
	}}
	corneredTileSpriteType = {{
		name = "GFX_usar_section_banner"
		size = {{ x = 300 y = {BANNER_H} }}
		textureFile = "gfx/interface/usar/section_banner.png"
		borderSize = {{ x = 16 y = 16 }}
		tilingCenter = yes
	}}
}}
'''
    open(f'{MOD}/interface/usar_sections.gfx', 'w').write(gfx)

def banner_width(title):
    return max(260, 17 * len(title) + 80)

def write_gui():
    out = ['# GENERATED by tools/focus_layout.py - one window per focus tree section', 'guiTypes = {']
    for s, (title, _) in SECTIONS.items():
        _, _, w, h = section_px(s)
        bw = banner_width(title)
        out.append(f'''	containerWindowType = {{
		name = "usar_section_{s}"
		orientation = upper_left
		position = {{ x = 0 y = 0 }}
		size = {{ width = {w} height = {h} }}
		clipping = no
		background = {{
			name = "frame"
			quadTextureSprite = "GFX_usar_section_frame"
			alwaystransparent = yes
		}}
		containerWindowType = {{
			name = "banner"
			position = {{ x = {(w - bw) // 2} y = {-BANNER_H // 2} }}
			size = {{ width = {bw} height = {BANNER_H} }}
			clipping = no
			background = {{
				name = "banner_bg"
				quadTextureSprite = "GFX_usar_section_banner"
				alwaystransparent = yes
			}}
			instantTextBoxType = {{
				name = "title"
				position = {{ x = 0 y = 8 }}
				font = "hoi_24header"
				text = "USAR_section_{s}"
				format = center
				maxWidth = {bw}
				maxHeight = 30
				alwaystransparent = yes
			}}
		}}
	}}''')
    out.append('}')
    open(f'{MOD}/interface/usar_sections.gui', 'w').write('\n'.join(out) + '\n')
    inl = ['# GENERATED by tools/focus_layout.py - the frames around the focus tree sections']
    for s in SECTIONS:
        inl.append(f'usar_section_{s}_inlay = {{\n\twindow_name = usar_section_{s}\n\tinternal = no\n\tvisible = {{ always = yes }}\n}}')
    os.makedirs(f'{MOD}/common/focus_inlay_windows', exist_ok=True)
    open(f'{MOD}/common/focus_inlay_windows/usar_sections.txt', 'w').write('\n'.join(inl) + '\n')

def main():
    text = open(FOCUS_FILE, encoding='utf-8-sig').read()
    text, moved = relayout(text)
    pos = focus_positions(text)
    # every focus must sit inside its section's box
    for fid, (x, y) in pos.items():
        b = branch_at(x, y)
        assert b, (fid, x, y)
        s = next(k for k, (_, bs) in SECTIONS.items() if b in bs)
        gx, gy, w, d = SECTION_BOX[s]
        assert gx <= x < gx + w and gy <= y < gy + d, (fid, x, y, s)
    # header comment
    grid = ['# Layout (tools/focus_layout.py), top to bottom:']
    for ss, _ in ROWS:
        grid.append(f'#   row {SECTION_BOX[ss[0]][1]:2}  ' + ' | '.join(SECTIONS[s][0] for s in ss))
    text = re.sub(r'# Columns \(x\):\n(?:#[^\n]*\n)*?#\n|# Layout \(tools/focus_layout\.py\)[^\n]*\n(?:#   row[^\n]*\n)+#\n',
                  '\n'.join(grid) + '\n#\n', text, count=1)
    # continuous focuses: left of Industry and Economy
    gy = SECTION_BOX['industry_economy'][1]
    text = re.sub(r'continuous_focus_position = \{[^}]*\}',
                  f'continuous_focus_position = {{ x = {ORIGIN_PX[0] + 20} y = {gy * Y_PX + ORIGIN_PX[1] - 40} }}', text, count=1)
    # shortcut buttons: one per section, on its top row nearest the middle
    shortcuts = []
    for s, (title, _) in SECTIONS.items():
        gx, gy, w, d = SECTION_BOX[s]
        mid = gx + (w - 1) / 2
        inside = [(y, abs(x - mid), f) for f, (x, y) in pos.items() if gx <= x < gx + w and gy <= y < gy + d]
        shortcuts.append((title, min(inside)[2]))
    text = re.sub(r'\n\t# >>> SHORTCUTS.*?\t# <<< SHORTCUTS\n', '\n', text, flags=re.S)
    text = re.sub(r'\n\t# >>> SECTIONS.*?\t# <<< SECTIONS\n', '\n', text, flags=re.S)
    sc = '\n\t# >>> SHORTCUTS (generated by tools/focus_layout.py)\n' + ''.join(
        f'\tshortcut = {{\n\t\tname = USAR_shortcut_{i}\n\t\ttarget = {t}\n\t\tscroll_wheel_factor = 0.75\n\t}}\n'
        for i, (_, t) in enumerate(shortcuts)) + '\t# <<< SHORTCUTS\n'
    sc += '\t# >>> SECTIONS (generated by tools/focus_layout.py)\n' + ''.join(
        f'\tinlay_window = {{\n\t\tid = usar_section_{s}_inlay\n\t\tposition = {{ x = {section_px(s)[0]} y = {section_px(s)[1]} }}\n\t}}\n'
        for s in SECTIONS) + '\t# <<< SECTIONS\n'
    m = re.search(r'\n\tcontinuous_focus_position = \{[^}]*\}\n', text)
    text = text[:m.end()] + sc + text[m.end():]
    open(FOCUS_FILE, 'w', encoding='utf-8').write(text)
    open(LOC_FILE, 'w', encoding='utf-8-sig').write('l_english:\n' + ''.join(
        f' USAR_shortcut_{i}:0 "{n}"\n' for i, (n, _) in enumerate(shortcuts)) + ''.join(
        f' USAR_section_{s}:0 "{t}"\n' for s, (t, _) in SECTIONS.items()))
    make_art(); write_gui()
    print(f'moved {moved} focuses; {len(SECTIONS)} sections, grid {TOTAL_WIDTH} columns wide; shortcuts: '
          + ', '.join(f'{n} -> {t}' for n, t in shortcuts))

if __name__ == '__main__':
    main()

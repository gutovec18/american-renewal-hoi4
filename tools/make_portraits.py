"""American Renewal - real photographs as U.S. character portraits.

  large  156x210  leader/general/admiral portrait: the photo cropped to head and
                  shoulders. Real colour photos keep their colour; black-and-white
                  ones get the same warm period tint as the event pictures.
  small  65x67    advisor icon in the vanilla layout: the photo in a dark frame,
                  slightly tilted, with a dossier sheet, on a transparent background.

Inputs (downloads; untrusted data, only decoded by Pillow):
  <art>/raw_portraits/<character id>.<ext>
  <art>/portrait_sources.json   {id: {file, crop: [x0,y0,x1,y1], genuine_color, source_url, license, author, ...}}

Where a portrait goes:
  - a vanilla character whose texture is its own (gfx/leaders/USA/Portrait_USA_<name>.dds,
    gfx/interface/ideas/idea_<name>.dds): a replacement .dds at the same path, so
    nothing in the scripts changes;
  - a character that uses a shared generic texture, or none: a new sprite
    (interface/usar_portraits.gfx) and the character points at it. Vanilla
    characters are repointed in a generated copy of common/characters/USA.txt,
    this mod's own characters in common/characters/usar_characters.txt.
Credits go to usa_rework/CREDITS_PORTRAITS.md.

Run from the session root:  python3 -I tools/make_portraits.py <art dir>
"""
import sys, os, re, glob, json, struct
sys.path.append(os.path.expanduser('~/Library/Python/3.9/lib/python/site-packages'))
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance

GAME = os.path.expanduser('~/Library/Application Support/Steam/steamapps/common/Hearts of Iron IV')
MOD = 'usa_rework'
VAN_CHARS = f'{GAME}/common/characters/USA.txt'
OWN_CHARS = f'{MOD}/common/characters/usar_characters.txt'
LARGE, SMALL = (156, 210), (65, 67)
SS = 4
HEADER = '# American Renewal: generated from the vanilla file by tools/make_portraits.py (portraits of characters with generic art point at real photographs)\n'

# ------------------------------------------------------------------ DDS (uncompressed 32-bit BGRA)
def save_dds(im, path):
    im = im.convert('RGBA'); w, h = im.size
    pf = struct.pack('<II4sIIIII', 32, 0x41, b'\0\0\0\0', 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    head = struct.pack('<4sIIIIIII', b'DDS ', 124, 0x100F, h, w, w * 4, 0, 0) + b'\0' * 44 + pf + struct.pack('<IIIII', 0x1000, 0, 0, 0, 0)
    r, g, b, a = im.split()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(head + Image.merge('RGBA', (b, g, r, a)).tobytes())

# ------------------------------------------------------------------ image treatment
def load(path, crop):
    im = Image.open(path); im.load()
    im = ImageOps.exif_transpose(im).convert('RGB')
    if crop:
        x0, y0, x1, y1 = [int(round(v)) for v in crop]
        im = im.crop((max(0, x0), max(0, y0), min(im.width, x1), min(im.height, y1)))
    return im

def fit(im, w, h, ybias=0.3):
    """Cover-crop to w:h (in case the given crop is not exact), biased to the top (faces)."""
    r = w / h
    if im.width / im.height > r:
        nw = int(im.height * r); x = (im.width - nw) // 2; im = im.crop((x, 0, x + nw, im.height))
    else:
        nh = int(im.width / r); y = int((im.height - nh) * ybias); im = im.crop((0, y, im.width, y + nh))
    return im.resize((w, h), Image.LANCZOS)

def is_colour(im):
    s = im.convert('HSV').split()[1].resize((64, 64))
    return sum(s.getdata()) / 4096 > 28

def grade(im, colour):
    if colour:
        im = ImageEnhance.Color(im).enhance(0.92)
        im = ImageEnhance.Contrast(im).enhance(1.06)
        warm = Image.new('RGB', im.size, (255, 236, 205))
        im = Image.blend(im, Image.composite(im, warm, im.convert('L')), 0.06)
    else:
        g = ImageOps.autocontrast(im.convert('L'), cutoff=1)
        im = ImageOps.colorize(g, black=(26, 21, 17), mid=(132, 112, 90), white=(240, 230, 210))
    return im

def vignette(im, strength=0.38):
    w, h = im.size
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    d.ellipse((-w * 0.25, -h * 0.12, w * 1.25, h * 1.2), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(min(w, h) * 0.18))
    dark = ImageEnhance.Brightness(im).enhance(1 - strength)
    return Image.composite(im, dark, m)

def large(src, crop, colour):
    im = fit(load(src, crop), LARGE[0] * 2, LARGE[1] * 2)
    im = grade(im, colour if colour is not None else is_colour(im))
    im = vignette(im).resize(LARGE, Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1, percent=60, threshold=2))

def small(src, crop, colour):
    """The vanilla advisor layout: tilted framed photo, dossier sheet lower right."""
    W, H = SMALL[0] * SS, SMALL[1] * SS
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # photo in a dark frame
    fw, fh = 37 * SS, 54 * SS
    photo = grade(fit(load(src, crop), fw - 4 * SS, fh - 4 * SS, ybias=0.2), colour if colour is not None else is_colour(load(src, crop)))
    frame = Image.new('RGBA', (fw, fh), (44, 42, 40, 255))
    ImageDraw.Draw(frame).rectangle((SS, SS, fw - SS - 1, fh - SS - 1), outline=(92, 88, 82, 255), width=SS // 2)
    frame.paste(photo, (2 * SS, 2 * SS))
    frame = frame.rotate(2.0, resample=Image.BICUBIC, expand=True)
    # dossier sheet
    sw, sh = 27 * SS, 32 * SS
    sheet = Image.new('RGBA', (sw, sh), (226, 214, 186, 255))
    sd = ImageDraw.Draw(sheet)
    sd.rectangle((0, 0, sw - 1, sh - 1), outline=(176, 162, 132, 255), width=SS // 2)
    for i, (x0, x1) in enumerate([(3, 22), (3, 17), (3, 20)]):
        y = (4 + i * 3) * SS
        sd.line((x0 * SS, y, x1 * SS, y), fill=(120, 108, 92, 255), width=max(1, SS // 2))
    sheet = sheet.rotate(-1.5, resample=Image.BICUBIC, expand=True)
    # soft shadows
    def shadow(img, pos, blur=2.2):
        a = img.split()[3].point(lambda v: v * 0.75)
        sh_ = Image.new('RGBA', img.size, (0, 0, 0, 255)); sh_.putalpha(a)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); layer.alpha_composite(sh_, pos)
        return layer.filter(ImageFilter.GaussianBlur(blur * SS))
    fp, spos = (3 * SS, 3 * SS), (30 * SS, 26 * SS)
    canvas.alpha_composite(shadow(frame, (fp[0] + SS, fp[1] + 2 * SS)))
    canvas.alpha_composite(frame, fp)
    canvas.alpha_composite(shadow(sheet, (spos[0] + SS, spos[1] + SS), 1.6))
    canvas.alpha_composite(sheet, spos)
    return canvas.resize(SMALL, Image.LANCZOS)

# ------------------------------------------------------------------ characters and textures
def char_blocks(text):
    for m in re.finditer(r'\n\t(\w+)\s*=\s*\{', text):
        i = m.end(); d = 1
        while d: d += (text[i] == '{') - (text[i] == '}'); i += 1
        yield m.group(1), m.start(), i

def sprite_table():
    sprites, users = {}, {}
    for g in glob.glob(f'{GAME}/interface/**/*.gfx', recursive=True):
        t = open(g, encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'spriteType\s*=\s*\{(.*?)\}', t, re.S | re.I):
            nm = re.search(r'name\s*=\s*"?(GFX_\w+)', m.group(1)); tf = re.search(r'texturefile\s*=\s*"([^"]+)"', m.group(1), re.I)
            if nm and tf:
                sprites.setdefault(nm.group(1), tf.group(1))
    refs = {}   # sprite/texture -> country files that use it
    for cf in glob.glob(f'{GAME}/common/characters/*.txt'):
        for s in re.findall(r'(?:large|small)\s*=\s*"?(GFX_\w+|gfx/[^\s"]+)', open(cf, encoding='utf-8-sig', errors='ignore').read()):
            refs.setdefault(sprites.get(s, s).lower(), set()).add(os.path.basename(cf))
    return sprites, refs

def own_texture(tex, refs):
    """A texture only this country's characters use, and not a generic one."""
    return (tex.lower().endswith('.dds') and os.path.exists(f'{GAME}/{tex}') and 'generic' not in tex.lower()
            and refs.get(tex.lower(), set()) <= {'USA.txt'})

def main():
    art = sys.argv[1]
    src = json.load(open(f'{art}/portrait_sources.json'))
    sprites, refs = sprite_table()
    new_sprites, repoint, credits, replaced = [], {}, [], 0
    for path, vanilla in ((VAN_CHARS, True), (OWN_CHARS, False)):
        text = open(path, encoding='utf-8-sig').read()
        for cid, s, e in char_blocks(text):
            rec = src.get(cid)
            if not rec or not rec.get('file'): continue
            raw = f'{art}/raw_portraits/{rec["file"]}'
            if not os.path.exists(raw): continue
            body = text[s:e]; done = False
            for kind, ref in set(re.findall(r'\b(large|small)\s*=\s*"?(GFX_\w+|gfx/[^\s"]+)"?', body)):
                img = (large if kind == 'large' else small)(raw, rec.get('crop'), rec.get('genuine_color'))
                tex = sprites.get(ref, ref)
                if vanilla and own_texture(tex, refs):
                    save_dds(img, f'{MOD}/{tex}'); replaced += 1
                else:
                    name = f'GFX_portrait_USAR_{cid}' + ('_small' if kind == 'small' else '')
                    sub = 'leaders/USA/usar' if kind == 'large' else 'interface/ideas/usar'
                    fn = f'gfx/{sub}/{cid}.png'
                    os.makedirs(f'{MOD}/gfx/{sub}', exist_ok=True); img.save(f'{MOD}/{fn}')
                    new_sprites.append(f'\tspriteType = {{ name = "{name}" texturefile = "{fn}" }}')
                    repoint.setdefault(path, []).append((cid, ref, name))
                done = True
            if done:
                credits.append((cid, rec))
    # repoint characters that used shared art
    for path, items in repoint.items():
        text = open(path, encoding='utf-8-sig').read()
        blocks = {c: (s, e) for c, s, e in char_blocks(text)}
        by_char = {}
        for cid, ref, name in items: by_char.setdefault(cid, []).append((ref, name))
        for cid in sorted(by_char, key=lambda c: -blocks[c][0]):   # last block first: earlier offsets stay valid
            s, e = blocks[cid]; body = text[s:e]
            for ref, name in by_char[cid]:   # the whole reference only (not the _small sprite that starts with it)
                body = re.sub(r'(\b(?:large|small)\s*=\s*)"?' + re.escape(ref) + r'(?![\w/.])"?', lambda m: m.group(1) + name, body)
            text = text[:s] + body + text[e:]
        if path == VAN_CHARS:
            out = f'{MOD}/common/characters/USA.txt'
            bom = open(VAN_CHARS, 'rb').read(3) == b'\xef\xbb\xbf'
            open(out, 'w', encoding='utf-8-sig' if bom else 'utf-8').write(HEADER + text)
        else:
            bom = open(path, 'rb').read(3) == b'\xef\xbb\xbf'
            open(path, 'w', encoding='utf-8-sig' if bom else 'utf-8').write(text)
    open(f'{MOD}/interface/usar_portraits.gfx', 'w').write('spriteTypes = {\n' + '\n'.join(sorted(set(new_sprites))) + '\n}\n')
    # credits
    L = ['# Portrait credits', '', 'Character portraits for the United States are public-domain photographs, cropped and toned by',
         '`tools/make_portraits.py`. Each source page states its public-domain rationale.', '',
         '| Character | Source | License, author, date |', '|---|---|---|']
    for cid, r in sorted(credits):
        cell = lambda x: str(x or '').replace('|', '/').replace('\n', ' ')
        L.append(f"| {cell(r.get('name') or cid)} | [{cell(r.get('original_source') or 'source')}]({r.get('source_url')}) | "
                 f"{cell(r.get('license'))}; {cell(r.get('author'))}; {cell(r.get('date'))} |")
    open(f'{MOD}/CREDITS_PORTRAITS.md', 'w').write('\n'.join(L) + '\n')
    print(f'portraits: {len(credits)} characters, {replaced} vanilla textures replaced, '
          f'{len(set(new_sprites))} new sprites, repointed: {sum(len(v) for v in repoint.values())}')

if __name__ == '__main__':
    main()

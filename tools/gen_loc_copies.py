"""American Renewal - English text for players running the game in other languages.

HOI4 reads only the localisation folder of the game's language, so without
copies a German or Russian player sees raw keys (USAR_..._desc) everywhere.
This copies every file under localisation/english/ (replace/ included) to each
other game language, renaming _l_english to _l_<lang> and the l_english:
header to l_<lang>:. The text stays English until someone translates it.

Run last, after every generator that writes English loc:
    python3 tools/gen_loc_copies.py
"""
import os, shutil

MOD = 'usa_rework'
LANGS = ['braz_por', 'french', 'german', 'japanese', 'korean', 'polish', 'russian', 'simp_chinese', 'spanish']
SRC = os.path.join(MOD, 'localisation', 'english')


def main():
    n = 0
    for lang in LANGS:
        dst_root = os.path.join(MOD, 'localisation', lang)
        if os.path.isdir(dst_root):
            shutil.rmtree(dst_root)          # generated: start clean so removed files do not linger
        for dirpath, _, files in os.walk(SRC):
            rel = os.path.relpath(dirpath, SRC)
            for f in files:
                if not f.endswith('_l_english.yml'):
                    continue
                text = open(os.path.join(dirpath, f), encoding='utf-8-sig').read()
                if not text.lstrip().startswith('l_english:'):
                    raise SystemExit(f'{f}: no l_english: header')
                text = text.replace('l_english:', f'l_{lang}:', 1)
                out_dir = os.path.normpath(os.path.join(dst_root, rel))
                os.makedirs(out_dir, exist_ok=True)
                out = os.path.join(out_dir, f.replace('_l_english.yml', f'_l_{lang}.yml'))
                open(out, 'w', encoding='utf-8-sig').write(text)
                n += 1
    print(f'loc copies: {n} files in {len(LANGS)} languages')


if __name__ == '__main__':
    main()

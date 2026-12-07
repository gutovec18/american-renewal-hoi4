"""American Renewal - year labels 1947-1950 on the Infantry and Support tech tabs.

The U.S. infantry and support companies run on to 1950 (tools/gen_tech_1950.py),
but vanilla's tech screen stops labelling at 1946 (infantry) and 1945 (support)
and its scroll area ends there. This writes a copy of the vanilla
interface/countrytechtreeview.gui with
  - year labels 1947, 1948, 1949, 1950 after the last vanilla one on both tabs,
    on vanilla's own spacing (two columns of 70 px per year), and
  - the two scroll areas widened so the 1950 column can be reached.
Nothing else in the file changes, so every other tab is vanilla.

Run from the session root:  python3 tools/gen_tech_years.py
"""
import os, re, sys

GAME = os.path.expanduser('~/Library/Application Support/Steam/steamapps/common/Hearts of Iron IV')
MOD = 'usa_rework'
SRC = 'interface/countrytechtreeview.gui'
HEADER = '# American Renewal: generated from the vanilla file by tools/gen_tech_years.py (year labels to 1950 on the Infantry and Support tabs)\n'
YEARS = {1947: 22, 1948: 24, 1949: 26, 1950: 28}    # column index, as in gen_tech_1950.YEAR_ROW
WIDTH = 2250                                         # 1950 column ends at about x 2170

# folder: (name of the last vanilla label, label x = A + 70 * column)
FOLDERS = {'infantry_folder': ('infantry_year13', 130),
           'support_folder': ('support_year12', 103)}


def label(folder, year, x):
    return ('\t\t\t\tinstantTextBoxType = {\n'
            f'\t\t\t\t\tname = "usar_{folder}_year{year}"\n'
            f'\t\t\t\t\tposition = {{ x = {x} y = 50 }}\n'
            '\t\t\t\t\tfont = "hoi_36header"\n'
            '\t\t\t\t\tborderSize = { x = 0 y = 0}\n'
            f'\t\t\t\t\ttext = "{year}"\n'
            '\t\t\t\t\tmaxWidth = 170\n'
            '\t\t\t\t\tmaxHeight = 32\n'
            '\t\t\t\t\tformat = left\n'
            '\t\t\t\t\tOrientation = "UPPER_LEFT"\n'
            '\t\t\t\t}\n')


def main():
    game = sys.argv[1] if len(sys.argv) > 1 else GAME
    text = open(os.path.join(game, SRC), encoding='utf-8-sig').read()
    for folder, (last, a) in FOLDERS.items():
        start = text.index(f'name = "{folder}"')
        # widen this folder's techtree_stripes (the first one after the folder name)
        s = text.index('name = "techtree_stripes"', start)
        m = re.compile(r'width = (\d+) height').search(text, s)
        if not m or m.start() - s > 200:
            raise SystemExit(f'{folder}: stripes size not found')
        text = text[:m.start(1)] + str(WIDTH) + text[m.end(1):]
        # insert the new labels after the last vanilla label's block
        i = text.index(f'name = "{last}"', start)
        end = text.index('\n\t\t\t\t}\n', i) + len('\n\t\t\t\t}\n')
        new = ''.join(label(folder.split('_')[0], y, a + 70 * col) for y, col in YEARS.items())
        text = text[:end] + new + text[end:]
    out = os.path.join(MOD, SRC)
    open(out, 'w', encoding='utf-8').write(HEADER + text)
    print(f'wrote {out}')


if __name__ == '__main__':
    main()

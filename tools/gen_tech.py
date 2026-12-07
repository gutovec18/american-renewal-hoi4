"""American Renewal - U.S.-only research tree.

For the five covered areas (industry, electronics, infantry/support/
artillery, armor, air) every vanilla tree tech gets a U.S. twin,
USAR_<id>, at the same place in the tree:

  * the vanilla tech gets  allow_branch = { NOT = { original_tag = USA } }
  * the twin gets          allow_branch = { original_tag = USA }

so every other country sees the vanilla tree, and the USA sees its own.
Tree roots (techs with a gridbox in countrytechtreeview.gui) stay
vanilla, so the GUI file is not overridden: U.S. branches start from the
vanilla roots, and HOI4 needs only one researched parent per tech.
DLC-gated techs get twins that keep the DLC condition; the No Step Back and
By Blood Alone trees are twinned too. Special projects, country-only techs
and US_DENY get no twin. Every kept vanilla parent (tree roots) gets a path
to the twins of its children, since the game only sees a parent through
the parent's own path.

Some pairs of small incremental steps are merged into one U.S. tech
(MERGE), cheaper than the two together, to cut the clicking.

The USA history file is regenerated from vanilla with the starting
techs swapped for their twins, so nothing is counted twice.

Run from the session root:  python3 tools/gen_tech.py
"""
import re, os, glob, collections, sys
sys.path.insert(0, os.path.dirname(__file__))
from tech_names import NAMES

GAME = os.path.expanduser('~/Library/Application Support/Steam/steamapps/common/Hearts of Iron IV')
MOD = 'usa_rework'
FILES = ['industry', 'electronic_mechanical_engineering', 'infantry', 'support', 'artillery', 'armor', 'air_techs',
         'NSB_armor', 'bba_air_techs']   # No Step Back tank designer / By Blood Alone plane designer trees
# Vanilla techs hidden from the USA with no U.S. twin (not American doctrine).
US_DENY = {'suicide_charge'}

# (A, B): B is folded into A's U.S. twin.
MERGE = [
    ('improved_infantry_weapons', 'improved_infantry_weapons_2'),
    ('artillery2', 'artillery3'),
    ('antiair3', 'antiair4'),
    ('antitank3', 'antitank4'),
    ('rocket_artillery2', 'rocket_artillery3'),
    ('concentrated_industry4', 'concentrated_industry5'),
    ('dispersed_industry4', 'dispersed_industry5'),
    ('fuel_refining4', 'fuel_refining5'),
    ('advanced_oil_processing', 'modern_oil_processing'),
    ('advanced_rubber_processing', 'modern_rubber_processing'),
    ('tech_engineers3', 'tech_engineers4'),
    ('tech_recon3', 'tech_recon4'),
    ('tech_military_police3', 'tech_military_police4'),
    ('tech_maintenance_company3', 'tech_maintenance_company4'),
    ('tech_field_hospital3', 'tech_field_hospital4'),
    ('tech_logistics_company3', 'tech_logistics_company4'),
    ('tech_signal_company3', 'tech_signal_company4'),
]
MERGE_COST = 0.85     # merged cost = (A + B) * this
LIST_KEYS = {'enable_equipments', 'enable_subunits', 'enable_equipment_modules', 'sub_technologies', 'categories',
             'enable_building', 'special_project_specialization'}
META_KEYS = {'research_cost', 'start_year', 'folder', 'path', 'ai_will_do', 'allow', 'allow_branch', 'XOR', 'xor',
             'dependencies', 'on_research_complete', 'on_research_complete_limit', 'doctrine', 'desc', 'show_effect_as_desc',
             'is_special_project_tech', 'force_use_small_tech_layout'}

# ------------------------------------------------------------------ parsing
def tokenize(s):
    s = re.sub(r'#[^\n]*', '', s)
    return re.findall(r'"[^"]*"|[{}=<>]|[^\s{}=<>"]+', s)

def parse(tokens, i=0):
    out = []
    while i < len(tokens):
        t = tokens[i]
        if t == '}': return out, i + 1
        if t == '{':
            sub, i = parse(tokens, i + 1); out.append(('', '=', sub)); continue
        if i + 1 < len(tokens) and tokens[i + 1] in ('=', '<', '>'):
            op = tokens[i + 1]; v = tokens[i + 2]
            if v == '{':
                sub, i = parse(tokens, i + 3); out.append((t, op, sub))
            else:
                out.append((t, op, v)); i += 3
        else:
            out.append((t, None, None)); i += 1
    return out, i

def ser(nodes, d):
    out = []
    for k, op, v in nodes:
        pad = '\t' * d
        if op is None: out.append(pad + k)
        elif isinstance(v, list):
            if v and all(o is None for _, o, _ in v) and len(v) <= 6:
                out.append(f'{pad}{k} {op} {{ ' + ' '.join(x for x, _, _ in v) + ' }')
            elif not v:
                out.append(f'{pad}{k} {op} {{ }}')
            else:
                out.append(f'{pad}{k} {op} {{'); out += ser(v, d + 1); out.append(pad + '}')
        else: out.append(f'{pad}{k} {op} {v}')
    return out

def blocks_of(text):
    clean = re.sub(r'#[^\n]*', lambda m: ' ' * len(m.group()), text)
    res = []; depth = 0; i = 0; n = len(clean)
    while i < n:
        c = clean[i]
        if c == '{': depth += 1
        elif c == '}': depth -= 1
        elif depth == 1 and c == '\n':
            m = re.match(r'\n\t(\w+) = \{', clean[i:])
            if m:
                s = i + 1; j = i + m.end(); d = 1
                while d:
                    d += (clean[j] == '{') - (clean[j] == '}'); j += 1
                res.append((m.group(1), s, j)); i = j; continue
        i += 1
    return res

def get(nodes, key):
    return [v for k, _, v in nodes if k == key]

# ------------------------------------------------------------------ load
gui = set(re.findall(r'name = "(\w+)_tree"', open(f'{GAME}/interface/countrytechtreeview.gui', encoding='utf-8-sig').read()))
src, techs, where = {}, {}, {}
for f in FILES:
    text = open(f'{GAME}/common/technologies/{f}.txt', encoding='utf-8-sig').read()
    src[f] = text
    for tid, s, e in blocks_of(text):
        if tid.startswith('@'): continue
        body = text[s:e]
        nodes = parse(tokenize(body[body.index('{') + 1:]))[0]
        techs[tid] = nodes; where[tid] = (f, s, e)

children = {t: [c for p in get(n, 'path') for c in get(p, 'leads_to_tech')] for t, n in techs.items()}
parents = collections.defaultdict(list)
for t, cs in children.items():
    for c in cs: parents[c].append(t)

def gated(t):
    return bool(get(techs[t], 'allow_branch'))
def special(t):
    # special projects, country-only techs (allow = { ... }) and denied techs: no twin, nor for anything below them
    return t.startswith('sp_') or t in US_DENY or any(country_only(a) for a in get(techs[t], 'allow'))
def country_only(v):
    # allow = { always = no } (event/focus-only techs) or a tag check; special-project gates (radar) are kept
    flat = repr(v)
    return "('always', '=', 'no')" in flat or "'tag'" in flat or "'original_tag'" in flat
blocked = set()
def block(t):
    if t in blocked or t not in techs: return
    blocked.add(t)
    for c in children[t]: block(c)
for t in techs:
    if special(t): block(t)

TWIN = {t for t, n in techs.items()
        if get(n, 'folder') and t not in gui and t not in blocked and not t.startswith('sp_')}
# sub-technologies (tank TD/SPAA/artillery variants, carrier planes) of a twin get twins too:
# a sub-technology may have only one parent
SUBS = {x for t in TWIN for v in get(techs[t], 'sub_technologies') for x, _, _ in v if x in techs and x not in blocked}
TWIN |= SUBS
for a, b in MERGE:
    assert a in TWIN and b in TWIN, (a, b)
    assert parents[b] == [a], (b, parents[b])
MERGED_AWAY = {b: a for a, b in MERGE}
MERGE_OF = dict(MERGE)

def twin_id(t):
    t = MERGED_AWAY.get(t, t)
    return f'USAR_{t}'

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'list':
    for f in FILES:
        print('=====', f)
        for t in techs:
            if where[t][0] == f and t in TWIN and t not in MERGED_AWAY:
                n = techs[t]; yr = (get(n, 'start_year') or ['----'])[0]
                eq = ' '.join(x for e in get(n, 'enable_equipments') for x, _, _ in e)
                m = f' +{MERGE_OF[t]}' if t in MERGE_OF else ''
                print(f'{t}{m} {yr} {eq}')
    sys.exit()

# ------------------------------------------------------------------ twins
def remap_paths(paths, own):
    out = []
    for p in paths:
        tg = get(p, 'leads_to_tech')
        if not tg: continue
        tgt = tg[0]
        if tgt in MERGED_AWAY and MERGED_AWAY[tgt] == own: continue   # A -> B inside a merge
        new = [(k, op, (twin_id(v) if k == 'leads_to_tech' and v in TWIN else v)) for k, op, v in p]
        out.append(('path', '=', new))
    return out

def remap_list(v):
    return [((twin_id(x) if x in TWIN else x), o, w) for x, o, w in v]

def addnum(a, b):
    try:
        r = float(a) + float(b)
        return ('%.3f' % r).rstrip('0').rstrip('.')
    except ValueError: return a

def merge_mods(a, b):
    """Merge B's effect nodes into A's (numbers summed, nested blocks recursed)."""
    out = list(a)
    for k, op, v in b:
        idx = next((i for i, (k2, _, _) in enumerate(out) if k2 == k and k), None)
        if idx is None: out.append((k, op, v)); continue
        k2, op2, v2 = out[idx]
        if isinstance(v, list) and isinstance(v2, list): out[idx] = (k, op, merge_mods(v2, v))
        elif not isinstance(v, list) and not isinstance(v2, list): out[idx] = (k, op, addnum(v2, v))
    return out

TECH_REF_KEYS = {'has_tech', 'is_researching_technology', 'set_technology'}
def remap_refs(v):
    if not isinstance(v, list): return v
    return [(k, op, (twin_id(w) if k in TECH_REF_KEYS and not isinstance(w, list) and w in TWIN else remap_refs(w))) for k, op, w in v]

def plain(v):
    """A list block of bare items only (no limit = { ... } or other keyed nodes)."""
    return all(o is None for _, o, _ in v)

def build_twin(t):
    n = techs[t]
    paths = remap_paths(get_nodes(n, 'path'), t)
    body = [('allow_branch', '=', [('original_tag', '=', 'USA')])]
    effects, lists = [], collections.OrderedDict()
    cost = float((get(n, 'research_cost') or ['1'])[0]); year = (get(n, 'start_year') or [None])[0]
    rest, cond = [], []
    for k, op, v in n:
        if k == 'path': continue
        if k == 'allow_branch': body[0][2].extend(v); continue   # keep the DLC condition: USA AND <vanilla gate>
        if k in LIST_KEYS and isinstance(v, list) and plain(v): lists.setdefault(k, []).extend(v)
        elif k in LIST_KEYS and isinstance(v, list): cond.append((k, op, v))   # e.g. a block with a DLC limit: keep it whole
        elif k in ('XOR', 'xor'): rest.append((k, op, remap_list(v)))
        elif k == 'dependencies': rest.append((k, op, remap_list(v)))
        elif k in META_KEYS or k in ('research_cost', 'start_year'): rest.append((k, op, v))
        else: effects.append((k, op, v))
    if t in MERGE_OF:
        b = MERGE_OF[t]; nb = techs[b]
        paths += remap_paths(get_nodes(nb, 'path'), t)
        cost = (cost + float((get(nb, 'research_cost') or ['1'])[0])) * MERGE_COST
        yb = (get(nb, 'start_year') or [year])[0]
        if year and yb: year = str((int(year) + int(yb) + 1) // 2)
        beff = []
        for k, op, v in nb:
            if k in LIST_KEYS and isinstance(v, list) and not plain(v):
                if (k, op, v) not in cond: cond.append((k, op, v))
            elif k in LIST_KEYS and isinstance(v, list):
                for x in v:
                    if x not in lists.setdefault(k, []): lists[k].append(x)
            elif k not in META_KEYS and k != 'path': beff.append((k, op, v))
        effects = merge_mods(effects, beff)
        rest = [(k, op, ('%.2f' % cost).rstrip('0').rstrip('.') if k == 'research_cost' else (year if k == 'start_year' else v))
                for k, op, v in rest]
    for k, v in lists.items():
        seen = []; [seen.append(x) for x in v if x not in seen]
        if k == 'sub_technologies': seen = remap_list(seen)
        body.append((k, '=', seen))
    body += cond
    rest = [(k, op, remap_refs(v)) for k, op, v in rest]
    body += effects + paths + rest
    return body

def get_nodes(n, key):
    return [v for k, _, v in n if k == key]

# ------------------------------------------------------------------ write tech files
os.makedirs(f'{MOD}/common/technologies', exist_ok=True)
VAN_GATE = '\n\t\tallow_branch = { NOT = { original_tag = USA } }\t# American Renewal: the USA has its own twin'
count = collections.Counter()
linked = []   # (kept vanilla parent, child) pairs given a path to the child's twin
for f in FILES:
    text = src[f]
    edits = []
    for t in techs:
        if where[t][0] != f or not (t in TWIN or t in US_DENY): continue
        s, e = where[t][1], where[t][2]
        if gated(t):
            ab = re.compile(r'allow_branch\s*=\s*\{').search(text, s, e)
            edits.append((ab.end(), ' NOT = { original_tag = USA }'))
        else:
            edits.append((text.index('\n', s), VAN_GATE))
    for t in techs:   # a kept vanilla parent (tree root) must lead to the twins of its children
        if where[t][0] != f or t in TWIN or t in blocked: continue
        s, e = where[t][1], where[t][2]
        for c in children[t]:
            if c not in TWIN or c in MERGED_AWAY: continue
            ms = [m for m in re.finditer(r'path\s*=\s*\{[^{}]*?leads_to_tech\s*=\s*' + c + r'\b[^{}]*\}', text[s:e])]
            assert len(ms) == 1, (t, c, len(ms))
            m = ms[0]
            edits.append((s + m.end(), '\n\t\t' + re.sub(r'\b' + c + r'\b', twin_id(c), m.group(0)) + '\t# American Renewal: U.S. twin'))
            linked.append((t, c))
    for pos, ins in sorted(edits, reverse=True):
        text = text[:pos] + ins + text[pos:]
    twins = []
    for t in techs:
        if where[t][0] != f or t not in TWIN or t in MERGED_AWAY: continue
        twins.append(f'\t{twin_id(t)} = {{\n' + '\n'.join(ser(build_twin(t), 2)) + '\n\t}\n')
        count[f] += 1
    if twins:
        last = text.rstrip().rfind('}')
        text = (text[:last] + '\n\t###################################################\n\t# American Renewal - U.S. twins (generated by tools/gen_tech.py)\n'
                '\t###################################################\n\n' + '\n'.join(twins) + text[last:])
    open(f'{MOD}/common/technologies/{f}.txt', 'w', encoding='utf-8').write(text)

# ------------------------------------------------------------------ icons
sprites = {}
for g in glob.glob(f'{GAME}/interface/**/*.gfx', recursive=True):
    t = open(g, encoding='utf-8', errors='ignore').read()
    for m in re.finditer(r'spriteType\s*=\s*\{(.*?)\}', t, re.S | re.I):
        nm = re.search(r'name\s*=\s*"?(GFX_\w+)', m.group(1)); tf = re.search(r'texturefile\s*=\s*"([^"]+)"', m.group(1), re.I)
        if nm and tf: sprites.setdefault(nm.group(1), tf.group(1))
os.makedirs(f'{MOD}/interface', exist_ok=True)
gfx = ['spriteTypes = {']
# Equipment takes its icon from the technology that unlocks it, looked up as GFX_<TAG>_<tech>_medium,
# then GFX_<tech>_medium. So each twin gets both names: the U.S. art where vanilla has it
# (GFX_USA_<tech>: the M1 Garand, the Sherman, the P-51...), the generic art otherwise.
# Sub-technologies (tank destroyer/SPAA/artillery variants) without art of their own use their parent's.
SUB_PARENT = {x: t for t in TWIN for v in get(techs[t], 'sub_technologies') for x, _, _ in v if x in SUBS}
def first(*names):
    return next((sprites[n] for n in names if n in sprites), None)
n_usa = 0
for t in sorted(TWIN - set(MERGED_AWAY)):
    src = MERGE_OF.get(t, t); par = SUB_PARENT.get(t)
    for size in ('_medium', ''):
        cands = [src, t] + ([MERGE_OF.get(par, par), par] if par else [])
        generic = first(*[f'GFX_{c}{size}' for c in cands])
        usa = first(*[f'GFX_USA_{c}{size}' for c in cands]) or generic
        if generic or usa:
            gfx.append(f'\tspriteType = {{ name = "GFX_{twin_id(t)}{size}" texturefile = "{generic or usa}" }}')
            gfx.append(f'\tspriteType = {{ name = "GFX_USA_{twin_id(t)}{size}" texturefile = "{usa}" }}')
            n_usa += usa != generic
gfx.append('}')
open(f'{MOD}/interface/usar_technologies.gfx', 'w').write('\n'.join(gfx) + '\n')

# ------------------------------------------------------------------ localisation
vloc = set()
for lf in glob.glob(f'{GAME}/localisation/english/**/*.yml', recursive=True):
    vloc |= set(re.findall(r'^ (\w+):\d* "', open(lf, encoding='utf-8-sig', errors='ignore').read(), re.M))
L = ['l_english:']
missing_names = []
for t in sorted(TWIN - set(MERGED_AWAY), key=lambda x: (FILES.index(where[x][0]), x)):
    tid = twin_id(t)
    if t in NAMES:
        name, desc = NAMES[t]
    else:
        missing_names.append(t)
        name = f'${t}$' if t in vloc else t.replace('_', ' ').title()
        desc = f'${t}_desc$' if f'{t}_desc' in vloc else ''
    L.append(f' {tid}:0 "{name}"')
    L.append(f' {tid}_desc:0 "{desc}"')
open(f'{MOD}/localisation/english/usar_technology_l_english.yml', 'w', encoding='utf-8-sig').write('\n'.join(L) + '\n')

# ------------------------------------------------------------------ USA history
ADVISORS = ['harry_hopkins', 'frances_perkins', 'bernard_baruch',     # in government in 1936
            'william_knudsen', 'james_byrnes', 'henry_kaiser', 'william_leahy', 'leslie_groves']   # unlocked by focuses
hp = f'{GAME}/history/countries/USA - USA.txt'
h = open(hp, encoding='utf-8-sig').read()
def swap(m):
    blk = m.group(0)
    return re.sub(r'(?m)^(\s*)(\w+)(\s*=\s*1)', lambda x: x.group(1) + (twin_id(x.group(2)) if x.group(2) in TWIN else x.group(2)) + x.group(3), blk)
h2, nsets = re.subn(r'set_technology\s*=\s*\{[^{}]*\}', swap, h)
# 1939 start: vanilla completes vanilla focuses (replaced by this tree) and adds their spirits.
# Comment those out and complete this tree's focuses that had happened by January 1939 instead.
h2, nvf = re.subn(r'(?m)^(\s*)((?:complete|unlock)_national_focus\s*=\s*USA_\w+)', r'\1# \2\t# American Renewal: vanilla focus, see the 1939 block at the end', h2)
h2, nvi = re.subn(r'(?m)^(\s*)(USA_war_department|USA_intervention_in_europe)\s*$', r'\1# \2\t# American Renewal: spirit of a replaced vanilla focus', h2)
assert nvf >= 10 and nvi == 2, (nvf, nvi)
PRE_1939 = ['fireside_chats', 'pack_the_court',                       # the court fight of 1937 (usar.10 is skipped: it was lost)
            'second_new_deal', 'social_security_board', 'works_progress_administration', 'civilian_conservation_corps',
            'rural_electrification', 'tennessee_valley_authority', 'shelterbelt_project', 'fair_labor_standards_act',
            'grand_coulee_dam', 'national_housing_act', 'pump_priming',  # the spending program of April 1938
            'industrial_mobilization_plan', 'protective_mobilization_plan',
            'neutrality_question', 'good_neighbor_policy', 'quarantine_speech', 'moral_embargo',   # aircraft embargo on Japan, 1938
            'air_corps_expansion', 'norden_bombsight', 'naval_act_of_1938', 'fleet_problems', 'fleet_marine_force']
h2 += ('\n# American Renewal: the 1939 start. USAR_1939_start also sets the meters to late-1938 values\n'
       '# (USAR_init_meters) and skips the court bill event.\n1939.1.1 = {\n\tset_country_flag = USAR_1939_start\n' +
       ''.join(f'\tcomplete_national_focus = USAR_{f}\n' for f in PRE_1939) + '}\n')
os.makedirs(f'{MOD}/history/countries', exist_ok=True)
open(f'{MOD}/history/countries/USA - USA.txt', 'w', encoding='utf-8-sig').write(
    '# American Renewal: generated from the vanilla file by tools/gen_tech.py (starting techs swapped for U.S. twins)\n' + h2 +
    '\n# American Renewal advisors. recruit_character belongs in history files; the ones unlocked by\n'
    '# focuses stay hidden until their USAR_<name>_unlocked flag (see common/characters/usar_characters.txt).\n' +
    ''.join(f'recruit_character = USAR_{a}\n' for a in ADVISORS))

# ------------------------------------------------------------------ AI designs (tank/plane/ship designers)
# The AI's U.S. design templates require vanilla techs the USA can no longer research: point them at the twins.
TECH_REF = re.compile(r'\b(has_tech|is_researching_technology)(\s*=\s*)(\w+)')
os.makedirs(f'{MOD}/common/ai_equipment', exist_ok=True)
ai_remapped = 0
for name in ('USA_tank', 'USA_planes', 'USA_naval'):
    t = open(f'{GAME}/common/ai_equipment/{name}.txt', encoding='utf-8-sig').read()
    def rp(m):
        global ai_remapped
        if m.group(3) in TWIN: ai_remapped += 1; return m.group(1) + m.group(2) + twin_id(m.group(3))
        return m.group(0)
    t = TECH_REF.sub(rp, t)
    open(f'{MOD}/common/ai_equipment/{name}.txt', 'w', encoding='utf-8').write(
        '# American Renewal: generated from the vanilla file by tools/gen_tech.py (has_tech remapped to U.S. twins)\n' + t)
print('AI design has_tech remapped:', ai_remapped)

# every twin must be reachable: at least one parent that the USA can see
# (the game sees a parent only if that parent's own path leads to the twin)
LINKED = set(linked)
def reaches(p, t):
    p = MERGED_AWAY.get(p, p)
    if p in TWIN: return True                      # twin paths are remapped to twins
    return p not in blocked and (p, t) in LINKED   # kept vanilla parent with an added path
orphans = [t for t in TWIN - set(MERGED_AWAY) - SUBS if not any(reaches(p, t) for p in parents[t])]
print('orphan twins (no parent leading to them):', orphans)
print('kept vanilla parents linked to twins:', len(linked))
print('twins per file:', dict(count), 'total', sum(count.values()), '| merged away', len(MERGED_AWAY),
      '| icons', (len(gfx) - 2) // 2, '(U.S. art', n_usa, ')', '| history set_technology blocks', nsets, '| unnamed', len(missing_names))
if missing_names: print('unnamed:', ' '.join(missing_names))

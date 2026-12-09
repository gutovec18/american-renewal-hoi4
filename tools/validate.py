import re, glob, os, sys
MOD = sys.argv[1]
D = sys.argv[2] if len(sys.argv) > 2 else 'tools/docs'
def docnames(f): return set(re.findall(r'^\* \[([A-Za-z0-9_@]+)\]', open(f'{D}/{f}').read(), re.M))
MODS, EFFS, TRIGS = docnames('modifiers_documentation.md'), docnames('effects_documentation.md'), docnames('triggers_documentation.md')

def tokenize(s):
    s = re.sub(r'#[^\n]*', '', s)
    return re.findall(r'"[^"]*"|[{}=<>]|[^\s{}=<>"]+', s)

def parse(tokens, i=0):
    out = []
    while i < len(tokens):
        t = tokens[i]
        if t == '}': return out, i+1
        if t == '{':
            sub, i = parse(tokens, i+1); out.append(('', '=', sub)); continue
        if i+1 < len(tokens) and tokens[i+1] in ('=', '<', '>'):
            op = tokens[i+1]; v = tokens[i+2]
            if v == '{':
                sub, i = parse(tokens, i+3); out.append((t, op, sub))
            else:
                out.append((t, op, v)); i += 3
        else:
            out.append((t, None, None)); i += 1
    return out, i

GAME = os.path.dirname(os.path.abspath(D))
BASE_TECH = ['armor','naval','air_techs','infantry','artillery','support','industry','electronic_mechanical_engineering']
DLC_TECH = ['MTG_naval','MTG_naval_Support','NSB_armor','bba_air_techs']
def techdata(names):
    cats, ids = set(), set()
    for n in names:
        p = f'{GAME}/common/technologies/{n}.txt'
        if not os.path.exists(p): continue
        t = open(p, encoding='utf-8-sig').read()
        ids |= set(re.findall(r'^\t([a-z0-9_]+) = \{', t, re.M))
        for blk in re.findall(r'categories = \{([^}]*)\}', t): cats |= set(blk.split())
    return cats, ids
BASE_CATS, BASE_IDS = techdata(BASE_TECH)
import glob as _g, re as _r   # the mod's own U.S. techs (USAR_*) count too
for _f in _g.glob(os.path.join(MOD, 'common/technologies/*.txt')):
    BASE_IDS |= set(_r.findall(r'^\t(USAR_\w+) = \{', open(_f, encoding='utf-8-sig').read(), _r.M))
DLC_CATS, _ = techdata(DLC_TECH)
DOC_CATS = {'land_doctrine','naval_doctrine','air_doctrine','special_forces_doctrine','cat_marines_doctrine','cat_mountaineers_doctrine','cat_paratroopers_doctrine','cat_rangers_doctrine'}
TRACKS = {'infantry','combat_support','armor','operations','fighter_aircraft','strike_aircraft','medium_aircraft','heavy_aircraft','submarines','screens','carriers','capital_ships'}
errors = []
def err(m): errors.append(m)
trees = {}
VANILLA_COPY = ('/history/', '/common/technologies/', '/common/ai_equipment/')   # generated from vanilla files
def is_copy(f, s=None):
    """Patched copies of vanilla files (gen_compat, bookmarks, congress): only their braces are checked."""
    if any(x in f for x in VANILLA_COPY): return True
    s = s if s is not None else open(f, encoding='utf-8-sig').read()
    return s.startswith('# American Renewal: generated from the vanilla file')
copies = set()
for f in glob.glob(f'{MOD}/**/*.txt', recursive=True):
    s = open(f, encoding='utf-8-sig').read()
    depth = 0
    for ch in re.sub(r'#[^\n]*|"[^"]*"', '', s):
        depth += (ch == '{') - (ch == '}')
        if depth < 0: err(f'{f}: unbalanced }}'); break
    if depth: err(f'{os.path.basename(f)}: brace depth {depth} at EOF')
    if is_copy(f, s) and '/history/' not in f and '/common/technologies/' not in f:
        copies.add(f); continue
    trees[f] = parse(tokenize(s))[0]

def walk(node, fn, path=()):
    for k, op, v in node:
        fn(k, op, v, path)
        if isinstance(v, list): walk(v, fn, path + (k,))

def byname(sub):
    return [t for f, t in trees.items() if f'/{sub}/' in f]

# ---- definitions
ltraits = set(); focuses = {}; ideas = set(); seffects = set(); striggers = set(); events = set(); dms = set(); opinions = set(); decisions = set(); cats = set()
for f, t in trees.items():
    if '/national_focus/' in f:
        for k, op, v in t:
            if k == 'focus_tree':
                for k2, _, v2 in v:
                    if k2 == 'focus':
                        d = {a: b for a, _, b in v2 if not isinstance(b, list)}
                        focuses[d['id']] = (v2, int(d['x']), int(d['y']))
    elif '/ideas/' in f:
        for _, _, cat in t[0][2]:
            for k, _, v in cat: ideas.add(k)
    elif '/unit_leader/' in f:
        for k, _, v in t:
            if k == 'leader_traits': ltraits.update(k2 for k2, _, _ in v)
    elif '/scripted_effects/' in f: seffects |= {k for k, _, _ in t}
    elif '/scripted_triggers/' in f: striggers |= {k for k, _, _ in t}
    elif '/dynamic_modifiers/' in f: dms |= {k for k, _, _ in t}
    elif '/opinion_modifiers/' in f: opinions |= {k for k, _, _ in t[0][2]}
    elif '/decisions/categories/' in f: cats |= {k for k, _, _ in t}
    elif '/decisions/' in f:
        for k, _, v in t:
            if k not in cats and not k.startswith('USAR_') and k != 'USA_congress': err(f'{f}: odd top-level {k}')
            for k2, _, _ in v: decisions.add(k2)
    elif '/events/' in f:
        for k, _, v in t:
            if k.endswith('_event'):
                events.add(next(b for a, _, b in v if a == 'id'))
for _g in glob.glob(f'{GAME}/common/decisions/categories/*.txt'):   # vanilla categories the mod adds decisions to
    VAN_CATS = globals().setdefault('VAN_CATS', set())
    VAN_CATS |= set(re.findall(r'^(\w+)\s*=\s*\{', open(_g, encoding='utf-8-sig', errors='ignore').read(), re.M))
for f in trees:
    if '/decisions/' in f and '/categories/' not in f:
        for k, _, _ in trees[f]:
            if k not in cats and k not in VAN_CATS: err(f'decision category {k} not defined')

VANILLA_IDEAS = set()   # every idea the base game defines (e.g. office_of_strategic_services_lar)
for _g in glob.glob(f'{GAME}/common/ideas/*.txt'):
    _t = re.sub(r'#[^\n]*', '', open(_g, encoding='utf-8-sig', errors='ignore').read())
    VANILLA_IDEAS |= set(re.findall(r'^\t\t(\w+)\s*=\s*\{', _t, re.M))
ALLIDEAS = ideas | VANILLA_IDEAS

# ---- focus checks
pos = {}
for fid, (v, x, y) in focuses.items():
    if (x, y) in pos: err(f'focus overlap {fid} & {pos[(x,y)]} at {x},{y}')
    pos[(x, y)] = fid
    for k, _, b in v:
        if k in ('prerequisite', 'mutually_exclusive'):
            for _, _, ref in b:
                if ref not in focuses: err(f'{fid}: unknown {k} {ref}')
                elif k == 'prerequisite' and focuses[ref][2] >= y: err(f'{fid}: prereq {ref} not above it')

# ---- reference checks
STRUCT = {'if','else_if','else','limit','hidden_effect','random_list','OR','AND','NOT','modifier','factor','add','tooltip',
          'custom_trigger_tooltip','custom_effect_tooltip','ai_chance','controller','trigger','text','name','id','days','hours','value','var','min','max',
          'flag','type','level','instant_build','building','size','include_locked','equipment','amount','target','idea','threat',
          'bonus','uses','category','technology','ideology','popularity','modifier','scope','ROOT','FROM','PREV','random_list',
          'remove_idea','add_idea','cost_reduction','track','days','prioritize','industrial_complex','arms_factory','dockyard','infrastructure','air_base','naval_base','character','slot','trait','popup','THIS','tag','state','province','x','y','size','producer','creator','enemy','hostility_reason','targeted_alliance','capital_scope',
          'icon','specialization','value',
          'score_factor','winner_scope','loser_scope','use_nuke','nuke_type','focus','progress',
          'ruling_only'}   # has_country_leader = { ruling_only = yes character = X }   # create_intelligence_agency, add_breakthrough_progress
FOREIGN_CHARS = {'JAP_isoroku_yamamoto'}   # Operation Vengeance retires him
TAGS = set('USA GER JAP ITA ENG FRA SOV CHI ROM CAN AST NZL SAF RAJ POL GRE YUG HOL NOR BEL BRA MEX PRC KOR TUR LUX DEN POR ICE'.split())
used_events = set(); used_loc = set()
def check(k, op, v, path):
    if k == 'country_event' or k == 'news_event':
        eid = v if not isinstance(v, list) else next((b for a, _, b in v if a == 'id'), None)
        if eid: used_events.add(eid)
    if k in ('add_ideas', 'remove_ideas', 'has_idea') and not isinstance(v, list) and v not in ALLIDEAS: err(f'unknown idea {v}')
    if k == 'idea' and v not in ALLIDEAS: err(f'unknown timed idea {v}')
    if k in ('modifier',) and not isinstance(v, list) and path and path[-1] in ('add_dynamic_modifier','remove_dynamic_modifier','has_dynamic_modifier') and v not in dms: err(f'unknown dynamic modifier {v}')
    if k == 'modifier' and not isinstance(v, list) and path and path[-1] == 'add_opinion_modifier' and v not in opinions: err(f'unknown opinion modifier {v}')
    if k.startswith('USAR_') and op == '=' and v == 'yes' and k not in seffects | striggers: err(f'unknown scripted effect/trigger {k}')
    if k == 'complete_national_focus' and v not in focuses: err(f'unknown focus {v}')
    if k == 'has_completed_focus' and v not in focuses: err(f'unknown focus {v}')
    if path and path[-1] == 'add_tech_bonus':
        if k == 'category' and v not in BASE_CATS: err(f'tech category {v} ' + ('is DLC-only' if v in DLC_CATS else 'does not exist'))
        if k == 'technology' and v not in BASE_IDS: err(f'technology {v} not in base game')
    if path and path[-1] == 'add_doctrine_cost_reduction' and k == 'category' and v not in DOC_CATS: err(f'unknown doctrine category {v}')
    if path and path[-1] in ('add_mastery_bonus','add_daily_mastery') and k == 'track' and v not in TRACKS: err(f'unknown doctrine track {v}')
    if k in ('add_unit_leader_trait','remove_unit_leader_trait') and v.startswith('USAR_') and v not in ltraits: err(f'unknown leader trait {v}')
    if k == 'trait' and isinstance(v, str) and v.startswith('USAR_') and v not in ltraits: err(f'unknown leader trait {v}')
    if k in ('recruit_character','retire_character','has_character') and isinstance(v, str) and not (v.startswith('USA_') or v.startswith('USAR_') or v in FOREIGN_CHARS): err(f'odd character {v}')
for f, t in trees.items():
    if not any(x in f for x in VANILLA_COPY): walk(t, check)
for e in used_events - events: err(f'event {e} referenced but not defined')

# ---- modifier names in ideas & dynamic modifiers
def modcheck(block, where):
    for k, _, v in block:
        if k in ('enable','remove_trigger','icon','allowed','allowed_civil_war','removal_cost','picture'): continue
        if k == 'modifier' and isinstance(v, list): modcheck(v, where); continue
        if isinstance(v, list): continue
        if k not in MODS: err(f'{where}: unknown modifier {k}')
for f, t in trees.items():
    if '/ideas/' in f:
        for _, _, cat in t[0][2]:
            for k, _, v in cat:
                for a, _, b in v:
                    if a == 'modifier': modcheck(b, k)
    if '/dynamic_modifiers/' in f:
        for k, _, v in t: modcheck(v, k)

# ---- effect/trigger keyword check (anything not structural, scripted, a tag or a number)
def kwcheck(k, op, v, path):
    if not k or k in STRUCT or k in TAGS or k.startswith('event_target:') or k.startswith('var:') or k.startswith('USAR_') or k.startswith('USA_') or k.startswith('@') or re.fullmatch(r'[0-9.]+', k): return
    if k in EFFS or k in TRIGS or k in MODS: return
    if path and path[-1] in ('check_variable', 'clamp_temp_variable', 'clamp_variable'): return   # variable names: { var_name > 0 }
    if path and path[-1] == 'has_game_rule' and k in ('rule', 'option'): return
    # arguments of leader/party effects (as in vanilla's election events usa.6-12)
    if path and path[-1] in ('create_country_leader', 'set_party_name', 'add_country_leader_role', 'country_leader') and k in (
        'desc', 'expire', 'picture', 'traits', 'long_name', 'promote_leader', 'country_leader'): return
    if any(p in ('completion_reward','complete_effect','remove_effect','immediate','option','available','visible','trigger','limit','target_trigger','target_root_trigger') for p in path):
        err(f'unknown keyword {k} (in {"/".join(path[-2:])})')
for f, t in trees.items():
    if any(x in f for x in ('/national_focus/','/decisions/','/events/','/scripted_effects/','/scripted_triggers/','/on_actions/')):
        walk(t, kwcheck)

# ---- localisation
lockeys = set(); seen = {}
for lf in sorted(glob.glob(f'{MOD}/localisation/english/*.yml')):
    raw = open(lf, 'rb').read()
    if not raw.startswith(b'\xef\xbb\xbf'): err(f'{os.path.basename(lf)}: missing UTF-8 BOM')
    txt = raw.decode('utf-8-sig')
    if not txt.startswith('l_english:'): err(f'{os.path.basename(lf)}: must start with l_english:')
    for k in re.findall(r'^ ([A-Za-z0-9_.]+):\d* "', txt, re.M):
        if k in seen: err(f'duplicate loc key {k} in {os.path.basename(lf)} and {seen[k]}')
        seen[k] = os.path.basename(lf); lockeys.add(k)
need = set()
for fid in focuses: need |= {fid, fid + '_desc'}
for i in ideas: need.add(i)
for d in decisions: need |= {d, d + '_desc'}
for c in cats: need |= {c, c + '_desc'}
for d in dms: need.add(d)
for lt in ltraits: need.add(lt)
for o in opinions: need.add(o)
def tt(k, op, v, path):
    if k in ('custom_effect_tooltip','tooltip') and not isinstance(v, list): need.add(v)
    if k in ('title','desc','name','text') and isinstance(v, str) and re.match(r'usar\.\d+', v) and 'add_tech_bonus' not in path: need.add(v)
    if k == 'name' and path and path[-1] == 'add_named_threat': need.add(v)
for f, t in trees.items():
    if not any(x in f for x in VANILLA_COPY): walk(t, tt)

# ---- idea pictures, characters, advisor traits, subdoctrines
GFX = set()
for g in glob.glob(f'{GAME}/interface/**/*.gfx', recursive=True) + glob.glob(f'{MOD}/interface/**/*.gfx', recursive=True):
    GFX |= set(re.findall(r'name\s*=\s*"?(GFX_[A-Za-z0-9_]+)', open(g, encoding='utf-8', errors='ignore').read()))
for f in glob.glob(f'{MOD}/events/*.txt'):
    if f in copies: continue
    for pic in re.findall(r'^\s*picture = (GFX_\w+)', open(f, encoding='utf-8-sig').read(), re.M):
        if pic not in GFX: err(f'{os.path.basename(f)}: unknown event picture {pic}')
VAN_ADV = set()
for g in glob.glob(f'{GAME}/common/country_leader/*.txt'):
    VAN_ADV |= set(re.findall(r'^\t([A-Za-z0-9_]+) = \{', open(g, encoding='utf-8-sig', errors='ignore').read(), re.M))
adv_traits = set()
for f, t in trees.items():
    if '/country_leader/' in f:
        for k, _, v in t:
            if k == 'leader_traits': adv_traits |= {k2 for k2, _, _ in v}
for i in adv_traits: need |= {i}
for f, t in trees.items():
    if '/ideas/' in f:
        for _, _, cat in t[0][2]:
            for iid, _, body in cat:
                pic = next((b for a, _, b in body if a == 'picture'), None)
                if pic is None: err(f'idea {iid} has no picture')
                elif f'GFX_idea_{pic}' not in GFX: err(f'idea {iid}: no sprite GFX_idea_{pic}')
    elif '/characters/' in f:
        for cid, _, body in t[0][2]:
            need.add(next(b for a, _, b in body if a == 'name'))
            for a, _, b in body:
                if a == 'portraits':
                    for _, _, kind in b:
                        for _, _, spr in kind:
                            if spr.strip('"') not in GFX: err(f'{cid}: unknown portrait {spr}')
                if a == 'advisor':
                    for a2, _, b2 in b:
                        if a2 == 'traits':
                            for tr, _, _ in b2:
                                if tr not in adv_traits | VAN_ADV: err(f'{cid}: unknown advisor trait {tr}')
    elif '/doctrines/subdoctrines/' in f:
        for sid, _, body in t:
            for a, _, b in body:
                if a in ('name', 'description'): need.add(b)
                if a == 'track' and b not in TRACKS: err(f'{sid}: unknown track {b}')
                if a == 'icon' and b not in GFX: err(f'{sid}: unknown icon {b}')
                if a == 'rewards':
                    for rk, _, rb in b:
                        need.add(f'{sid}_{rk}')
                        modcheck(rb, f'{sid}.{rk}')
missing = sorted(need - lockeys)
print(f'focuses {len(focuses)}  ideas {len(ideas)}  decisions {len(decisions)}  events {len(events)}  scripted effects {len(seffects)}')
# technology files are parsed without BOM support: a BOM makes the game drop the whole file
for _f in glob.glob(f'{MOD}/common/technologies/*.txt'):
    if open(_f, 'rb').read(3) == b'\xef\xbb\xbf':
        err(f'{_f}: starts with a UTF-8 BOM (the game rejects technology files with one)')
# The game rejects a whole on_actions file that starts with a UTF-8 byte-order mark
# ("Unexpected token: \ufeffon_actions"); events and focus files tolerate one.
for f in glob.glob(f'{MOD}/common/on_actions/*.txt'):
    if open(f, 'rb').read(3) == b'\xef\xbb\xbf':
        err(f'{f}: starts with a UTF-8 BOM (the game will not load it)')
print('ERRORS:', len(errors)); [print('  ', e) for e in sorted(set(errors))]
print('MISSING LOC:', len(missing))
open('tools/missing_loc.txt','w').write('\n'.join(missing))

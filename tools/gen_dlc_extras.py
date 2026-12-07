"""American Renewal - DLC extras on existing focuses and decisions.

Each extra is an `if = { limit = { has_dlc = ... } ... }` block, so the base
game is unaffected. Uses vanilla effects only (the OSS operatives are
vanilla's own scripted effects in common/scripted_effects/USA_scripted_effects.txt).

Edits in place and idempotently (each block carries a `# DLC extra: <key>` tag):
  - the focus file (hand-written focuses)
  - tools/gen_military.py (generated focuses), so a regeneration keeps them
  - common/decisions/usar_intelligence.txt

Run from the session root:  python3 tools/gen_dlc_extras.py
"""
import re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from gen_designs import enc

MOD = 'usa_rework'
FOCUS_FILE = f'{MOD}/common/national_focus/usa_rework_focus.txt'
GEN_MIL = os.path.join(os.path.dirname(__file__), 'gen_military.py')
LAR, GDM = 'La Resistance', 'Gotterdammerung'

def lar(body):
    return f'if = {{ limit = {{ has_dlc = "{LAR}" }} {body} }}'
def lar_agency(body):
    return f'if = {{ limit = {{ has_dlc = "{LAR}" has_intelligence_agency = yes }} {body} }}'
def gdm(spec, value):
    return (f'if = {{ limit = {{ has_dlc = "{GDM}" }} '
            f'add_breakthrough_progress = {{ specialization = specialization_{spec} value = {value} }} }}')

FOCUS_EXTRAS = {
    # La Resistance: the OSS as an intelligence agency, with vanilla's historical OSS operatives
    'USAR_coordinator_of_information': [
        f'if = {{ limit = {{ has_dlc = "{LAR}" NOT = {{ has_intelligence_agency = yes }} }} '
        'create_intelligence_agency = { name = "Office of the Coordinator of Information" icon = GFX_intelligence_agency_logo_usa } }'],
    'USAR_office_of_strategic_services': [
        lar('add_ideas = office_of_strategic_services_lar USA_create_joe_savoldi_operative = yes USA_create_serge_obolensky_operative = yes'),
        lar_agency('upgrade_intelligence_agency = upgrade_commando_training')],
    'USAR_magic_purple': [lar_agency('upgrade_intelligence_agency = upgrade_decryption_boost')],
    'USAR_brusa_agreement': [lar_agency('upgrade_intelligence_agency = upgrade_crypto_strength')],
    'USAR_jedburgh_program': [lar('USA_create_rene_joyeuse_operative = yes')],
    # Gotterdammerung: breakthrough progress for the matching special-project specializations
    'USAR_uranium_committee': [gdm('nuclear', 0.5)],
    'USAR_manhattan_project': [gdm('nuclear', 1)],
    'USAR_radiation_laboratory': [gdm('air', 1)],       # radar is a special project (sp_air_radar)
    'USAR_jet_program': [gdm('air', 0.5)],
    'USAR_proximity_fuze': [gdm('naval', 0.5)],         # VT fuze special project
}
DECISION_EXTRAS = {
    ('common/decisions/usar_intelligence.txt', 'USAR_op_halyard'): [lar('USA_create_george_musulin_operative = yes')],
}

def tag(key, i): return f'# DLC extra: {key} {i}'

def insert_into_block(text, start, key, blocks, opener):
    """Insert blocks after `opener = {` that follows `start`, unless already tagged."""
    i = text.index(opener + ' = {', start)
    j = text.index('{', i) + 1
    # end of this block, to check idempotency inside it
    d = 1; k = j
    while d: d += (text[k] == '{') - (text[k] == '}'); k += 1
    seg = text[j:k]
    add = ''.join(f'\n\t\t\t{b}\t{tag(key, n)}' for n, b in enumerate(blocks) if tag(key, n) not in seg)
    return text[:j] + add + text[j:], bool(add)

def main():
    ft = open(FOCUS_FILE, encoding='utf-8-sig').read(); gt = open(GEN_MIL).read()
    changed = 0
    for fid, blocks in FOCUS_EXTRAS.items():
        m = re.search(r'\n\tfocus = \{\s*\n\t\tid = ' + fid + r'\b', ft)
        assert m, fid
        ft, did = insert_into_block(ft, m.end(), fid, blocks, 'completion_reward'); changed += did
        fm = re.search(r"F\('" + fid + r"',", gt)
        if fm:   # generated focus: keep the generator's table in step
            end = gt.index('\nF(', fm.end()) if '\nF(' in gt[fm.end():] else len(gt)
            seg = gt[fm.start():end]
            for n, b in enumerate(blocks):
                s = f'{b}\t{tag(fid, n)}'
                if repr(s) not in seg:
                    lb = seg.index('\n  [') + 4
                    seg = seg[:lb] + repr(s) + ', ' + seg[lb:]
            gt = gt[:fm.start()] + seg + gt[end:]
    open(FOCUS_FILE, 'w', encoding=enc(FOCUS_FILE)).write(ft); open(GEN_MIL, 'w').write(gt)
    for (path, did_), blocks in DECISION_EXTRAS.items():
        p = f'{MOD}/{path}'; t = open(p, encoding='utf-8-sig').read()
        m = re.search(r'\n\t' + did_ + r' = \{', t); assert m, did_
        t, did = insert_into_block(t, m.end(), did_, blocks, 'complete_effect'); changed += did
        open(p, 'w', encoding=enc(p)).write(t)
    print('DLC extras inserted:', changed)

if __name__ == '__main__':
    main()

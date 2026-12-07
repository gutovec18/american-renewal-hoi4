"""American Renewal - keep vanilla and DLC systems working with the U.S. tech twins.

The USA researches USAR_<id> twins instead of vanilla techs, so every vanilla
`has_tech = <id>` the USA can meet would fail for it: No Step Back tank
upgrades, Arms Against Tyranny MIOs, Gotterdammerung special projects,
La Resistance agency upgrades and operations, resource prospecting, faction
goals, AI templates and the shared scripted triggers/effects.

For the files listed in FILES this writes patched copies of the vanilla file
where every such check becomes
    OR = { has_tech = <id> has_tech = USAR_<id> }
which is unchanged for every other country (they can never own a USAR_ twin).
Vanilla USA focus checks that our tree replaced are mapped the same way
(FOCUS_MAP).

Run after tools/gen_tech.py, from the session root:  python3 tools/gen_compat.py
"""
import re, os, glob, sys
sys.path.insert(0, os.path.dirname(__file__))
from gen_designs import twins, enc

GAME = os.path.expanduser('~/Library/Application Support/Steam/steamapps/common/Hearts of Iron IV')
MOD = 'usa_rework'
HEADER = '# American Renewal: generated from the vanilla file by tools/gen_compat.py (tech/focus checks also accept the U.S. versions)\n'

FILES = [
    'common/units/equipment/upgrades/*.txt',                                      # No Step Back tank upgrades
    'common/military_industrial_organization/organizations/00_generic_organization.txt',  # Arms Against Tyranny
    'common/military_industrial_organization/organizations/USA_organization.txt',
    'common/special_projects/projects/*.txt',                                     # Gotterdammerung
    'common/intelligence_agency_upgrades/*.txt',                                  # La Resistance
    'common/operations/*.txt',
    'common/doctrines/subdoctrines/land/combat_support_subdoctrines.txt',
    'common/on_actions/07_nsb_on_actions.txt',
    'common/on_actions/14_sea_on_actions.txt',
    'common/ai_templates/templates_USA.txt',
    'common/ai_templates/generic.txt',
    'common/scripted_triggers/00_scripted_triggers.txt',
    'common/scripted_effects/00_scripted_effects.txt',
    'common/scripted_effects/SP_scripted_effects.txt',
    'common/scripted_effects/SS_scripted_effects.txt',
    'common/factions/goals/*.txt',
    'common/decisions/USA.txt',
    'common/decisions/resource_prospecting.txt',
    'common/scripted_localisation/00_scripted_localisation.txt',
    'events/NewsEvents.txt',
    'events/MTG_USA.txt',
]

# vanilla USA focus -> the American Renewal focus that stands for it
FOCUS_MAP = {
    'USA_main_battle_tanks': 'USAR_m3_lee',                   # Detroit Tank Arsenal (built for the M3)
    'USA_tank_destroyer_doctrine': 'USAR_seek_strike_destroy',
    'USA_department_of_defense': 'USAR_national_security_act',
}

def main():
    tw = twins()
    TECH = re.compile(r'\b(has_tech|is_researching_technology)(\s*=\s*)(\w+)\b')
    FOCUS = re.compile(r'\bhas_completed_focus(\s*=\s*)(\w+)\b')
    written, n_tech, n_focus = [], 0, 0
    for pat in FILES:
        paths = sorted(glob.glob(f'{GAME}/{pat}'))
        assert paths, pat
        for src in paths:
            raw = open(src, 'rb').read()
            bom = raw[:3] == b'\xef\xbb\xbf'
            text = raw.decode('utf-8-sig', errors='strict')
            # leave comments alone: patch code segments only
            out, cnt = [], [0, 0]
            for line in text.split('\n'):
                code, sep, comment = line.partition('#')
                def t(m):
                    if m.group(3) not in tw: return m.group(0)
                    cnt[0] += 1
                    return f'OR = {{ {m.group(1)} = {m.group(3)} {m.group(1)} = {tw[m.group(3)]} }}'
                def f(m):
                    if m.group(2) not in FOCUS_MAP: return m.group(0)
                    cnt[1] += 1
                    return f'OR = {{ has_completed_focus = {m.group(2)} has_completed_focus = {FOCUS_MAP[m.group(2)]} }}'
                code = FOCUS.sub(f, TECH.sub(t, code))
                out.append(code + sep + comment)
            if not (cnt[0] or cnt[1]): continue
            rel = src[len(GAME) + 1:]
            dst = f'{MOD}/{rel}'
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'w', encoding='utf-8-sig' if bom else 'utf-8').write(HEADER + '\n'.join(out))
            written.append(rel); n_tech += cnt[0]; n_focus += cnt[1]
    open(os.path.join(os.path.dirname(__file__), 'compat_files.txt'), 'w').write('\n'.join(written) + '\n')
    print(f'patched {len(written)} vanilla files: {n_tech} tech checks, {n_focus} focus checks')

if __name__ == '__main__':
    main()

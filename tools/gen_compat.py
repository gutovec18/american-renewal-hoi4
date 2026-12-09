"""American Renewal - keep vanilla and DLC systems working with the new focus tree.

Vanilla USA focus checks that our tree replaced are mapped to the
American Renewal focus that stands for them (FOCUS_MAP):
    OR = { has_completed_focus = <vanilla> has_completed_focus = <ours> }
Vanilla events that duplicate one of ours are switched off in the same
patched copies (EVENT_PATCHES). Only files with a change are written.

(The mod used to have a U.S.-only research tree; it was removed in 0.4.1 so
the mod works with tech mods. The USA now researches the vanilla techs, so
tech checks need no patching.)

Run from the session root:  python3 tools/gen_compat.py
"""
import re, os, glob, sys
sys.path.insert(0, os.path.dirname(__file__))
from gen_designs import enc

GAME = os.path.expanduser('~/Library/Application Support/Steam/steamapps/common/Hearts of Iron IV')
MOD = 'usa_rework'
HEADER = '# American Renewal: generated from the vanilla file by tools/gen_compat.py (vanilla focus checks also accept the American Renewal focuses)\n'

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
    'events/USA.txt',
]

# vanilla USA focus -> the American Renewal focus that stands for it
FOCUS_MAP = {
    'USA_main_battle_tanks': 'USAR_m3_lee',                   # Detroit Tank Arsenal (built for the M3)
    'USA_tank_destroyer_doctrine': 'USAR_seek_strike_destroy',
    'USA_department_of_defense': 'USAR_national_security_act',
}

# Vanilla events that duplicate one of ours: switched off for the USA in a patched copy.
# (file, exact vanilla text that must occur once, replacement)
EVENT_PATCHES = [
    # The Panay incident: our usar.21 tells the story; vanilla's hidden CHI event would also send
    # the USA panay_incident.2 (and its JAP follow-ups). The world news (news.334) still fires.
    ('events/MTG_USA.txt',
     '\t\t\tUSA = {\n\t\t\t\tcountry_event = { id = panay_incident.2 days = 1 }\n\t\t\t}\n',
     '\t\t\t# American Renewal: the USA gets its own Panay event (usar.21)\n'
     '\t\t\t# USA = { country_event = { id = panay_incident.2 days = 1 } }\n'),
    # Roosevelt's death: our usar.902 (Warm Springs) kills him and swears in the chosen successor.
    # Vanilla usa.13 fires for a 1939-start USA (it has the vanilla new_deal idea) and would kill
    # the president a second time.
    ('events/USA.txt',
     '\tid = usa.13\n',
     '\tid = usa.13\n\t# American Renewal: Roosevelt dies in usar.902 instead\n'),
    ('events/USA.txt',
     '\ttrigger = {\n\t\ttag = USA\n\t\tdate > 1945.3.29\n',
     '\ttrigger = {\n\t\talways = no\t# American Renewal: see usar.902\n\t\ttag = USA\n\t\tdate > 1945.3.29\n'),
]

def main():
    tw = {}   # no U.S. tech twins any more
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
            out, cnt, n_patch = [], [0, 0], 0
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
            rel = src[len(GAME) + 1:]
            for f_, old, new in EVENT_PATCHES:
                if f_ != rel: continue
                joined = '\n'.join(out)
                assert joined.count(old) == 1, f'{rel}: patch text found {joined.count(old)} times (game update?)'
                out = joined.replace(old, new).split('\n'); n_patch += 1
            if not (cnt[0] or cnt[1] or n_patch): continue
            dst = f'{MOD}/{rel}'
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'w', encoding='utf-8-sig' if bom else 'utf-8').write(HEADER + '\n'.join(out))
            written.append(rel); n_tech += cnt[0]; n_focus += cnt[1]
    open(os.path.join(os.path.dirname(__file__), 'compat_files.txt'), 'w').write('\n'.join(written) + '\n')
    print(f'patched {len(written)} vanilla files: {n_tech} tech checks, {n_focus} focus checks')

if __name__ == '__main__':
    main()

"""American Renewal - the USA on the new-game (bookmark) screen.

The bookmark screen lists a country's description, a few national spirits and
three focuses. Vanilla lists vanilla focuses (which this tree replaces) and the
fixed Great Depression spirit (which this mod swaps for a dynamic modifier).

Writes:
  - common/bookmarks/<file>.txt: copies of the vanilla bookmarks with only the
    USA entry changed (a bookmark file cannot be patched in part)
  - common/ideas/usar_ideas_preview.txt: two display-only spirits that mirror the
    starting values of the Great Depression and Political Climate dynamic
    modifiers (the screen can only show ideas; nothing ever adds these)
  - localisation/english/replace/usar_bookmarks_l_english.yml: the descriptions

Run from the session root:  python3 tools/gen_bookmarks.py
"""
import os, re

GAME = os.path.expanduser('~/Library/Application Support/Steam/steamapps/common/Hearts of Iron IV')
MOD = 'usa_rework'
HEADER = '# American Renewal: generated from the vanilla file by tools/gen_bookmarks.py (only the USA entry differs)\n'

ENTRIES = {
    'the_gathering_storm': dict(
        desc='USA_GATHERING_STORM_DESC',
        ideas=['home_of_the_free', 'undisturbed_isolation', 'USAR_preview_great_depression', 'USAR_preview_political_climate'],
        focuses=['USAR_fireside_chats', 'USAR_arsenal_of_democracy', 'USAR_manhattan_project']),
    'blitzkrieg': dict(
        desc='USA_BLITZKRIEG_DESC',
        ideas=['home_of_the_free', 'new_deal', 'USAR_moral_embargo', 'USAR_preview_great_depression_1939', 'USAR_preview_political_climate_1939'],
        focuses=['USAR_cash_and_carry', 'USAR_lend_lease_act', 'USAR_selective_service_act']),
}

# start values: USAR_init_meters sets depression 100, intervention 10, congress 60 (1939: 70, 25, 45);
# the formulas are in USAR_update_meters (common/scripted_effects/usar_scripted_effects.txt)
PREVIEW_IDEAS = '''ideas = {
	country = {
		# Display-only: shown on the new-game screen. Nothing adds these; in game the
		# same effects come from the USAR_great_depression_dm and USAR_political_climate_dm
		# dynamic modifiers, which change with the meters.
		USAR_preview_great_depression = {
			picture = usa_great_depression_3
			allowed = { always = no }
			modifier = {
				stability_factor = -0.25
				political_power_gain = -0.25
				consumer_goods_factor = 0.4
				production_speed_buildings_factor = -0.2
				conscription_factor = -0.3
				local_resources_factor = -0.15
			}
		}
		USAR_preview_political_climate = {
			picture = generic_democratic_drift_bonus
			allowed = { always = no }
			modifier = {
				war_support_factor = -0.12
				political_power_gain = 0.04
			}
		}
		USAR_preview_great_depression_1939 = {
			picture = usa_great_depression_3
			allowed = { always = no }
			modifier = {
				stability_factor = -0.175
				political_power_gain = -0.175
				consumer_goods_factor = 0.28
				production_speed_buildings_factor = -0.14
				conscription_factor = -0.21
				local_resources_factor = -0.105
			}
		}
		USAR_preview_political_climate_1939 = {
			picture = generic_democratic_drift_bonus
			allowed = { always = no }
			modifier = {
				war_support_factor = -0.075
				political_power_gain = -0.02
			}
		}
	}
}
'''

LOC = '''l_english:
 USAR_preview_great_depression:0 "The Great Depression"
 USAR_preview_great_depression_desc:0 "A quarter of the workforce was out of work in 1933, and recovery is still fragile. In game this spirit changes with the §YDepression§! meter in the American Politics decisions: the New Deal brings it down, but only rearmament and war production can end it."
 USAR_preview_political_climate:0 "The Political Climate"
 USAR_preview_great_depression_1939:0 "$USAR_preview_great_depression$"
 USAR_preview_great_depression_1939_desc:0 "$USAR_preview_great_depression_desc$"
 USAR_preview_political_climate_1939:0 "$USAR_preview_political_climate$"
 USAR_preview_political_climate_1939_desc:0 "$USAR_preview_political_climate_desc$"
 USAR_preview_political_climate_desc:0 "Public opinion on intervention and the mood of Congress. In game this spirit changes with the §YIntervention§! and §YCongress§! meters."
'''

DESC = '''l_english:
 USA_GATHERING_STORM_DESC:0 "Roosevelt's New Deal has pulled the country back from the edge, but the Depression is not over. Millions are still out of work, the Supreme Court is striking down the New Deal's laws, and Congress has written neutrality into law to keep America out of any foreign war.\\n\\nWhile Germany rearms and Japan presses into China, the United States has a small army and almost no war industry. To become the Arsenal of Democracy, Roosevelt must first win over Congress and a public that wants no part of another European war. Watch the §YDepression§!, §YIntervention§! and §YCongress§! meters in the American Politics decisions."
 USA_BLITZKRIEG_DESC:0 "Munich has bought Europe a few months, and the recession of 1937 has shown how fragile the recovery is. Roosevelt is asking Congress for rearmament, but the Neutrality Acts still forbid arming any nation at war.\\n\\nIf war comes, America will have to decide how far it will go: Cash and Carry, Lend-Lease, and at last the draft. Watch the §YDepression§!, §YIntervention§! and §YCongress§! meters in the American Politics decisions."
'''

def main():
    os.makedirs(f'{MOD}/common/bookmarks', exist_ok=True)
    for name, e in ENTRIES.items():
        raw = open(f'{GAME}/common/bookmarks/{name}.txt', 'rb').read()
        bom = raw[:3] == b'\xef\xbb\xbf'
        t = raw.decode('utf-8-sig')
        m = re.search(r'\n(\t+)"?USA"?\s*=\s*\{', t)
        assert m, name
        i = m.end(); d = 1
        while d: d += (t[i] == '{') - (t[i] == '}'); i += 1
        ind = m.group(1)
        version = re.search(r'version\s*=\s*(\w+)', t[m.end():i]).group(1)
        block = (f'\n{ind}"USA"={{\t# American Renewal\n'
                 f'{ind}\thistory = "{e["desc"]}"\n{ind}\tideology = democratic\n{ind}\tversion = {version}\n'
                 f'{ind}\tideas = {{\n' + ''.join(f'{ind}\t\t{x}\n' for x in e['ideas']) + f'{ind}\t}}\n'
                 f'{ind}\tfocuses = {{\n' + ''.join(f'{ind}\t\t{x}\n' for x in e['focuses']) + f'{ind}\t}}\n{ind}}}')
        t = t[:m.start()] + block + t[i:]
        open(f'{MOD}/common/bookmarks/{name}.txt', 'w', encoding='utf-8-sig' if bom else 'utf-8').write(HEADER + t)
    open(f'{MOD}/common/ideas/usar_ideas_preview.txt', 'w', encoding='utf-8').write(PREVIEW_IDEAS)
    os.makedirs(f'{MOD}/localisation/english/replace', exist_ok=True)
    open(f'{MOD}/localisation/english/replace/usar_bookmarks_l_english.yml', 'w', encoding='utf-8-sig').write(DESC)
    open(f'{MOD}/localisation/english/usar_preview_l_english.yml', 'w', encoding='utf-8-sig').write(LOC)
    # every listed focus and idea must exist
    ft = open(f'{MOD}/common/national_focus/usa_rework_focus.txt', encoding='utf-8-sig').read()
    for e in ENTRIES.values():
        for f in e['focuses']: assert re.search(r'id = ' + f + r'\b', ft), f
    print('bookmarks written:', ', '.join(ENTRIES))

if __name__ == '__main__':
    main()

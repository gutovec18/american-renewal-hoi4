"""American Renewal - one Congress: vanilla's House/Senate seats feed the Congress meter,
and the Congress decisions are the mod's own.

Every vanilla effect that changes Congress seats (lobbying decisions, the
elections, USA_return_majority, USA_flip_support, state changes) ends by calling
USA_recalc_congress_icon_frames. This writes a copy of the vanilla
common/scripted_effects/USA_scripted_effects.txt where that effect also sets the
Congress meter from the seats (USAR_congress_from_seats, in
common/scripted_effects/usar_scripted_effects.txt). The other direction, the meter
moving the seats, is USAR_congress_to_seats, called by USAR_update_meters.

The Congress decision category (vanilla's USA_congress, with its House and
Senate panel) is the one place for Congress: this also writes
common/decisions/usar_congress.txt (DECISIONS below) and a cut-down copy of
common/decisions/MTG_congress.txt that drops vanilla's lobbying, budget and
statehood decisions. Vanilla's event-driven
"invest in a senator's state" missions and the Civil War readmission decision
are kept as they are, copied from the vanilla file. Statehood for Alaska and
Hawaii is a focus (USAR_statehood, tools/gen_postwar.py).

Run from the session root:  python3 tools/gen_congress.py
"""
import os, re

GAME = os.path.expanduser('~/Library/Application Support/Steam/steamapps/common/Hearts of Iron IV')
MOD = 'usa_rework'
REL = 'common/scripted_effects/USA_scripted_effects.txt'
HEADER = '# American Renewal: generated from the vanilla file by tools/gen_congress.py (Congress seats feed the Congress meter)\n'
HOOK = '''	if = {	# American Renewal: the seats and the Congress meter are one value
		limit = {
			original_tag = USA
			has_variable = USAR_congress
			NOT = { has_country_flag = USAR_congress_syncing }
		}
		USAR_congress_from_seats = yes
	}
'''

KEEP = ['USA_invest_in_state_factory', 'USA_invest_in_state_arms_factory', 'USA_invest_in_state_dockyard',
        'USA_invest_in_state_infrastructure', 'USA_readmit_state']   # vanilla decisions that stay

# id, icon, name, description, body
DECISIONS = [
    ('USAR_whip_the_votes', 'generic_political_discourse', "Whip the Votes",
     "The White House works the phones: Jim Farley's patronage list, Harry Hopkins' projects and a personal call from the President.",
     """cost = 50
		days_re_enable = 90
		available = { check_variable = { USAR_congress < 95 } }
		complete_effect = { USAR_congress_up_10 = yes }
		ai_will_do = {
			factor = 1
			modifier = { factor = 0 check_variable = { USAR_congress > 60 } }
		}"""),
    ('USAR_federal_patronage', 'generic_political_discourse', "Federal Patronage",
     "Postmasterships, judgeships and WPA jobs go to the friends of friendly congressmen. It costs the administration attention for weeks, but it builds loyalty that lasts.",
     """cost = 25
		days_remove = 60
		days_re_enable = 120
		available = { check_variable = { USAR_congress < 95 } }
		modifier = { political_power_gain = -0.25 }
		remove_effect = { USAR_congress_up_10 = yes }
		ai_will_do = {
			factor = 1
			modifier = { factor = 0 check_variable = { USAR_congress > 55 } }
		}"""),
    ('USAR_pork_barrel', 'ger_mefo_bills', "Pork-Barrel Projects",
     "A dam in Tennessee, a post office in Kansas, a harbour in Maine: every member wants something to cut a ribbon on before the next election.",
     """cost = 15
		days_remove = 90
		days_re_enable = 180
		available = { check_variable = { USAR_congress < 95 } }
		modifier = { consumer_goods_factor = 0.05 }
		remove_effect = {
			USAR_congress_up_10 = yes
			USAR_build_infrastructure_random = yes
		}
		ai_will_do = {
			factor = 1
			modifier = { factor = 0 check_variable = { USAR_congress > 55 } }
		}"""),
    ('USAR_southern_bargain', 'generic_political_discourse', "Bargain with the Southern Democrats",
     "The Southern committee chairmen will deliver their votes, at a price: the administration stays away from the anti-lynching bill and lets the Jim Crow South alone. Roosevelt paid that price more than once.",
     """cost = 25
		days_re_enable = 365
		available = { check_variable = { USAR_congress < 60 } }
		complete_effect = {
			USAR_congress_up_15 = yes
			add_stability = -0.03
		}
		ai_will_do = {
			factor = 1
			modifier = { factor = 0 check_variable = { USAR_congress > 45 } }
		}"""),
    ('USAR_bipartisan_cabinet', 'generic_political_discourse', "A Bipartisan Cabinet",
     "In June 1940 Roosevelt named two Republicans to run the armed services: Henry Stimson at War and Frank Knox at the Navy. Rearmament is now everyone's program.",
     """cost = 50
		fire_only_once = yes
		visible = {
			OR = {
				date > 1939.9.1
				threat > 0.4
			}
		}
		complete_effect = {
			USAR_congress_up_15 = yes
			USAR_intervention_up_5 = yes
		}
		ai_will_do = { factor = 1 }"""),
    ('USAR_defense_appropriations', 'generic_industry', "Defense Appropriations",
     "With a working majority the administration can ask for real money: billions for aircraft, ships and laboratories. Every appropriation spends some of the goodwill that passed it.",
     """cost = 50
		days_remove = 180
		days_re_enable = 365
		available = { check_variable = { USAR_congress > 49 } }
		modifier = {
			industrial_capacity_factory = 0.05
			research_speed_factor = 0.05
		}
		remove_effect = { USAR_congress_down_5 = yes }
		ai_will_do = {
			factor = 1
			modifier = { factor = 0 check_variable = { USAR_congress < 55 } }
		}"""),
    ('USAR_truman_committee', 'generic_industry', "The Truman Committee",
     "Senator Harry Truman drives 30,000 miles around army camps and defense plants, and finds waste everywhere. His Special Committee to Investigate the National Defense Program saves billions and makes his name.",
     """cost = 35
		fire_only_once = yes
		visible = { date > 1941.3.1 }
		days_remove = 365
		modifier = {
			production_factory_efficiency_gain_factor = 0.05
			consumer_goods_factor = -0.02
		}
		complete_effect = { USAR_congress_up_5 = yes }
		ai_will_do = { factor = 1 }"""),
    ('USAR_midterm_campaign', 'generic_political_discourse', "Campaign for the Midterms",
     "Every seat in the House and a third of the Senate are on the ballot in November. The President can stump for his candidates, or try to purge the ones who voted against him.",
     """cost = 50
		days_re_enable = 150
		visible = {
			OR = {
				AND = { date > 1938.7.1 date < 1938.11.8 }
				AND = { date > 1942.7.1 date < 1942.11.3 }
				AND = { date > 1946.7.1 date < 1946.11.5 }
				AND = { date > 1950.7.1 date < 1950.11.7 }
			}
		}
		available = { check_variable = { USAR_congress < 95 } }
		complete_effect = { USAR_congress_up_10 = yes }
		ai_will_do = { factor = 1 }"""),
]

CATEGORY_DESC = ("Congressional support: §Y[?USAR_congress|0]§!/100 (Senate §Y[?senators_support|0]§!/[?senators_total|0], "
                 "House §Y[?representatives_support|0]§!/[?representatives_total|0]). Many laws need a working majority (§Y50+§!); "
                 "focuses, events and elections move it, and so do the decisions below.")

def vanilla_blocks(text, ids):
    out = []
    for d in ids:
        m = re.search(r'\n\t' + d + r' = \{', text)
        assert m, d
        i = m.end(); depth = 1
        while depth: depth += (text[i] == '{') - (text[i] == '}'); i += 1
        out.append('\t' + text[m.start() + 2:i])
    return out

def write_decisions():
    van = open(f'{GAME}/common/decisions/MTG_congress.txt', encoding='utf-8-sig').read()
    # vanilla's file, cut down to the decisions that stay (same name, so it replaces the vanilla file)
    open(f'{MOD}/common/decisions/MTG_congress.txt', 'w', encoding='utf-8').write(
        '# American Renewal: generated from the vanilla file by tools/gen_congress.py (only the state investment missions and the Civil War readmission are kept)\n'
        'USA_congress = {\n' + '\n\n'.join(vanilla_blocks(van, KEEP)) + '\n}\n')
    # the mod's decisions, in the same category
    mine = [f'\t{i} = {{\n\t\ticon = {icon}\n\t\t{body}\n\t}}' for i, icon, _, _, body in DECISIONS]
    open(f'{MOD}/common/decisions/usar_congress.txt', 'w', encoding='utf-8').write(
        '# GENERATED by tools/gen_congress.py - the Congress decisions (vanilla category USA_congress)\n'
        'USA_congress = {\n' + '\n\n'.join(mine) + '\n}\n')
    q = lambda t: t.replace('"', '\\"')
    loc = ['l_english:', ' # GENERATED by tools/gen_congress.py']
    for i, _, name, desc, _ in DECISIONS:
        loc += [f' {i}:0 "{q(name)}"', f' {i}_desc:0 "{q(desc)}"']
    open(f'{MOD}/localisation/english/usar_congress_l_english.yml', 'w', encoding='utf-8-sig').write('\n'.join(loc) + '\n')
    rep = ['l_english:', ' # GENERATED by tools/gen_congress.py - the Congress category shows the mod\'s Congress meter',
           f' USA_congress_desc:0 "{q(CATEGORY_DESC)}"']
    os.makedirs(f'{MOD}/localisation/english/replace', exist_ok=True)
    open(f'{MOD}/localisation/english/replace/usar_congress_replace_l_english.yml', 'w', encoding='utf-8-sig').write('\n'.join(rep) + '\n')
    print(f'Congress decisions: {len(DECISIONS)} new, {len(KEEP)} kept from vanilla')

def main():
    write_decisions()
    raw = open(f'{GAME}/{REL}', 'rb').read()
    bom = raw[:3] == b'\xef\xbb\xbf'
    t = raw.decode('utf-8-sig')
    key = '\nUSA_recalc_congress_icon_frames = {'
    assert t.count(key) == 1
    i = t.index(key) + len(key); d = 1
    while d: d += (t[i] == '{') - (t[i] == '}'); i += 1
    end = i - 1                                   # the block's closing brace
    t = t[:end] + HOOK + t[end:]
    os.makedirs(os.path.dirname(f'{MOD}/{REL}'), exist_ok=True)
    open(f'{MOD}/{REL}', 'w', encoding='utf-8-sig' if bom else 'utf-8').write(HEADER + t)
    print('Congress hook written:', REL)

if __name__ == '__main__':
    main()

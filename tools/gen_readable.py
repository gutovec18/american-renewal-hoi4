"""Make focus and decision requirements and focus names readable.

Run after every generator that writes focuses or decisions (and after focus_layout).

1. Requirements: inside every `available = { ... }` block of the focus file and of our decision files,
   script checks that the game would print raw (variables, flags, state controllers, scripted triggers)
   are wrapped in a custom_trigger_tooltip with a plain sentence, for example
   "Interventionist sentiment is at least 30 (now 15)" or "Saipan (the Marianas) is held by us or an ally".
   Idempotent: wrappers this tool wrote before (tooltip = USAR_req_...) are removed and rebuilt.
   A flag or variable without a text below stops the script, so a new requirement can't slip through raw.
2. Plain names: minor focuses get a name that says what they do. The historical name heads the
   description in yellow, and the historical description follows unchanged. Major, well-known focuses
   and named equipment keep their historical names. Written to localisation/english/replace/, which
   overrides the names in the generated and hand-written loc files.
"""
import glob
import re

MOD = 'usa_rework'
FOCUS_FILE = f'{MOD}/common/national_focus/usa_rework_focus.txt'
REQ_LOC = f'{MOD}/localisation/english/usar_requirements_l_english.yml'
NAME_LOC = f'{MOD}/localisation/english/replace/usar_focus_names_replace_l_english.yml'

# variable -> (label, show the current value)
VARS = {
    'USAR_intervention': ('Interventionist sentiment', True),
    'USAR_congress': ('Congressional support', True),
    'USAR_mobilization': ('War mobilization', True),
    'USAR_depression': ('Great Depression severity', True),
    'USAR_eto_bombers': ('Heavy bomber strength in England', True),
    'USAR_pac_bombers': ('B-29 strength in the Pacific', True),
}

FLAGS = {
    'USAR_einstein_letter': "Einstein's letter has reached the President (October 1939)",
    'USAR_china_intervened': 'China has entered the Korean War',
    'USAR_fat_man': '§YFat Man§! is ready',
    'USAR_little_boy': '§YLittle Boy§! is ready',
    'USAR_hiroshima': 'Hiroshima has been bombed',
    'USAR_husky': 'Operation §YHusky§! (Sicily) has been launched',
    'USAR_torch': 'Operation §YTorch§! (North Africa) has been launched',
    'USAR_inchon': 'The §YInchon§! landing has succeeded',
    'USAR_pusan_held': 'The §YPusan Perimeter§! has held',
    'USAR_jackson_prosecutor': 'A chief prosecutor has been appointed',
    'USAR_london_charter': 'The §YLondon Charter§! has been signed',
    'USAR_nuremberg_venue': '§YNuremberg§! has been chosen for the trial',
    'USAR_no_mass_removal': 'We refused the mass removal of Japanese Americans',
    'USAR_overlord_launched': 'Operation §YOverlord§! has been launched',
    'USAR_pac_forager': 'Operation §YForager§! (the Marianas) has been launched',
    'USAR_pac_iceberg': 'Operation §YIceberg§! (Okinawa) has been launched',
    'USAR_pac_midway_done': 'The Battle of §YMidway§! has been fought',
    'USAR_japan_surrendered': 'Japan has §Ysurrendered§!',
    'USAR_potsdam': 'The §YPotsdam Declaration§! has been issued',
    'USAR_rationing': 'Rationing is in force (focus §YPrice Controls and Rationing§!)',
}
NOT_FLAGS = {
    'USAR_eto_stood_down': 'The bomber crews in England have rested since their last raid (§Y14§! days)',
    'USAR_pac_stood_down': 'The B-29 crews have rested since their last raid (§Y14§! days)',
    'USAR_overlord_launched': 'Operation §YOverlord§! has not been launched yet',
    'USAR_surrender_pending': 'Japan is not already weighing surrender',
}
STATES = {
    15: 'Normandy', 463: 'Alaska', 526: 'Okinawa', 528: 'Kitakyūshū (Nagasaki)', 529: "San'yo (Hiroshima)",
    629: 'Hawaii', 633: 'The Marshall Islands', 634: 'The Solomon Islands', 639: 'The Gilbert Islands',
    645: 'Iwo Jima', 646: 'Saipan (the Marianas)', 737: 'Bismarck (Rabaul)',
}
SPECIAL = {
    # exact script -> (key, text)
    'USAR_japan_will_surrender = yes': ('USAR_req_japan_will_surrender_tt',
        'The §YMarianas§!, §YIwo Jima§! and §YOkinawa§! are in Allied hands and both bombs have fallen'),
    'USAR_germany_defeated = yes': ('USAR_req_germany_defeated_tt', 'Germany has been defeated'),
    'NOT = { check_variable = { USAR_bond_drives > 7 } }': ('USAR_req_bond_drives_le8_tt',
        'Fewer than §Y8§! war loan drives have been held (so far §Y[?USAR_bond_drives|0]§!)'),
    'FROM = { check_variable = { USAR_ll_received > 4 } }': ('USAR_req_ll_received_5_tt',
        'This country has received at least §Y5§! Lend-Lease shipments from us'),
}

RENAME = {
    # Politics
    'USAR_pack_the_court': 'Pack the Supreme Court',
    'USAR_executive_reorganization': 'Strengthen the Presidency',
    'USAR_party_purge': 'Purge the Conservative Democrats',
    'USAR_hatch_act': 'Take Politics out of Relief',
    'USAR_expand_the_fbi': 'FBI Counter-Espionage',
    'USAR_executive_order_8802': 'Ban Discrimination in Defense Plants',
    'USAR_office_of_war_information': 'Wartime Propaganda',
    # New Deal
    'USAR_works_progress_administration': 'Public Works: Roads and Bridges',
    'USAR_civilian_conservation_corps': 'Conservation Camps for Young Men',
    'USAR_rural_electrification': 'Electrify Rural America',
    'USAR_shelterbelt_project': 'Hold Back the Dust Bowl',
    'USAR_fair_labor_standards_act': 'Minimum Wage and the 40-Hour Week',
    'USAR_grand_coulee_dam': 'Dam the Columbia River',
    'USAR_national_housing_act': 'Public Housing',
    # Industry and resources
    'USAR_industrial_mobilization_plan': 'Plan for Industrial Mobilization',
    'USAR_metals_reserve_company': 'Stockpile Strategic Metals',
    'USAR_synthetic_rubber_program': 'Synthetic Rubber Plants',
    'USAR_petroleum_administration': 'Coordinate Oil Production',
    'USAR_rubber_survey_committee': 'Solve the Rubber Crisis',
    'USAR_dow_magnesium': 'Light Metals for Aircraft',
    'USAR_big_inch_pipelines': 'Oil Pipelines to the East Coast',
    'USAR_national_defense_advisory_commission': 'Mobilize Industry for Defense',
    'USAR_office_of_production_management': 'Coordinate Defense Production',
    'USAR_defense_plant_corporation': 'Government-Built Defense Plants',
    'USAR_cost_plus_contracts': 'Guaranteed-Profit Contracts',
    'USAR_supply_priorities_board': 'Allocate Scarce Materials',
    'USAR_war_labor_board': 'The No-Strike Pledge',
    'USAR_controlled_materials_plan': 'Ration Steel, Copper and Aluminium',
    'USAR_war_manpower_commission': 'Mobilize the Workforce',
    'USAR_office_of_price_administration': 'Price Controls and Rationing',
    'USAR_women_in_industry': 'Women in the Factories',
    'USAR_bracero_program': 'Mexican Farm Workers',
    'USAR_office_of_war_mobilization': 'Total Economic Mobilization',
    'USAR_kaiser_shipyards': 'West Coast Shipyards',
    'USAR_retool_detroit': 'Convert the Car Plants',
    'USAR_aircraft_belt': 'California Aircraft Plants',
    'USAR_liberty_ships': 'Mass-Produced Cargo Ships',
    'USAR_detroit_tank_arsenal': 'A Tank Arsenal in Detroit',
    'USAR_willow_run': 'A Bomber Assembly Line',
    'USAR_b29_program': 'Very Heavy Bomber Program',
    'USAR_higgins_boats': 'Landing Craft',
    'USAR_deuce_and_a_half': 'Army Trucks',
    'USAR_victory_ships': 'Faster Cargo Ships',
    # Foreign policy
    'USAR_quarantine_speech': 'Quarantine the Aggressors',
    'USAR_moral_embargo': 'Moral Embargo on Japan',
    'USAR_declaration_of_panama': 'A Hemisphere Security Zone',
    'USAR_scrap_metal_embargo': 'Scrap Metal Embargo on Japan',
    'USAR_act_of_havana': 'Hemisphere Defense Pact',
    'USAR_flying_tigers': 'Volunteer Pilots for China',
    'USAR_oil_embargo': 'Oil Embargo on Japan',
    'USAR_lend_lease_act': 'Lend-Lease',
    # Army
    'USAR_protective_mobilization_plan': 'Army Mobilization Plan',
    'USAR_triangular_division': 'Streamline the Division',
    'USAR_fort_sill_fire_direction': 'Artillery Fire Direction',
    'USAR_louisiana_maneuvers': 'Large-Scale Maneuvers',
    'USAR_time_on_target': 'Massed Artillery Fire',
    'USAR_army_ground_forces': 'Centralize Army Training',
    'USAR_army_service_forces': 'Army Supply Command',
    'USAR_airborne_test_platoon': 'Paratrooper Experiments',
    'USAR_combat_infantryman_badge': 'Honor the Infantry',
    'USAR_airborne_divisions': 'Airborne Divisions',
    'USAR_replacement_system': 'Individual Replacements',
    'USAR_red_ball_express': 'Truck Supply Convoys',
    # High command
    'USAR_little_black_book': 'Pick New Commanders',
    'USAR_desert_training_center': 'Desert Armor Training',
    'USAR_divided_pacific_command': 'Two Pacific Commands',
    # Armor
    'USAR_seek_strike_destroy': 'Tank Destroyer Doctrine',
    'USAR_light_armored_division': 'Lighter Armored Divisions',
    'USAR_hedgerow_cutters': 'Hedgerow Cutters',
    'USAR_zebra_mission': 'Rush Heavy Tanks to Europe',
    # Air
    'USAR_civilian_pilot_training': 'Train Civilian Pilots',
    'USAR_awpd1': 'Plan the Air War',
    'USAR_combat_box': 'Bomber Formation Tactics',
    'USAR_p51_mustang': 'The P-51 Mustang',
    # Navy
    'USAR_naval_act_of_1938': 'Naval Expansion Act',
    'USAR_fleet_problems': 'Fleet Exercises',
    'USAR_fleet_marine_force': 'Amphibious Marines',
    'USAR_seabees': 'Naval Construction Battalions',
    'USAR_thach_weave': 'Carrier Fighter Tactics',
    'USAR_amtracs': 'Amphibious Tractors',
    'USAR_combat_information_center': 'Radar Plotting Rooms',
    'USAR_fleet_train': 'Mobile Fleet Supply',
    # Science and the bomb
    'USAR_national_defense_research_committee': 'Organize Defense Research',
    'USAR_radiation_laboratory': 'Radar Laboratory',
    'USAR_osrd': 'Mobilize American Science',
    'USAR_silverplate': 'Modify B-29s for the Bomb',
    'USAR_project_alberta': 'Prepare the Tinian Base',
    'USAR_interim_committee': 'Advise on Using the Bomb',
    # Intelligence
    'USAR_coordinator_of_information': 'Found an Intelligence Service',
    'USAR_station_hypo': 'Break the Japanese Naval Code',
    'USAR_magic_purple': 'Break the Japanese Diplomatic Code',
    'USAR_brusa_agreement': 'Share Codebreaking with Britain',
    'USAR_jedburgh_program': 'Train Resistance Teams',
    # Postwar
    'USAR_dumbarton_oaks': 'Plan the United Nations',
    'USAR_un_headquarters': 'Host the UN in New York',
    'USAR_bring_the_boys_home': 'Bring the Boys Home',
    'USAR_panmunjom': 'Armistice in Korea',
}


def close(t, i):
    """Index just past the brace that closes the block opened before i."""
    d = 1
    while d:
        d += (t[i] == '{') - (t[i] == '}')
        i += 1
    return i


def unwrap(s):
    """Remove wrappers this tool wrote earlier."""
    while True:
        m = re.search(r'custom_trigger_tooltip = \{ tooltip = USAR_req_\w+ ', s)
        if not m:
            return s
        end = close(s, s.index('{', m.start()) + 1)
        s = s[:m.start()] + s[m.end():end - 2] + s[end:]


class Req:
    def __init__(self):
        self.loc = {}
        self.done = []   # finished wrappers, held out of the text so later patterns can't match inside them

    def wrap(self, key, text, script):
        if key in self.loc and self.loc[key] != text:
            raise SystemExit(f'tooltip key clash: {key}')
        self.loc[key] = text
        self.done.append(f'custom_trigger_tooltip = {{ tooltip = {key} {script} }}')
        return f'@WRAP{len(self.done) - 1}@'

    def var(self, name, op, n, negated=False):
        if name not in VARS:
            raise SystemExit(f'no text for variable {name}')
        label, now = VARS[name]
        if negated:  # NOT = { x > n }  ->  x <= n
            rel, shown, tag = 'at most', n, 'le'
        elif op == '>':
            rel, shown, tag = 'at least', n + 1, 'ge'
        else:
            rel, shown, tag = 'below', n, 'lt'
        text = f'{label} is {rel} §Y{shown}§!' + (f' (now §Y[?{name}|0]§!)' if now else '')
        return f'USAR_req_{name[5:]}_{tag}{shown}_tt', text

    def block(self, s):
        """Rewrite one available = { } body, skipping existing hand-written custom_trigger_tooltips."""
        s = unwrap(s)
        keep = []

        def hold(m):
            end = close(s, s.index('{', m.start()) + 1)
            keep.append(s[m.start():end])
            return end

        # protect hand-written custom tooltips
        out, i = '', 0
        for m in re.finditer(r'custom_trigger_tooltip = \{', s):
            if m.start() < i:
                continue
            out += s[i:m.start()] + f'@KEEP{len(keep)}@'
            i = hold(m)
        s = out + s[i:]

        for script, (key, text) in SPECIAL.items():
            s = s.replace(script, self.wrap(key, text, script))
        s = re.sub(r'NOT = \{ has_country_flag = (\w+) \}', self._not_flag, s)
        s = re.sub(r'has_country_flag = \{ flag = (\w+) days > (\d+) \}', self._flag_days, s)
        s = re.sub(r'has_country_flag = (USAR_\w+)', self._flag, s)
        s = re.sub(r'NOT = \{ check_variable = \{ (USAR_\w+) > (\d+) \} \}',
                   lambda m: self.wrap(*self.var(m.group(1), '>', int(m.group(2)), True), m.group(0)), s)
        s = re.sub(r'check_variable = \{ (USAR_\w+) ([<>]) (\d+) \}',
                   lambda m: self.wrap(*self.var(m.group(1), m.group(2), int(m.group(3))), m.group(0)), s)
        s = re.sub(r'\b(\d+) = \{ controller = \{ OR = \{ tag = ROOT is_in_faction_with = ROOT \} \} \}',
                   lambda m: self.wrap(f'USAR_req_state_{m.group(1)}_allied_tt',
                                       f'§Y{self.state(m.group(1))}§! {self.be(m.group(1))} held by us or an ally', m.group(0)), s)
        s = re.sub(r'\b(\d+) = \{ controller = \{ tag = JAP \} \}',
                   lambda m: self.wrap(f'USAR_req_state_{m.group(1)}_japanese_tt',
                                       f'§Y{self.state(m.group(1))}§! {self.be(m.group(1))} still held by Japan', m.group(0)), s)
        s = re.sub(r'\b(\d+) = \{ is_controlled_by = ROOT \}',
                   lambda m: self.wrap(f'USAR_req_state_{m.group(1)}_ours_tt',
                                       f'We control §Y{self.state(m.group(1))}§!', m.group(0)), s)
        s = re.sub(r'@WRAP(\d+)@', lambda m: self.done[int(m.group(1))], s)
        for n, k in enumerate(keep):
            s = s.replace(f'@KEEP{n}@', k)
        return s

    def be(self, sid):
        return 'are' if 'Islands' in STATES[int(sid)] else 'is'

    def state(self, sid):
        if int(sid) not in STATES:
            raise SystemExit(f'no name for state {sid}')
        return STATES[int(sid)]

    def _not_flag(self, m):
        f = m.group(1)
        if f not in NOT_FLAGS:
            raise SystemExit(f'no text for NOT flag {f}')
        return self.wrap(f'USAR_req_not_{f[5:]}_tt', NOT_FLAGS[f], m.group(0))

    def _flag(self, m):
        f = m.group(1)
        if f not in FLAGS:
            raise SystemExit(f'no text for flag {f}')
        return self.wrap(f'USAR_req_{f[5:]}_tt', FLAGS[f], m.group(0))

    def _flag_days(self, m):
        f, days = m.group(1), int(m.group(2)) + 1
        if f not in FLAGS:
            raise SystemExit(f'no text for flag {f}')
        text = f'{FLAGS[f]}, at least §Y{days}§! days ago'
        return self.wrap(f'USAR_req_{f[5:]}_{days}d_tt', text, m.group(0))


def rewrite_file(path, req):
    t = open(path, encoding='utf-8-sig').read()
    out, i = '', 0
    for m in re.finditer(r'\n\t+available = \{', t):
        if m.start() < i:
            continue
        end = close(t, m.end())
        out += t[i:m.end()] + req.block(t[m.end():end - 1]) + '}'
        i = end
    out += t[i:]
    bom = open(path, 'rb').read(3) == b'\xef\xbb\xbf'
    open(path, 'w', encoding='utf-8-sig' if bom else 'utf-8').write(out)


def read_loc():
    loc = {}
    for f in sorted(glob.glob(f'{MOD}/localisation/english/*.yml')):
        for m in re.finditer(r'^ (\w+):\d* "(.*)"\s*$', open(f, encoding='utf-8-sig').read(), re.M):
            loc[m.group(1)] = m.group(2)
    return loc


def main():
    req = Req()
    files = [FOCUS_FILE] + sorted(glob.glob(f'{MOD}/common/decisions/usar_*.txt'))
    for f in files:
        rewrite_file(f, req)
    lines = ['l_english:', ' # GENERATED by tools/gen_readable.py']
    lines += [f' {k}:0 "{v}"' for k, v in sorted(req.loc.items())]
    open(REQ_LOC, 'w', encoding='utf-8-sig').write('\n'.join(lines) + '\n')

    text = open(FOCUS_FILE, encoding='utf-8').read()
    ids = set(re.findall(r'\n\t\tid = (\w+)', text))
    missing = [k for k in RENAME if k not in ids]
    if missing:
        raise SystemExit(f'unknown focus ids in RENAME: {missing}')
    loc = read_loc()
    lines = ['l_english:', ' # GENERATED by tools/gen_readable.py: plain names; the historical name heads the description']
    for fid, new in RENAME.items():
        lines.append(f' {fid}:0 "{new}"')
        lines.append(f' {fid}_desc:0 "§Y{loc[fid]}§!\\n\\n{loc.get(fid + "_desc", "")}"')
    open(NAME_LOC, 'w', encoding='utf-8-sig').write('\n'.join(lines) + '\n')
    print(f'requirement tooltips: {len(req.loc)}; renamed focuses: {len(RENAME)}')


if __name__ == '__main__':
    main()

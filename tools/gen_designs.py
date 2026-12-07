"""American Renewal - historical U.S. designs for the DLC designers.

No Step Back (tanks), By Blood Alone (planes) and Man the Guns (ships) let a
country build its own designs. Military focuses unlock historical American
designs: the focus sets a pending flag, and USAR_check_designs (called by
the focus and by the monthly tick usar.299) creates the design as soon as
its chassis/hull/airframe and every module are researched. On the base game
nothing happens: each design is behind has_dlc.

Every design is checked against the game's own equipment definitions
(tools/equipcheck.py), and its tech requirements are worked out from the
technology files, so a design is never created with a module the USA lacks.

Writes:
  common/scripted_effects/usar_design_effects.txt
  localisation/english/usar_designs_l_english.yml
and adds `USAR_design_<id> = yes` to the focus rewards (focus file and
tools/gen_military.py are edited in place, idempotently).

Run from the session root:  python3 tools/gen_designs.py
"""
import re, os, glob, sys
sys.path.insert(0, os.path.dirname(__file__))
import equipcheck

GAME = equipcheck.GAME
MOD = 'usa_rework'
NSB, BBA, MTG, NCNS, AAT = 'No Step Back', 'By Blood Alone', 'Man the Guns', 'No Compromise, No Surrender', 'Arms Against Tyranny'

TANK_BASE = dict(suspension_type_slot='tank_bogie_suspension', engine_type_slot='tank_gasoline_engine')

# (id, focus, [DLCs], name, type, modules, upgrades, icon, design_team (AAT MIO), description)
D = []
def design(id, focus, dlcs, name, typ, modules, upgrades=None, icon=None, team=None, name_group=None, desc=''):
    D.append(dict(id=id, focus=focus, dlcs=dlcs, name=name, type=typ, modules=modules, upgrades=upgrades or {},
                  icon=icon, team=team, name_group=name_group, desc=desc))

# ------------------------------------------------------------------ tanks (No Step Back)
DETROIT = 'mio:USA_detroit_arsenal_organization'
design('m3_stuart', 'USAR_fort_knox', [NSB], 'M3 Stuart', 'light_tank_chassis_2', dict(
    main_armament_slot='tank_small_cannon', turret_type_slot='tank_light_two_man_tank_turret',
    armor_type_slot='tank_riveted_armor', special_type_slot_1='tank_radio_1', special_type_slot_2='additional_machine_guns',
    **TANK_BASE), {'tank_nsb_engine_upgrade': 6, 'tank_nsb_armor_upgrade': 2}, 'GFX_USA_improved_light_tank_medium',
    desc='light tank')
design('m3_lee', 'USAR_m3_lee', [NSB], 'M3 Lee', 'medium_tank_chassis_1', dict(
    main_armament_slot='tank_medium_cannon', turret_type_slot='tank_medium_three_man_tank_turret',
    armor_type_slot='tank_riveted_armor', special_type_slot_1='tank_radio_1', special_type_slot_2='secondary_turret_hmg',
    **TANK_BASE), {'tank_nsb_engine_upgrade': 4, 'tank_nsb_armor_upgrade': 4}, 'GFX_USA_basic_medium_tank_medium', DETROIT,
    desc='medium tank')
design('m4a3_sherman', 'USAR_m4_sherman', [NSB], 'M4A3 Sherman', 'medium_tank_chassis_2', dict(
    main_armament_slot='tank_medium_cannon', turret_type_slot='tank_medium_three_man_tank_turret',
    armor_type_slot='tank_welded_armor', special_type_slot_1='tank_radio_1', special_type_slot_2='stabilizer',
    special_type_slot_3='sloped_armor', special_type_slot_4='easy_maintenance', **TANK_BASE),
    {'tank_nsb_engine_upgrade': 6, 'tank_nsb_armor_upgrade': 5}, 'GFX_USA_improved_medium_tank_medium', DETROIT,
    desc='medium tank')
design('m7_priest', 'USAR_m7_priest', [NSB], 'M7 Priest', 'medium_tank_artillery_chassis_1', dict(
    main_armament_slot='tank_medium_howitzer', turret_type_slot='tank_medium_fixed_superstructure_turret',
    armor_type_slot='tank_riveted_armor', special_type_slot_1='easy_maintenance', **TANK_BASE),
    {'tank_nsb_engine_upgrade': 4, 'tank_nsb_armor_upgrade': 2}, 'GFX_USA_basic_medium_tank_medium', DETROIT,
    desc='self-propelled howitzer')
design('m4a3e8_sherman', 'USAR_easy_eight', [NSB], 'M4A3E8 Easy Eight', 'medium_tank_chassis_3', dict(
    main_armament_slot='tank_high_velocity_cannon', turret_type_slot='tank_medium_three_man_tank_turret',
    armor_type_slot='tank_welded_armor', special_type_slot_1='tank_radio_2', special_type_slot_2='stabilizer',
    special_type_slot_3='sloped_armor', special_type_slot_4='easy_maintenance', **TANK_BASE),
    {'tank_nsb_engine_upgrade': 8, 'tank_nsb_armor_upgrade': 7}, 'GFX_USA_advanced_medium_tank_medium', DETROIT,
    desc='medium tank')
design('m18_hellcat', 'USAR_hellcat', [NSB], 'M18 Hellcat', 'medium_tank_destroyer_chassis_2', dict(
    main_armament_slot='tank_high_velocity_cannon', turret_type_slot='tank_medium_three_man_tank_turret',
    suspension_type_slot='tank_torsion_bar_suspension', armor_type_slot='tank_welded_armor',
    engine_type_slot='tank_gasoline_engine', special_type_slot_1='tank_radio_2'),
    {'tank_nsb_engine_upgrade': 12, 'tank_nsb_armor_upgrade': 1}, 'GFX_USA_advanced_light_tank_medium',
    desc='tank destroyer')
design('m24_chaffee', 'USAR_light_armored_division', [NSB], 'M24 Chaffee', 'light_tank_chassis_3', dict(
    main_armament_slot='tank_small_cannon_2', turret_type_slot='tank_light_three_man_tank_turret',
    suspension_type_slot='tank_torsion_bar_suspension', armor_type_slot='tank_welded_armor',
    engine_type_slot='tank_gasoline_engine', special_type_slot_1='tank_radio_2', special_type_slot_2='sloped_armor'),
    {'tank_nsb_engine_upgrade': 8, 'tank_nsb_armor_upgrade': 3}, 'GFX_USA_advanced_light_tank_medium',
    desc='light tank')
design('m26_pershing', 'USAR_zebra_mission', [NSB], 'M26 Pershing', 'heavy_tank_chassis_3', dict(
    main_armament_slot='tank_heavy_cannon', turret_type_slot='tank_heavy_three_man_tank_turret',
    suspension_type_slot='tank_torsion_bar_suspension', armor_type_slot='tank_cast_armor',
    engine_type_slot='tank_gasoline_engine', special_type_slot_1='tank_radio_2', special_type_slot_2='sloped_armor'),
    {'tank_nsb_engine_upgrade': 6, 'tank_nsb_armor_upgrade': 6}, 'GFX_USA_advanced_heavy_tank_medium', DETROIT,
    desc='heavy tank')

# ------------------------------------------------------------------ planes (By Blood Alone)
design('b17f', 'USAR_b17_flying_fortress', [BBA], 'B-17F Flying Fortress', 'large_plane_airframe_1', dict(
    fixed_main_weapon_slot='large_bomb_bay', fixed_auxiliary_weapon_slot_1='large_bomb_bay', engine_type_slot='engine_3_4x',
    special_type_slot_1='hmg_defense_turret_2x', special_type_slot_2='hmg_defense_turret_2x', special_type_slot_3='bomb_sights_1'),
    desc='heavy bomber')
design('b24', 'USAR_b24_liberator', [BBA], 'B-24 Liberator', 'large_plane_airframe_2', dict(
    fixed_main_weapon_slot='large_bomb_bay', fixed_auxiliary_weapon_slot_1='large_bomb_bay', engine_type_slot='engine_3_4x',
    special_type_slot_1='hmg_defense_turret_2x', special_type_slot_2='hmg_defense_turret_2x', special_type_slot_3='hmg_defense_turret_2x'),
    desc='heavy bomber')
design('b29', 'USAR_very_long_range', [BBA], 'B-29 Superfortress', 'large_plane_airframe_3', dict(
    fixed_main_weapon_slot='large_bomb_bay', fixed_auxiliary_weapon_slot_1='large_bomb_bay', fixed_auxiliary_weapon_slot_2='large_bomb_bay',
    engine_type_slot='engine_4_4x', special_type_slot_1='hmg_defense_turret_2x', special_type_slot_2='hmg_defense_turret_2x',
    special_type_slot_3='fuel_tanks_large'),
    desc='strategic bomber')
design('p38', 'USAR_p38_lightning', [BBA], 'P-38 Lightning', 'medium_plane_fighter_airframe_1', dict(
    fixed_main_weapon_slot='heavy_mg_4x', fixed_auxiliary_weapon_slot_1='aircraft_cannon_1_1x', engine_type_slot='engine_2_2x'),
    desc='heavy fighter')
design('p47', 'USAR_p47_thunderbolt', [BBA], 'P-47 Thunderbolt', 'small_plane_airframe_2', dict(
    fixed_main_weapon_slot='heavy_mg_4x', fixed_auxiliary_weapon_slot_1='heavy_mg_4x', engine_type_slot='engine_3_1x',
    special_type_slot_1='armor_plate_small'),
    desc='fighter')
design('p51d', 'USAR_p51_mustang', [BBA], 'P-51D Mustang', 'small_plane_airframe_3', dict(
    fixed_main_weapon_slot='heavy_mg_4x', fixed_auxiliary_weapon_slot_1='heavy_mg_2x', engine_type_slot='engine_4_1x',
    special_type_slot_1='drop_tanks', special_type_slot_2='fuel_tanks_small'),
    desc='long-range fighter')
design('p80', 'USAR_jet_program', [BBA], 'P-80 Shooting Star', 'small_plane_airframe_4', dict(
    fixed_main_weapon_slot='heavy_mg_4x', fixed_auxiliary_weapon_slot_1='heavy_mg_2x', engine_type_slot='jet_engine_1x'),
    desc='jet fighter')
design('f6f', 'USAR_f6f_hellcat', [BBA], 'F6F Hellcat', 'cv_small_plane_airframe_2', dict(
    fixed_main_weapon_slot='heavy_mg_4x', fixed_auxiliary_weapon_slot_1='heavy_mg_2x', engine_type_slot='engine_3_1x',
    special_type_slot_1='armor_plate_small'),
    desc='carrier fighter')

# ------------------------------------------------------------------ ships (Man the Guns)
NEWPORT = 'mio:USA_newport_news_shipbuilding_organization'
design('essex', 'USAR_essex_class', [MTG], 'Essex Class', 'ship_hull_carrier_2', dict(   # vanilla usa.txt focus design
    fixed_ship_deck_slot_1='ship_deck_space', fixed_ship_deck_slot_2='ship_deck_space', fixed_ship_anti_air_slot='ship_anti_air_2',
    fixed_ship_engine_slot='carrier_ship_engine_3', fixed_ship_secondaries_slot='empty', front_1_custom_slot='ship_deck_space',
    mid_1_custom_slot='ship_armor_carrier_deck'), team=NEWPORT, name_group='USA_CV_HISTORICAL', desc='fleet carrier')
design('fletcher', 'USAR_fletcher_class', [MTG], 'Fletcher Class', 'ship_hull_light_3', dict(
    fixed_ship_battery_slot='dp_light_battery_2', fixed_ship_anti_air_slot='ship_anti_air_2', fixed_ship_fire_control_system_slot='ship_fire_control_system_1',
    fixed_ship_radar_slot='ship_radar_1', fixed_ship_engine_slot='light_ship_engine_3', fixed_ship_torpedo_slot='ship_torpedo_2',
    mid_1_custom_slot='ship_torpedo_2', rear_1_custom_slot='ship_depth_charge_2'), name_group='USA_DD_HISTORICAL', desc='destroyer')
design('buckley', 'USAR_destroyer_escorts', [MTG], 'Buckley Class', 'ship_hull_light_2', dict(
    fixed_ship_battery_slot='dp_light_battery_2', fixed_ship_anti_air_slot='ship_anti_air_1', fixed_ship_fire_control_system_slot='ship_fire_control_system_0',
    fixed_ship_radar_slot='ship_sonar_2', fixed_ship_engine_slot='light_ship_engine_2', fixed_ship_torpedo_slot='ship_torpedo_1',
    mid_1_custom_slot='ship_depth_charge_2', rear_1_custom_slot='ship_depth_charge_2'), name_group='USA_DD_HISTORICAL', desc='destroyer escort')
design('gato', 'USAR_gato_class', [MTG], 'Gato Class', 'ship_hull_submarine_3', dict(
    fixed_ship_torpedo_slot='ship_torpedo_sub_2', fixed_ship_engine_slot='sub_ship_engine_2', front_1_custom_slot='ship_torpedo_sub_2',
    rear_1_custom_slot='ship_torpedo_sub_2'), name_group='USA_SS_HISTORICAL', desc='fleet submarine')
design('south_dakota', 'USAR_fast_battleships', [MTG], 'South Dakota Class', 'ship_hull_heavy_3', dict(   # from vanilla North Carolina
    fixed_ship_battery_slot='ship_heavy_battery_3', fixed_ship_anti_air_slot='ship_anti_air_2', fixed_ship_fire_control_system_slot='ship_fire_control_system_1',
    fixed_ship_radar_slot='ship_radar_1', fixed_ship_engine_slot='heavy_ship_engine_2', fixed_ship_secondaries_slot='dp_ship_secondaries_2',
    fixed_ship_armor_slot='ship_armor_bb_3', front_1_custom_slot='ship_heavy_battery_3', mid_1_custom_slot='ship_anti_air_2',
    mid_2_custom_slot='dp_ship_secondaries_2', mid_3_custom_slot='empty', rear_1_custom_slot='ship_heavy_battery_3'),
    name_group='USA_BB_HISTORICAL', desc='fast battleship')
design('iowa', 'USAR_iowa_class', [MTG], 'Iowa Class', 'ship_hull_heavy_4', dict(
    fixed_ship_battery_slot='ship_heavy_battery_3', fixed_ship_anti_air_slot='ship_anti_air_3', fixed_ship_fire_control_system_slot='ship_fire_control_system_2',
    fixed_ship_radar_slot='ship_radar_2', fixed_ship_engine_slot='heavy_ship_engine_3', fixed_ship_secondaries_slot='dp_ship_secondaries_2',
    fixed_ship_armor_slot='ship_armor_bb_3', front_1_custom_slot='ship_heavy_battery_3', mid_1_custom_slot='ship_anti_air_3',
    mid_2_custom_slot='dp_ship_secondaries_2', mid_3_custom_slot='ship_anti_air_3', rear_1_custom_slot='ship_heavy_battery_3'),
    name_group='USA_BB_HISTORICAL', desc='fast battleship')
design('cleveland', 'USAR_cleveland_class', [MTG], 'Cleveland Class', 'ship_hull_cruiser_3', dict(
    fixed_ship_battery_slot='ship_light_medium_battery_2', fixed_ship_anti_air_slot='ship_anti_air_2', fixed_ship_fire_control_system_slot='ship_fire_control_system_1',
    fixed_ship_radar_slot='ship_radar_1', fixed_ship_engine_slot='cruiser_ship_engine_3', fixed_ship_secondaries_slot='dp_ship_secondaries_2',
    fixed_ship_armor_slot='ship_armor_cruiser_2', front_1_custom_slot='ship_light_medium_battery_2', mid_1_custom_slot='ship_anti_air_2',
    mid_2_custom_slot='ship_airplane_launcher_1', rear_1_custom_slot='ship_light_medium_battery_2'), name_group='USA_CL_HISTORICAL', desc='light cruiser')
design('baltimore', 'USAR_cleveland_class', [MTG], 'Baltimore Class', 'ship_hull_cruiser_3', dict(
    fixed_ship_battery_slot='ship_medium_battery_2', fixed_ship_anti_air_slot='ship_anti_air_2', fixed_ship_fire_control_system_slot='ship_fire_control_system_1',
    fixed_ship_radar_slot='ship_radar_1', fixed_ship_engine_slot='cruiser_ship_engine_3', fixed_ship_secondaries_slot='dp_ship_secondaries_2',
    fixed_ship_armor_slot='ship_armor_cruiser_3', front_1_custom_slot='ship_medium_battery_2', mid_1_custom_slot='ship_anti_air_2',
    mid_2_custom_slot='ship_airplane_launcher_1', rear_1_custom_slot='ship_medium_battery_2'), name_group='USA_CA_HISTORICAL', desc='heavy cruiser')
design('casablanca', 'USAR_escort_carriers', [MTG, NCNS], 'Casablanca Class', 'ship_hull_escort_carrier', dict(   # vanilla usa.txt focus design
    fixed_ship_engine_slot='carrier_ship_engine_1', fixed_ship_deck_slot_1='ship_escort_deck_space', fixed_ship_deck_slot_2='ship_escort_deck_space',
    front_1_custom_slot='empty', mid_1_custom_slot='empty', fixed_ship_radar_slot='empty', fixed_ship_secondaries_slot='empty',
    fixed_ship_armor_slot='empty', fixed_ship_anti_air_slot='ship_anti_air_1'), team=NEWPORT, name_group='USA_CVL_HISTORICAL', desc='escort carrier')

# ------------------------------------------------------------------ tech requirements
def tech_requirements():
    """module/equipment -> set of vanilla tech ids that enable it."""
    req = {}
    for f in glob.glob(f'{GAME}/common/technologies/*.txt'):
        t = equipcheck._clean(open(f, encoding='utf-8-sig', errors='ignore').read())
        for tid, body in equipcheck._blocks('\n' + (equipcheck._sub(t, 'technologies') or '')).items():
            for key in ('enable_equipment_modules', 'enable_equipments'):
                for blk in equipcheck._all_subs(body, key):
                    for item in re.findall(r'\b(\w+)\b', re.sub(r'\w+\s*=\s*\{[^{}]*\}', '', blk)):
                        req.setdefault(item, set()).add(tid)
    return req

def twins():
    """vanilla id -> twin id, from the generated tech files (merged techs map to the merge target)."""
    tw = {}
    for f in glob.glob(f'{MOD}/common/technologies/*.txt'):
        for m in re.finditer(r'^\tUSAR_(\w+) = \{', open(f, encoding='utf-8').read(), re.M):
            tw[m.group(1)] = 'USAR_' + m.group(1)
    src = open(os.path.join(os.path.dirname(__file__), 'gen_tech.py')).read()
    for a, b in re.findall(r"\('(\w+)', '(\w+)'\),", src[src.index('MERGE = ['):src.index('MERGE_COST')]):
        tw[b] = 'USAR_' + a
    return tw

def has_any(techs, tw):
    alts = sorted({x for t in techs for x in ([tw[t]] if t in tw else [t])})
    if len(alts) == 1: return f'has_tech = {alts[0]}'
    return 'OR = { ' + ' '.join(f'has_tech = {a}' for a in alts) + ' }'

def enc(path):
    """Keep a file's encoding: BOM stays BOM, plain stays plain."""
    return 'utf-8-sig' if open(path, 'rb').read(3) == b'\xef\xbb\xbf' else 'utf-8'

# ------------------------------------------------------------------ build
def main():
    defs = equipcheck.Defs(); req = tech_requirements(); tw = twins()
    errors = []
    eff = ['# American Renewal: historical U.S. designs (generated by tools/gen_designs.py)', '']
    check = ['USAR_check_designs = {']
    loc = ['l_english:']
    for d in D:
        for e in defs.check(d['type'], d['modules']): errors.append(f"{d['id']}: {e}")
        needs = []
        for item in [d['type']] + [m for m in d['modules'].values() if m != 'empty']:
            if item in req:
                c = has_any(req[item], tw)
                if c not in needs: needs.append(c)
        dlc = ' '.join(f'has_dlc = "{x}"' for x in d['dlcs'])
        flag = f"USAR_design_{d['id']}"
        eff.append(f"USAR_design_{d['id']} = {{")
        eff.append(f'\tif = {{ limit = {{ {dlc} NOT = {{ has_country_flag = {flag}_done }} }}')
        eff.append(f'\t\tset_country_flag = {flag}_pending')
        eff.append(f'\t\tcustom_effect_tooltip = {flag}_tt')
        eff.append('\t}')
        eff.append('\thidden_effect = { USAR_check_designs = yes }')
        eff.append('}')
        def variant(with_team):
            v = [f'\t\tcreate_equipment_variant = {{', f'\t\t\tname = "{d["name"]}"', f'\t\t\ttype = {d["type"]}']
            if d['name_group']: v.append(f'\t\t\tname_group = {d["name_group"]}')
            v.append('\t\t\tparent_version = 0')
            if with_team and d['team']: v.append(f'\t\t\tdesign_team = {d["team"]}')
            v.append('\t\t\tmodules = {'); v += [f'\t\t\t\t{s} = {m}' for s, m in d['modules'].items()]; v.append('\t\t\t}')
            if d['upgrades']:
                v.append('\t\t\tupgrades = {'); v += [f'\t\t\t\t{u} = {n}' for u, n in d['upgrades'].items()]; v.append('\t\t\t}')
            if d['icon']: v.append(f'\t\t\ticon = "{d["icon"]}"')
            v.append('\t\t}')
            return v
        check.append(f'\tif = {{ limit = {{ has_country_flag = {flag}_pending {dlc} {" ".join(needs)} }}')
        check.append(f'\t\tclr_country_flag = {flag}_pending')
        check.append(f'\t\tset_country_flag = {flag}_done')
        if d['team']:
            check.append(f'\t\tif = {{ limit = {{ has_dlc = "{AAT}" }}')
            check += ['\t' + x for x in variant(True)]
            check.append('\t\t}\n\t\telse = {')
            check += ['\t' + x for x in variant(False)]
            check.append('\t\t}')
        else:
            check += variant(False)
        check.append('\t}')
        dl = ' and '.join(d['dlcs'])
        loc.append(f' {flag}_tt:0 "Unlocks the §Y{d["name"]}§! {d["desc"]} design ({dl}) as soon as its parts are researched."')
    check.append('}')
    if errors:
        print('DESIGN ERRORS:'); [print('  ', e) for e in errors]; sys.exit(1)
    os.makedirs(f'{MOD}/common/scripted_effects', exist_ok=True)
    open(f'{MOD}/common/scripted_effects/usar_design_effects.txt', 'w', encoding='utf-8').write('\n'.join(eff + [''] + check) + '\n')
    open(f'{MOD}/localisation/english/usar_designs_l_english.yml', 'w', encoding='utf-8-sig').write('\n'.join(loc) + '\n')

    # hook into focus rewards (focus file + gen_military table), idempotent
    ff = f'{MOD}/common/national_focus/usa_rework_focus.txt'
    ft = open(ff, encoding='utf-8-sig').read()
    gm = os.path.join(os.path.dirname(__file__), 'gen_military.py'); gt = open(gm).read()
    hooked = 0
    for d in D:
        call = f"USAR_design_{d['id']} = yes"
        m = re.search(r'\n\tfocus = \{\s*\n\t\tid = ' + d['focus'] + r'\b', ft)
        assert m, d['focus']
        cr = ft.index('completion_reward = {', m.end())
        if call not in ft[m.end():ft.index('\n\tfocus = {', m.end()) if '\n\tfocus = {' in ft[m.end():] else len(ft)]:
            ins = ft.index('{', cr) + 1
            ft = ft[:ins] + f'\n\t\t\t{call}' + ft[ins:]; hooked += 1
        # gen_military: append to the reward list of F('<focus>', ...)
        fm = re.search(r"F\('" + d['focus'] + r"',", gt)
        if fm:
            # the reward list is the first [...] after the description string; add the call if missing
            seg_end = gt.index("\nF(", fm.end()) if "\nF(" in gt[fm.end():] else len(gt)
            seg = gt[fm.start():seg_end]
            if f"'{call}'" not in seg:
                lb = seg.index('\n  [') + 4 if '\n  [' in seg else None
                assert lb, d['focus']
                seg = seg[:lb] + f"'{call}', " + seg[lb:]
                gt = gt[:fm.start()] + seg + gt[seg_end:]
    open(ff, 'w', encoding=enc(ff)).write(ft)
    open(gm, 'w').write(gt)

    # monthly retry in usar.299
    ev = f'{MOD}/events/USAR_war_events.txt'; et = open(ev, encoding='utf-8-sig').read()
    if 'USAR_check_designs = yes' not in et:
        i = et.index('id = usar.299'); j = et.index('country_event = { id = usar.299 days = 30 }', i)
        et = et[:j] + 'USAR_check_designs = yes\n\t\t' + et[j:]
        open(ev, 'w', encoding=enc(ev)).write(et)
    print(f'designs: {len(D)}  hooked into focuses: {hooked}')

if __name__ == '__main__':
    main()

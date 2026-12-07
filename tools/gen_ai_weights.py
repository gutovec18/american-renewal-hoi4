"""American Renewal - AI weights for the U.S. focus tree.

Without ai_will_do every open focus is equally likely, and in an observer test
the AI USA spent 1936-1940 on air, army and New Deal focuses and never began
industrial mobilization. This gives every focus one generated line
    ai_will_do = { ... }  # gen_ai_weights
so the AI takes research slots first, then industry and mobilization (more so
once rearmament opens or the war starts), the focuses that move public opinion,
and the military branches after those.

It also sets the AI weight of the decisions in DECISIONS, which were left at
the default (every option equally likely); their old ai_will_do is replaced.

Idempotent: it removes its own lines before writing. Run after every generator
that writes the focus or decision files (after gen_readable):
    python3 tools/gen_ai_weights.py
"""
import re

import glob

PATH = 'usa_rework/common/national_focus/usa_rework_focus.txt'
DECISION_FILES = 'usa_rework/common/decisions/usar_*.txt'
AT_WAR_LESS = 'modifier = { factor = 0.3 has_war = yes }'     # keep the equipment once we fight ourselves
LOW_CONGRESS = 'modifier = { factor = 3 check_variable = { USAR_congress < 50 } }'
DEEP_DEPRESSION = 'modifier = { factor = 2 check_variable = { USAR_depression > 30 } }'
DECISIONS = {
    # Congress: repair it when it is low (Lend-Lease needs 50)
    'USAR_bipartisan_cabinet': f'factor = 5', 'USAR_truman_committee': f'factor = 4',
    'USAR_midterm_campaign': f'factor = 2 {LOW_CONGRESS}',
    # home politics
    'USAR_fireside_chat_economy': f'factor = 3 {DEEP_DEPRESSION}', 'USAR_fireside_chat_world': 'factor = 3',
    'USAR_public_works_project': f'factor = 3 {DEEP_DEPRESSION}',
    'USAR_wp_convert_consumer_industry': 'factor = 4',
    # operations and intelligence
    'USAR_air_raid_bearings': 'factor = 4', 'USAR_eto_market_garden': 'factor = 2',
    'USAR_hc_macarthur_communique': 'factor = 1', 'USAR_hc_relieve_and_replace': 'factor = 1',
    'USAR_hf_pow_reeducation': 'factor = 2',
    'USAR_op_duquesne_ring': 'factor = 4', 'USAR_op_magic_summaries': 'factor = 4', 'USAR_op_exploit_ultra': 'factor = 5',
    'USAR_op_vengeance': 'factor = 5', 'USAR_op_jedburghs': 'factor = 4', 'USAR_op_halyard': 'factor = 3',
    'USAR_op_sunrise': 'factor = 3', 'USAR_op_alsos': 'factor = 5', 'USAR_op_paperclip': 'factor = 5',
    # Lend-Lease: open the routes, ship while neutral, less once at war
    'USAR_ll_arctic_convoys': 'factor = 3', 'USAR_ll_persian_corridor': 'factor = 5', 'USAR_ll_alsib': 'factor = 4',
    'USAR_ll_reverse_lend_lease': 'factor = 3',
    'USAR_ll_small_arms': f'factor = 3 {AT_WAR_LESS}', 'USAR_ll_support': f'factor = 2 {AT_WAR_LESS}',
    'USAR_ll_artillery': f'factor = 2 {AT_WAR_LESS}', 'USAR_ll_anti_tank': f'factor = 2 {AT_WAR_LESS}',
    'USAR_ll_trucks': f'factor = 2 {AT_WAR_LESS}',
}


def block_end(text, start):
    """index just past the '}' closing the block whose '{' is before start"""
    d = 1
    i = start
    while d:
        if text[i] == '{':
            d += 1
        elif text[i] == '}':
            d -= 1
        i += 1
    return i


def weight_decisions():
    done = set()
    for path in sorted(glob.glob(DECISION_FILES)):
        text = open(path, encoding='utf-8-sig').read()
        orig = text
        text = re.sub(r'\n[^\n]*' + re.escape(MARK), '', text)
        for did, w in DECISIONS.items():
            m = re.search(r'\n\t' + did + r' = \{', text)
            if not m:
                continue
            end = block_end(text, m.end())
            body = text[m.end():end]
            a = re.search(r'\n\t\tai_will_do = \{', body)
            if a:                                         # drop the old block
                a_end = block_end(body, a.end())
                body = body[:a.start()] + body[a_end:]
            body = f'\n\t\tai_will_do = {{ {w} }}{MARK}' + body
            text = text[:m.end()] + body + text[end:]
            done.add(did)
        if text != orig:
            open(path, 'w', encoding='utf-8-sig' if orig.startswith('\ufeff') or open(path, 'rb').read(3) == b'\xef\xbb\xbf' else 'utf-8').write(text)
    missing = set(DECISIONS) - done
    if missing:
        raise SystemExit(f'decisions not found: {sorted(missing)}')
    return len(done)
MARK = '  # gen_ai_weights'

# explicit choices, focus id -> factor
OVERRIDE = {
    'USAR_pump_priming': 6, 'USAR_balance_the_budget': 1,    # the AI should not take the weaker economic path
    'USAR_cash_and_carry': 10, 'USAR_destroyers_for_bases': 10, 'USAR_lend_lease_act': 10,   # aid Britain on time
}

WAR_OR_REARM = 'OR = { has_war = yes check_variable = { USAR_intervention > 34 } }'


def weight(fid, body):
    filters = (re.search(r'search_filters = \{([^}]*)\}', body) or [None, ''])[1]
    if fid in OVERRIDE:
        return f'factor = {OVERRIDE[fid]}'
    if 'add_research_slot' in body:
        return 'factor = 15'
    if re.search(r'USAR_mobilization_up_\d+', body):
        return f'factor = 6 modifier = {{ factor = 2 {WAR_OR_REARM} }}'
    base, mods = 1, []
    if 'FOCUS_FILTER_INDUSTRY' in filters or 'FOCUS_FILTER_RESEARCH' in filters:
        base = 4
        mods.append(f'modifier = {{ factor = 1.5 {WAR_OR_REARM} }}')
    elif re.search(r'USAR_intervention_up_\d+', body):
        base = 3
    elif re.search(r'FOCUS_FILTER_(POLITICAL|STABILITY|MANPOWER|WAR_SUPPORT)', filters):
        base = 2
    if re.search(r'USAR_depression_down_\d+', body):
        mods.append('modifier = { factor = 2 check_variable = { USAR_depression > 30 } }')
    if re.search(r'FOCUS_FILTER_(ARMY_XP|NAVY_XP|AIR_XP)', filters):
        mods.append('modifier = { factor = 1.5 has_war = yes }')
    return ' '.join([f'factor = {base}'] + mods)


def main():
    text = open(PATH, encoding='utf-8-sig').read()
    text = re.sub(r'\n[^\n]*' + re.escape(MARK), '', text)          # drop our old lines
    parts = re.split(r'(\n\tfocus = \{)', text)
    out, n = [parts[0]], 0
    for i in range(1, len(parts), 2):
        body = parts[i + 1]
        fid = re.search(r'id = (\w+)', body).group(1)
        if re.search(r'\n\t\tai_will_do = \{', body):
            raise SystemExit(f'{fid}: has a hand-written ai_will_do; add it to OVERRIDE instead')
        line = f'\n\t\tai_will_do = {{ {weight(fid, body)} }}{MARK}'
        # after search_filters if present, else after the id line
        m = re.search(r'\n\t\tsearch_filters = \{[^}]*\}', body) or re.search(r'\n\t\tid = \w+', body)
        body = body[:m.end()] + line + body[m.end():]
        out += [parts[i], body]
        n += 1
    open(PATH, 'w', encoding='utf-8').write(''.join(out))
    print(f'ai weights: {n} focuses, {weight_decisions()} decisions')


if __name__ == '__main__':
    main()

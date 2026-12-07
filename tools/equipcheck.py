"""Check equipment designs (create_equipment_variant) against the game's own
equipment and module definitions: every module must exist and fit its slot,
required slots must be filled, and turrets narrow the main armament.

  python3 tools/equipcheck.py selftest     # run the checker over every vanilla design
"""
import re, os, glob, sys

GAME = os.path.expanduser('~/Library/Application Support/Steam/steamapps/common/Hearts of Iron IV')

def _clean(t):
    return re.sub(r'#[^\n]*', '', t)

def _blocks(t, depth_key_re=r'\n\t(\w+)\s*=\s*\{'):
    """Top-level-in-file (one tab) blocks: name -> body text."""
    out = {}
    for m in re.finditer(depth_key_re, t):
        i = m.end(); d = 1
        while d and i < len(t):
            d += (t[i] == '{') - (t[i] == '}'); i += 1
        out.setdefault(m.group(1), t[m.end():i - 1])
    return out

def _sub(body, key):
    m = re.search(r'\b' + key + r'\s*=\s*\{', body)
    if not m: return None
    i = m.end(); d = 1
    while d and i < len(body):
        d += (body[i] == '{') - (body[i] == '}'); i += 1
    return body[m.end():i - 1]

def _all_subs(t, key):
    for m in re.finditer(r'\b' + key + r'\s*=\s*\{', t):
        i = m.end(); d = 1
        while d and i < len(t):
            d += (t[i] == '{') - (t[i] == '}'); i += 1
        yield t[m.end():i - 1]

def _depth0_entries(body):
    """(name, 'inherit' | block text) for each name = ... at depth 0."""
    out = []; d = 0; i = 0
    for m in re.finditer(r'[{}]|\b(\w+)\s*=\s*(\{|\w+)', body):
        if m.group(0) == '}': d -= 1; continue
        if m.group(0) == '{': d += 1; continue
        if d == 0:
            if m.group(2) == 'inherit': out.append((m.group(1), 'inherit'))
            elif m.group(2) != '{': out.append((m.group(1), ('alias', m.group(2))))   # slot = other_slot
            else:
                j = m.end(); dd = 1
                while dd: dd += (body[j] == '{') - (body[j] == '}'); j += 1
                out.append((m.group(1), body[m.end():j - 1]))
        if m.group(2) == '{': d += 1
    return out

def _val(body, key):
    m = re.search(r'\b' + key + r'\s*=\s*([\w\.]+)', body)
    return m.group(1) if m else None

def _top_level_val(body, key):
    """key = value at depth 0 of body (not inside nested blocks)."""
    d = 0
    for m in re.finditer(r'[{}]|\b(\w+)\s*=\s*([\w\.]+)', body):
        if m.group(0) == '{': d += 1
        elif m.group(0) == '}': d -= 1
        elif d == 0 and m.group(1) == key: return m.group(2)
    return None

class Defs:
    def __init__(self, game=GAME):
        self.equip, self.modules, self.dups = {}, {}, {}
        for f in glob.glob(f'{game}/common/units/equipment/*.txt'):
            t = _clean(open(f, encoding='utf-8-sig', errors='ignore').read())
            for body in _all_subs(t, 'duplicate_archetypes'):   # role copies (CAS, naval bomber, tank destroyer...)
                for k, v in _blocks('\n' + body).items(): self.dups[k] = _top_level_val(v, 'archetype')
            for body in _all_subs(t, 'equipments'):
                for k, v in _blocks('\n' + body).items(): self.equip.setdefault(k, v)
        for f in glob.glob(f'{game}/common/units/equipment/modules/*.txt'):
            t = _clean(open(f, encoding='utf-8-sig', errors='ignore').read())
            for body in _all_subs(t, 'equipment_modules'):
              for name, b in _blocks('\n' + body).items():
                amc = _sub(b, 'allowed_module_categories') or ''
                restr = {s: re.findall(r'\w+', _sub(amc, s) or '') for s in re.findall(r'(\w+)\s*=\s*\{', amc)}
                self.modules.setdefault(name, {'category': _top_level_val(b, 'category'), 'restrict': restr})

    def slots(self, typ, seen=()):
        if typ not in self.equip:
            for d, a in sorted(self.dups.items(), key=lambda x: -len(x[0])):
                if typ.startswith(d) and a:
                    return self.slots(a + typ[len(d):], seen)
        b = self.equip.get(typ)
        if b is None or typ in seen: return None
        ms = re.search(r'\bmodule_slots\s*=\s*(inherit|\{)', b)
        def inherited():
            for k in ('parent', 'archetype'):
                p = _top_level_val(b, k)
                if p:
                    r = self.slots(p, seen + (typ,))
                    if r is not None: return r
            return None
        if ms and ms.group(1) == '{':
            body = _sub(b, 'module_slots')
            out = {}
            aliases = []
            for name, kind in _depth0_entries(body):
                if isinstance(kind, tuple):
                    aliases.append((name, kind[1])); continue
                if kind == 'inherit':
                    par = inherited() or {}
                    if name in par: out[name] = par[name]
                    continue
                sb = kind
                cats = re.findall(r'\w+', _sub(sb, 'allowed_module_categories') or '')
                out[name] = {'required': _val(sb, 'required') == 'yes', 'cats': set(cats)}
            for name, other in aliases:
                if other in out: out[name] = out[other]          # 'empty' and others: no such slot
            return out
        return inherited()

    def check(self, typ, modules):
        """Return a list of problems (empty if the design is valid)."""
        errs = []
        slots = self.slots(typ)
        if slots is None: return [f'unknown equipment type or no module slots: {typ}']
        restrict = {}
        for slot, mod in modules.items():
            if mod != 'empty' and mod in self.modules:
                for s, cats in self.modules[mod]['restrict'].items():
                    restrict.setdefault(s, set()).update(cats)
        for slot, mod in modules.items():
            if slot not in slots: errs.append(f'{typ}: no slot {slot}'); continue
            if mod == 'empty': continue
            if mod not in self.modules: errs.append(f'{typ}: unknown module {mod}'); continue
            cat = self.modules[mod]['category']
            if cat not in slots[slot]['cats'] | restrict.get(slot, set()):   # turrets widen the main armament
                errs.append(f'{typ}: {mod} ({cat}) does not fit {slot}')

        for slot, s in slots.items():
            if s['required'] and modules.get(slot, 'empty') == 'empty':
                errs.append(f'{typ}: required slot {slot} is empty')
        return errs

if __name__ == '__main__' and sys.argv[1:] == ['selftest']:
    D = Defs()
    total = bad = 0
    from collections import Counter
    kinds = Counter()
    for f in glob.glob(f'{GAME}/history/countries/*.txt'):
        t = _clean(open(f, encoding='utf-8-sig', errors='ignore').read())
        for m in re.finditer(r'create_equipment_variant\s*=\s*\{', t):
            i = m.end(); d = 1
            while d: d += (t[i] == '{') - (t[i] == '}'); i += 1
            b = t[m.end():i - 1]
            typ = _val(b, 'type'); mods = dict(re.findall(r'(\w+)\s*=\s*([\w\.]+)', _sub(b, 'modules') or ''))
            if not typ or not mods: continue
            total += 1
            e = D.check(typ, mods)
            if e:
                bad += 1
                for x in e: kinds[re.sub(r'^\S+: ', '', x)] += 1
    print(f'vanilla history designs checked: {total}, flagged: {bad}')
    for k, n in kinds.most_common(15): print(f'  {n:4} {k}')

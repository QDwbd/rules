import re, os, sys
from collections import Counter
ROOT = os.path.expanduser('~/workspace/rules-build')
ORDER = ['DOMAIN','DOMAIN-SUFFIX','DOMAIN-KEYWORD','IP-CIDR','USER-AGENT']
LINE_RE = re.compile(r'^(DOMAIN|DOMAIN-SUFFIX|DOMAIN-KEYWORD|IP-CIDR|USER-AGENT),(\S+?)(,no-resolve)?$')
errors, total_rules, files = [], 0, 0
for group in sorted(os.listdir(ROOT)):
    gdir = os.path.join(ROOT, group)
    if not os.path.isdir(gdir): continue
    for fn in sorted(os.listdir(gdir)):
        if not fn.endswith('.list'): continue
        files += 1
        p = os.path.join(gdir, fn)
        raw = open(p, 'rb').read()
        if b'\r' in raw: errors.append(f'{fn}: CRLF')
        text = raw.decode('utf-8')
        lines = text.split('\n')
        if lines and lines[-1] == '': lines = lines[:-1]
        header, rules = {}, []
        for ln in lines:
            if ln.startswith('#'):
                m = re.match(r'# ([A-Z-]+): (.+)', ln)
                if m: header[m.group(1)] = m.group(2)
                continue
            rules.append(ln)
        total_rules += len(rules)
        app = fn[:-5]
        if header.get('NAME') != app: errors.append(f'{fn}: NAME={header.get("NAME")}')
        if header.get('UPDATED') != '2026-12-03': errors.append(f'{fn}: UPDATED={header.get("UPDATED")}')
        if header.get('REPO') != 'https://github.com/QDwbd/rules': errors.append(f'{fn}: REPO wrong')
        counts = Counter()
        seen, prev_type_idx, prev_line = set(), -1, ''
        for ln in rules:
            if ln == '': errors.append(f'{fn}: blank line'); continue
            if ln != ln.strip(): errors.append(f'{fn}: trailing space: {ln!r}'); continue
            m = LINE_RE.match(ln)
            if not m:
                errors.append(f'{fn}: bad line: {ln!r}'); continue
            t, v = m.group(1), m.group(2)
            counts[t] += 1
            if ln in seen: errors.append(f'{fn}: dup: {ln}')
            seen.add(ln)
            ti = ORDER.index(t)
            if ti < prev_type_idx: errors.append(f'{fn}: group order broken at {ln}')
            if ti == prev_type_idx and ln < prev_line: errors.append(f'{fn}: not sorted: {ln} after {prev_line}')
            prev_type_idx, prev_line = ti, ln
        for t in ORDER:
            h = header.get(t)
            if counts[t] and h is None: errors.append(f'{fn}: missing header {t}={counts[t]}')
            elif h is not None and int(h) != counts[t]: errors.append(f'{fn}: header {t}={h} actual={counts[t]}')
            elif counts[t] == 0 and h is not None: errors.append(f'{fn}: header {t}=0 but none present')
        if header.get('TOTAL') is None or int(header.get('TOTAL', -1)) != len(rules):
            errors.append(f'{fn}: TOTAL header={header.get("TOTAL")} actual={len(rules)}')
print(f'files={files} rules={total_rules} errors={len(errors)}')
for e in errors: print(' -', e)

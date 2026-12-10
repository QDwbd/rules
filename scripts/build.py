"""以 rule/Shadowrocket/ 为基准，重新生成 Surge、QuantumultX、Clash 三份，并校验。
用法：python3 scripts/build.py  （在仓库根目录执行）
"""
import os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'rule', 'Shadowrocket')

def read_lists():
    apps = {}
    for app in sorted(os.listdir(SRC)):
        p = os.path.join(SRC, app, app + '.list')
        if os.path.isfile(p):
            apps[app] = open(p, encoding='utf-8').read()
    return apps

# Quantumult X 原生格式：DOMAIN->HOST、DOMAIN-SUFFIX->HOST-SUFFIX、
# DOMAIN-KEYWORD->HOST-KEYWORD、IP-CIDR6->IP6-CIDR，其余类型名不变；
# 每行追加策略名（应用名），IP-CIDR 的 no-resolve 保留在策略名之后。
QX_TYPE = {'DOMAIN': 'HOST', 'DOMAIN-SUFFIX': 'HOST-SUFFIX',
           'DOMAIN-KEYWORD': 'HOST-KEYWORD', 'IP-CIDR': 'IP-CIDR',
           'IP-CIDR6': 'IP6-CIDR', 'USER-AGENT': 'USER-AGENT'}

def to_qx(app, content):
    out = []
    for ln in content.split('\n'):
        if not ln:
            continue
        if ln.startswith('#'):
            m = re.match(r'# (DOMAIN|DOMAIN-SUFFIX|DOMAIN-KEYWORD|IP-CIDR|IP-CIDR6|USER-AGENT): (\d+)', ln)
            if m:
                out.append(f'# {QX_TYPE[m.group(1)]}: {m.group(2)}')
            else:
                out.append(ln)
            continue
        parts = ln.split(',')
        t = parts[0]
        if t not in QX_TYPE:
            raise ValueError(f'{app}: unknown type {t!r} in line {ln!r}')
        val = parts[1]
        extra = parts[2] if len(parts) > 2 else None  # no-resolve
        if extra:
            out.append(f'{QX_TYPE[t]},{val},{app},{extra}')
        else:
            out.append(f'{QX_TYPE[t]},{val},{app}')
    return '\n'.join(out) + '\n'

def main():
    apps = read_lists()
    print(f'apps: {len(apps)}')
    d = os.path.join(ROOT, 'rule', 'Surge')
    if os.path.exists(d): shutil.rmtree(d)
    for app, content in apps.items():
        od = os.path.join(d, app)
        os.makedirs(od, exist_ok=True)
        open(os.path.join(od, app + '.list'), 'w', encoding='utf-8').write(content)
    d = os.path.join(ROOT, 'rule', 'QuantumultX')
    if os.path.exists(d): shutil.rmtree(d)
    for app, content in apps.items():
        od = os.path.join(d, app)
        os.makedirs(od, exist_ok=True)
        open(os.path.join(od, app + '.list'), 'w', encoding='utf-8').write(to_qx(app, content))
    d = os.path.join(ROOT, 'rule', 'Clash')
    if os.path.exists(d): shutil.rmtree(d)
    for app, content in apps.items():
        lines = [l for l in content.split('\n') if l and not l.startswith('#')]
        payload = [l for l in lines if not l.startswith('USER-AGENT,')]
        dropped = len(lines) - len(payload)
        od = os.path.join(d, app)
        os.makedirs(od, exist_ok=True)
        with open(os.path.join(od, app + '.yaml'), 'w', encoding='utf-8') as f:
            _m = re.search(r'^# UPDATED: (\S+)', content, re.M)
            _upd = _m.group(1) if _m else '2026-12-03'
            f.write(f'# NAME: {app}\n# AUTHOR: QDwbd\n# REPO: https://github.com/QDwbd/rules\n# UPDATED: {_upd}\n')
            if dropped:
                f.write(f'# NOTE: USER-AGENT rules are not supported by Clash and were dropped ({dropped}).\n')
            f.write('payload:\n')
            for l in payload:
                f.write(f'  - {l}\n')
    print('build done. run scripts/validate.py to check.')

if __name__ == '__main__':
    main()

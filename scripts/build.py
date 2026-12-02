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

def main():
    apps = read_lists()
    print(f'apps: {len(apps)}')
    for client in ['Surge', 'QuantumultX']:
        d = os.path.join(ROOT, 'rule', client)
        if os.path.exists(d): shutil.rmtree(d)
        for app, content in apps.items():
            od = os.path.join(d, app)
            os.makedirs(od, exist_ok=True)
            open(os.path.join(od, app + '.list'), 'w', encoding='utf-8').write(content)
    d = os.path.join(ROOT, 'rule', 'Clash')
    if os.path.exists(d): shutil.rmtree(d)
    for app, content in apps.items():
        lines = [l for l in content.split('\n') if l and not l.startswith('#')]
        payload = [l for l in lines if not l.startswith('USER-AGENT,')]
        dropped = len(lines) - len(payload)
        od = os.path.join(d, app)
        os.makedirs(od, exist_ok=True)
        with open(os.path.join(od, app + '.yaml'), 'w', encoding='utf-8') as f:
            f.write(f'# NAME: {app}\n# AUTHOR: QDwbd\n# REPO: https://github.com/QDwbd/rules\n# UPDATED: 2026-12-03\n')
            if dropped:
                f.write(f'# NOTE: USER-AGENT rules are not supported by Clash and were dropped ({dropped}).\n')
            f.write('payload:\n')
            for l in payload:
                f.write(f'  - {l}\n')
    print('build done. run scripts/validate.py to check.')

if __name__ == '__main__':
    main()

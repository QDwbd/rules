# rules

代理规则集：按软件分文件夹，Shadowrocket / Surge / Quantumult X / Clash / Egern 通用，每天维护。

每个软件一个文件夹，每个文件夹里一份规则文件。规则按 blackmatrix7 的 `.list` 写法：

```
DOMAIN,example.com
DOMAIN-SUFFIX,example.com
DOMAIN-KEYWORD,example
IP-CIDR,1.2.3.0/24,no-resolve
USER-AGENT,ExampleApp*
```

每份文件头都带 `# NAME / # UPDATED / # TOTAL` 等计数，可直接核对。

## 📁 目录结构

```
rule/
├── Shadowrocket/<App>/<App>.list         # Shadowrocket / Surge / Egern 引用这里
├── Shadowrocket/<App>/<App>_Domain.list  # 仅 DOMAIN / DOMAIN-SUFFIX 的子集
├── Surge/<App>/<App>.list                # 与 Shadowrocket 版内容相同
├── QuantumultX/<App>/<App>.list          # QX 原生格式：HOST/HOST-SUFFIX/HOST-KEYWORD/IP6-CIDR，每行带策略名
└── Clash/<App>/<App>.yaml                # Clash rule-providers 用（已去掉 Clash 不支持的 USER-AGENT）
```

共 80 个软件、1222 条规则（2026-12-03 首版），覆盖 Apple、Google、YouTube、Netflix、Disney、Spotify、Steam、Telegram、Twitter、TikTok、Facebook、AI、ChinaMax、Global、Lan 等，完整清单见各文件夹。

## 🚀 怎么引用

### Shadowrocket / Surge

```ini
RULE-SET,https://raw.githubusercontent.com/QDwbd/rules/main/rule/Shadowrocket/Apple/Apple.list,DIRECT
RULE-SET,https://raw.githubusercontent.com/QDwbd/rules/main/rule/Shadowrocket/YouTube/YouTube.list,PROXY
RULE-SET,https://raw.githubusercontent.com/QDwbd/rules/main/rule/Shadowrocket/AI/AI.list,PROXY
RULE-SET,https://raw.githubusercontent.com/QDwbd/rules/main/rule/Shadowrocket/ChinaMax/ChinaMax.list,DIRECT
```

### Quantumult X

```ini
[filter_remote]
https://raw.githubusercontent.com/QDwbd/rules/main/rule/QuantumultX/Apple/Apple.list, tag=Apple, force-policy=DIRECT, enabled=true
https://raw.githubusercontent.com/QDwbd/rules/main/rule/QuantumultX/YouTube/YouTube.list, tag=YouTube, force-policy=PROXY, enabled=true
```

### Clash

```yaml
rule-providers:
  Apple:
    type: http
    behavior: classical
    url: "https://raw.githubusercontent.com/QDwbd/rules/main/rule/Clash/Apple/Apple.yaml"
    path: ./rules/Apple.yaml
    interval: 86400
rules:
  - RULE-SET,Apple,DIRECT
```

### Egern

```yaml
rules:
  - rule_set:
      match: https://raw.githubusercontent.com/QDwbd/rules/main/rule/Shadowrocket/Apple/Apple.list
      policy: DIRECT
```

## ⚠️ 引用顺序

规则按从上到下优先匹配，**细的放前面、粗的放后面**，否则会被抢走：

1. 各软件专属规则（如 `AI`、`YouTube`、`Telegram`）在前
2. `ChinaMax`（国内直连）、`Global`（通用国际服务）在后
3. `Lan`（局域网直连）与最终规则放最后

例如 `tongyi.aliyun.com` 同时在 `AI.list` 和 `ChinaMax.list`（`aliyun.com` 后缀）里，必须把 `AI` 放前面，否则会被判直连。

## 🔧 维护

- 每天检查更新：新增软件、补域名、清理失效域名。
- `scripts/build.py`：以 `rule/Shadowrocket/` 为基准，重新生成 Surge、Quantumult X、Clash 三份，并校验每份文件的格式与头注释计数。
- `scripts/validate.py`：校验全部 `.list` 文件（类型、排序、去重、计数）。

## 📝 说明

- 本仓库是精选版：只收录有把握的官方域名（官网、API、CDN、认证、播放域名），不确定的子域名不写。个别文件偏短，后续维护会继续扩。
- `IP-CIDR` 统一带 `no-resolve`，与 blackmatrix7 的写法一致。
- Clash 版去掉了 `USER-AGENT` 规则（Clash 不支持该类型）。

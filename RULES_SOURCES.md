# 专项规则来源说明

这里保留了维护者在 [V1 原始记录](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/blob/938364f28a6efa1354c8e5dd27cbb4b695e156da/RULES_SOURCES.md)中整理的官方资料、社区规则、实测经验和取舍。社区记录反映当时的设备与网络环境。下表链接到 V2 当前实际采用的规则，自动构建不会覆写这些清单。

| 专项 | 人工维护的规则 | 单项完整配置 |
| --- | --- | --- |
| Claude / Claude Code | [claude.list](v2/beta/lists/claude.list) | [claude.conf](v2/beta/single/claude.conf) |
| Meta Muse | [muse.list](v2/beta/lists/muse.list) | [muse.conf](v2/beta/single/muse.conf) |
| 二代 Siri / Apple Intelligence | [siri2.list](v2/beta/lists/siri2.list) | [siri2.conf](v2/beta/single/siri2.conf) |
| 三代 Siri AI（含二代） | [siri3.list](v2/beta/lists/siri3.list) | [siri3.conf](v2/beta/single/siri3.conf) |
| Telegram 推送 | [telegram.list](v2/beta/lists/telegram.list) | [telegram.conf](v2/beta/single/telegram.conf) |

[全部专项](v2/beta/lists/all.list) · [扫码或复制订阅地址](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/tree/main#扫码导入) · [国内白名单与广告上游](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/tree/main#规则上游与维护)

---

## Meta Muse

主要来源如下。

1. **[juner922/muse-loon-rules](https://github.com/juner922/muse-loon-rules)** 的 `MuseAI.list`
   - 基于 Meta Muse 客户端二进制逆向分析（[mahdi-salmanzade/meta-muse-teardown](https://github.com/mahdi-salmanzade/meta-muse-teardown)）
   - 经 NodeSeek、Linux.do、V2EX 等社区用户实测日志交叉核实
   - 覆盖 Muse 专用域名（`muse.ai`、`metaaivm.com`、`ecto1usercontent.com`、Hatch/Secure VM 相关等）以及 Meta 账号与社交基础设施（Facebook / Instagram / WhatsApp）

2. **[VPSDance/ai-proxy-rules](https://github.com/VPSDance/ai-proxy-rules)** 的 `meta-ai.list`
   - 补充通用 Meta AI / Llama 相关域名（`ai.meta.com`、`llama.com`、`llamameta.net`、`atmeta.com` 等）
   - juner922 的清单侧重 Muse 专用后端，VPSDance 补充其他 Meta AI 产品。

V1 记录的社区实测最小集合为 `muse.ai`、`meta.com` 和 `metaaivm.com`。当时有用户反馈出口地区和节点类型会影响可用性。完整规则还覆盖 Meta 账号、Facebook、Instagram 和 WhatsApp，其他使用这些域名的流量也可能走代理。

---

## 二代 Siri

Apple Intelligence + ChatGPT 扩展 / Private Cloud Compute 相关域名。

核心域名包括以下几类。
- `guzzoni.apple.com`（Siri / 听写主网关）
- `smoot.apple.com`（Siri / Spotlight / Lookup 搜索）
- `apple-relay.*`（Private Cloud Compute / Private Relay 中继，含 Cloudflare、Fastly 等）
- `mask.icloud.com` / `mask-api.icloud.com` / `mask-*.apple-dns.net` 等
- `gspe1-ssl.ls.apple.com`（定位服务）
- `cp4.cloudflare.com`
- `apple-intelligence` 关键字

**主要来源**

1. **Apple 官方文档** [Use Apple products on enterprise networks](https://support.apple.com/en-us/101555)
   可核对 Apple Intelligence、Siri、搜索和中继的主机。社区补充项单独列在下方。

2. **社区规则仓库**
   - [ma-wenqian/ai-proxy-rules](https://github.com/ma-wenqian/ai-proxy-rules) 的 `rules/apple-intelligence.list`（较完整的 Apple Intelligence / Siri / Private Relay 集合）
   - [iab0x00/ProxyRules](https://github.com/iab0x00/ProxyRules) 的 `Rule/AppleIntelligence.txt`（简洁实用版，含 wildcard）
   - [LingJingMaster/Shadowrocket-Rules](https://github.com/LingJingMaster/Shadowrocket-Rules) 的 `AI.list`（Apple Intelligence 部分）
   - [Accademia/Additional_Rule_For_Clash](https://github.com/Accademia/Additional_Rule_For_Clash) 的 `AppleAI/AppleAI_Domain.yaml`（基于官方文档整理）
   - [blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script) PR #1628（AppleIntelligence 规则，参考官方文档）

3. **Johnshall 仓库用户反馈**
   [Issue #565](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever/issues/565) 中用户提交的最小可用集（`guzzoni` + `apple-relay.*` + `smoot` + `gspe1-ssl.ls.apple.com` + `cp4.cloudflare.com`）。

4. 其他社区实测与 v2fly / MetaCubeX 等规则集的补充讨论。

早期 Apple Intelligence / Siri 2 社区实测规则整理，持续维护在本仓库。

---

## 三代 Siri

在二代基础上增加 iOS 27 Siri AI 云端接入点。
- `seed.siri.apple.com` / `seed-sequoia.siri.apple.com` / `seed-swallow.siri.apple.com`
- `api-siri-prod.apple.com`
- `mask-api.fe2.apple-dns.net`
- `apple-carry-relay.cloudflare.com` / `apple-relay.akamaized.net`
- `probe.icloud.com` / `metrics.icloud.com`
- `siri.apple.com` / `siri.com` 后缀

**主要来源**

1. **iOS 27 Siri AI 社区实测与抓包**
   - [V2EX 帖子 非国行 iPhone 开启 iOS27 new siri 规则分享](https://www.v2ex.com/t/1241284)（含 `seed.siri.apple.com`、`probe.icloud.com`、`metrics.icloud.com`、`api-siri-prod.apple.com` 等）
   - [Hawaiine/mihomo-rules](https://github.com/Hawaiine/mihomo-rules) 的 `ruleset/SiriAI/SiriAI.yaml`
   - 其他社区 Issue 与用户反馈（如 Kianuni 相关仓库讨论）

2. **新增接入点整理**
   在二代核心域名基础上，根据 iOS 27 系统抓包与社区实测持续追加的云端域名（seed 系列、api-siri-prod、apple-carry-relay 等）。

3. 参考 [BrownieCoder/SiriAI-RouteKit](https://github.com/BrownieCoder/SiriAI-RouteKit) 等针对 Siri AI 的专门规则项目。

---

## Telegram 推送

针对 iPhone 锁屏时收不到 Telegram 通知的情况，将部分 Apple 推送服务（APNs）域名和网段交给代理。其他应用也共用 APNs。

清单覆盖以下目标。
- `push.apple.com` 及相关域名
- Apple 推送服务常用 IP 段（`17.249.0.0/16`、`17.252.0.0/16`、`17.57.144.0/22`、`17.188.128.0/18` 等，含 IPv6）

**来源**
- 社区实测方案（主要来自 X / 小火箭用户分享）
- [Apple 的 APNs 连接与网段说明](https://support.apple.com/en-us/102266)可核对清单中的 IPv4 和 IPv6 网段。代理策略来自项目实测。

**V1 维护者的实测记录（2026-11-17）**

以下结果仅供相同环境排查时参考。
- 仅添加规则即可正常收到 Telegram 推送，**无需**开启「包括所有网络」和「包括 APNs」。
- 开启「包括所有网络」会导致 Apple Watch 网络连接异常（手表无法连网）。
- 建议保持这两个开关关闭，以兼顾 Telegram 推送和手表正常使用。

---

## Claude / Anthropic

这份清单覆盖 Claude 网页端、API 和 Claude Code。清单保留 IPv6 网段，完整配置中的 IPv6 开关由通用模板控制。

**覆盖范围**
- 核心与衍生域名包括 `anthropic.com`、`claude.ai`、`claude.com`、`claudeusercontent.com`、`clau.de`、`claudemcpclient.com`、`claudemcpcontent.com`、`claude.app`、`claude.dev`、`ant.dev` 等
- Claude Code 相关接入点包括 `api.anthropic.com`、`platform.claude.com`、`mcp-proxy.anthropic.com`、`downloads.claude.ai`、`bridge.claudeusercontent.com`、`code.claude.com`
- CDN、认证、监控遥测与推送涉及 Cloudflare / Bunny CDN、Auth0、Ghost、Datadog、Sentry、Statsig、Sift、Fathom、FCM（`fcmtoken.googleapis.com`）等
- 客服、支付与身份验证涉及 Intercom、Stripe、hCaptcha、Cloudflare Turnstile（`challenges.cloudflare.com`）、Persona（`withpersona.com`、`frompersona.com`）、Google Maps（`maps.googleapis.com`，用于 KYC 地址与位置核验）、Yoti（`yoti.com`）
- IP 与 ASN 兜底覆盖 IPv4 段（`34.8.0.0/16`、`160.79.104.0/21`、`153.61.208.0/20`、`153.61.224.0/22`）、Anthropic IPv6 段（`2607:6bc0::/32`）以及 `AS399358`（均带 `no-resolve`，合并进完整 `.conf` 时由脚本自动补齐 `PROXY` 策略）

**取舍说明**
- 不含桌面端进程规则（Shadowrocket 移动端不依赖 `PROCESS-NAME`）与 `geosite:` 语法，全部采用小火箭原生支持的显式规则。
- 暂未纳入全局 NTP 时间服务器分流（如 `geosite:category-ntp` / `DST-PORT,123`），避免在不支持 UDP 转发的节点上影响 iOS 系统自动对时。

**主要来源**

1. **社区维护的分流规则清单**
   - [Net.Coffee Claude 规则对照页](https://ip.net.coffee/claude/site.html)（交叉核对核心域名、KYC 核验域名 `withpersona.com` / `frompersona.com` / `maps.googleapis.com` 及 IPv6 段 `2607:6bc0::/32`）
   - [cleanip.io Claude 分流规则](https://cleanip.io/claude/rules)（Clash / Shadowrocket / Surge / Loon 完整可复制规则）
   - [cleanip.io Claude Code 分流规则](https://cleanip.io/claude/site)（基于官方文档的必需域名清单）
   - [claude403 规则分流配置](https://claude403.com/guide/routing/)（含核心域名、CDN、认证、监控等详细说明）

2. **Anthropic 官方资料**
   - [Claude Code 企业网络配置与访问要求](https://code.claude.com/docs/en/network-config#network-access-requirements)可用于核对核心接入点（`api.anthropic.com`、`claude.ai`、`claude.com`、`platform.claude.com` 等）

3. **社区实测与连接日志**
   - 用户抓包与连接日志交叉验证，补充客服（Intercom）、监控（Datadog / Sentry）、支付（Stripe）、风控与 KYC 验证（hCaptcha / Cloudflare / Persona / Google Maps / Yoti）等第三方域名
   - 相关讨论参考 [NodeSeek 整合规则帖](https://www.nodeseek.com/post-682343-1) 等

第三方登录、支付、监控服务和共享 IP 也可能被其他应用使用。它们来自社区规则和连接记录，官方要求只覆盖其中一部分。

V2 的 [DNS 设置](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/blob/main/policy/base.conf.in)沿用以下安排。
- 直连使用阿里 + 腾讯 DNS（`dns.alidns.com`、`doh.pub`）
- 默认使用 Cloudflare `1.1.1.1`，备用为 Google DNS，两者均带 `#proxy`。

---

## 整合与维护

[all.list](v2/beta/lists/all.list) 按 Siri 2、Siri 3、Meta Muse、Telegram 推送、Claude 的顺序去重。Siri 3 包含 Siri 2 的条目，整合版只保留一次。Standard 和 Lite 均在必要的本地规则之后、广告和国内规则之前匹配全部专项。单项版只在这一段载入选定专项，其余规则与 Lite 一致。

- 专项清单由维护者审核。调整时需同步维护各分项、合集、[构建校验](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/blob/main/build.py)和[回归测试](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/blob/main/tests/test_build.py)，并在此记录依据。
- [每日任务](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/actions/workflows/v2-daily.yml)刷新国内与广告数据，只能发布两份整合配置、五份单项配置、[构建清单](v2/beta/manifest.json)和 README 的规则数量。上游无法直接增删专项规则。
- V2 的 Johnshall 来源仅为 Standard 的广告后缀与 IPv4 拦截数据。完整来源、修改方式与许可见 [NOTICE](v2/beta/NOTICE)。

欢迎通过 Issue 或 PR 提交遗漏域名、规则冲突和可公开的依据。请先移除账号、节点、令牌和个人日志。

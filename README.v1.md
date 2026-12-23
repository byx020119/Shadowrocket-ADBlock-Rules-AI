<p align="center">
  <img src="./assets/banner.jpg" alt="Shadowrocket-ADBlock-Rules-AI" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/actions/workflows/daily-update.yml"><img src="https://img.shields.io/github/actions/workflow/status/byx020119/Shadowrocket-ADBlock-Rules-AI/daily-update.yml?branch=main&label=Daily%20Build" alt="Daily Build" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT" /></a>
</p>

面向中国大陆网络环境的 Shadowrocket AI 增强分流配置。基于 [Johnshall/Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever) 的白名单 + 去广告配置每日自动重建，专为海外 AI 服务与高频网络痛点提供开箱即用的分流优化。

## 已收录规则

| 服务 / 模块 | 说明 | 纯规则集（`RULE-SET`） |
| :--- | :--- | :--- |
| **二代 Siri** | Apple Intelligence / ChatGPT 扩展 / Private Cloud Compute | [`siri2.list`](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/lists/siri2.list) |
| **三代 Siri AI** | iOS 27 Siri AI（含二代域名与新增接入点） | [`siri3.list`](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/lists/siri3.list) |
| **Meta Muse** | Meta Muse 专用后端与 Meta AI 相关域名 | [`muse.list`](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/lists/muse.list) |
| **Claude** | Anthropic / Claude 与 Claude Code | [`claude.list`](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/lists/claude.list) |
| **Telegram 推送** | Telegram APNs 推送分流优化 | [`telegram.list`](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/lists/telegram.list) |
| **全部整合** | 以上全部规则合集（推荐） | [`all.list`](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/lists/all.list) |

> 已有自用 Shadowrocket / Surge / Loon 配置的用户，可直接复制上表右侧的 `.list` 直链按需引用；新手建议直接导入下方的整合 `.conf` 配置。

### 核心特性

- **每日自动同步**：GitHub Actions 每天定时拉取上游 Johnshall 最新白名单去广告配置并叠加最新规则。
- **内置防泄漏 DoH DNS**：所有 `.conf` 配置均已自动写入国内外分流 DoH，无需手动折腾 DNS。
- **Apple 智能定位适配**：自动移除 `skip-proxy` 中的 `*.ls.apple.com`，避免 Apple Intelligence / Siri 定位分流异常。

---

## 推荐：整合配置（一次导入全部）

包含上表全部规则，一次导入即可覆盖所有已收录服务：

```text
https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/configs/sr_top500_whitelist_ad_all.conf
```

<p align="center">
  <img src="https://api.qrserver.com/v1/create-qr-code/?size=280x280&margin=12&data=https%3A%2F%2Fraw.githubusercontent.com%2Fbyx020119%2FShadowrocket-ADBlock-Rules-AI%2Fmain%2Fconfigs%2Fsr_top500_whitelist_ad_all.conf" width="280" alt="All Config QR" />
</p>

**导入方式**：打开 Shadowrocket → 底部「配置」→ 右上角 **+** → 粘贴上方链接（或直接扫码）→ 点击下载后的配置 → **使用配置**。

**建议开启自动更新**：点击该配置右侧的 `i` 图标，开启自动更新（或定期手动更新），即可自动同步每日重建的新规则。

---

## 使用注意事项

- **节点建议**：Apple Intelligence、Meta Muse、Claude 对出口 IP 质量较敏感，建议使用**美国或新加坡住宅 IP / 家宽节点**，机房 IP 容易触发地区限制或进入等待名单。
- **Telegram 推送与 Apple Watch（2026-11-17 实测）**：使用本配置后 Telegram 推送可正常工作，**无需**开启「包括所有网络」和「包括 APNs」。开启「包括所有网络」会导致 Apple Watch 网络连接异常，建议保持这两个开关关闭。
- **内置 DNS 方案**：所有 `.conf` 配置均已写入以下三层 DoH 设置：
  - 直连 DNS：`https://dns.alidns.com/dns-query` + `https://doh.pub/dns-query`（阿里 + 腾讯，负责国内直连解析）
  - DNS 覆写：`https://1.1.1.1/dns-query#proxy`（强制经代理节点查询）
  - 备用 DNS：`https://dns.google/dns-query#proxy`（主解析器超时防断流，同样走代理）

---

## 单项完整配置（按需导入）

<details>
<summary>点击展开查看各单项配置链接与二维码</summary>

### Meta Muse

```text
https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/configs/sr_top500_whitelist_ad_muse.conf
```

<p align="center">
  <img src="https://api.qrserver.com/v1/create-qr-code/?size=220x220&margin=10&data=https%3A%2F%2Fraw.githubusercontent.com%2Fbyx020119%2FShadowrocket-ADBlock-Rules-AI%2Fmain%2Fconfigs%2Fsr_top500_whitelist_ad_muse.conf" width="220" alt="Muse QR" />
</p>

### 二代 Siri（Apple Intelligence / ChatGPT）

```text
https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/configs/sr_top500_whitelist_ad_siri2.conf
```

<p align="center">
  <img src="https://api.qrserver.com/v1/create-qr-code/?size=220x220&margin=10&data=https%3A%2F%2Fraw.githubusercontent.com%2Fbyx020119%2FShadowrocket-ADBlock-Rules-AI%2Fmain%2Fconfigs%2Fsr_top500_whitelist_ad_siri2.conf" width="220" alt="Siri 2 QR" />
</p>

### 三代 Siri（iOS 27 Siri AI）

```text
https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/configs/sr_top500_whitelist_ad_siri3.conf
```

<p align="center">
  <img src="https://api.qrserver.com/v1/create-qr-code/?size=220x220&margin=10&data=https%3A%2F%2Fraw.githubusercontent.com%2Fbyx020119%2FShadowrocket-ADBlock-Rules-AI%2Fmain%2Fconfigs%2Fsr_top500_whitelist_ad_siri3.conf" width="220" alt="Siri 3 QR" />
</p>

### Telegram 推送

```text
https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/configs/sr_top500_whitelist_ad_telegram.conf
```

<p align="center">
  <img src="https://api.qrserver.com/v1/create-qr-code/?size=220x220&margin=10&data=https%3A%2F%2Fraw.githubusercontent.com%2Fbyx020119%2FShadowrocket-ADBlock-Rules-AI%2Fmain%2Fconfigs%2Fsr_top500_whitelist_ad_telegram.conf" width="220" alt="Telegram QR" />
</p>

### Claude / Anthropic

```text
https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/configs/sr_top500_whitelist_ad_claude.conf
```

<p align="center">
  <img src="https://api.qrserver.com/v1/create-qr-code/?size=220x220&margin=10&data=https%3A%2F%2Fraw.githubusercontent.com%2Fbyx020119%2FShadowrocket-ADBlock-Rules-AI%2Fmain%2Fconfigs%2Fsr_top500_whitelist_ad_claude.conf" width="220" alt="Claude QR" />
</p>

</details>

---

## 规则来源与致谢

- 上游基础配置：[Johnshall/Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever)
- 各分流规则的详细来源、抓包依据与社区参考请见 [`RULES_SOURCES.md`](./RULES_SOURCES.md)

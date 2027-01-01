> [!NOTE]
> **2026 年 12 月 26 日 · V2 已转为正式版，现由 `main` 发布，已有订阅无需重新扫码。**
>
> - **V1 用户**：原 `main/configs/` 订阅继续获取 V1 更新，`main/lists/` 纯规则地址保留。旧版说明见 [v1 经典版](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/tree/v1)；想了解升级变化可看[相比 V1 解决了什么](#相比-v1-解决了什么)，需要时再选用下方 V2 配置。
> - **V2 测试用户**：原 `v2/v2/beta/` 下的 Standard、Lite、单项配置和纯规则继续同步正式版；已停更的 Routing 保留原文件。
> - **新用户**：直接[扫码导入](#扫码导入)，推荐 Standard（配置不含代理节点）。

<p align="center">
  <img src="./assets/banner.jpg" alt="Shadowrocket-ADBlock-Rules-AI" width="100%" />
</p>

<div align="center">

# Shadowrocket-ADBlock-Rules-AI · V2

面向中国大陆网络环境的 Shadowrocket 分流与去广告配置

[核心特色](#核心特色) · [扫码导入](#扫码导入) · [单项与纯规则](#单独导入专项规则) · [相比 V1](#相比-v1-解决了什么) · [分流与 DNS](#分流与-dns-设计) · [规则上游与维护](#规则上游与维护) · [规则来源](RULES_SOURCES.md) · [V1 经典版](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/tree/v1)

</div>

优先保障 **Claude / Claude Code、Meta Muse、Siri 2 / Siri 3、Telegram 推送** 稳定走代理，同时完整覆盖抖音、高德、微信等主流国内 App 与 CDN 直连。配置内置国内直连与代理分流 DoH，兼顾国内访问速度和海外服务防泄漏。

## 核心特色

- **开箱即用，极简操作**：不堆砌复杂策略组，扫码导入即可使用；同时提供五个专项的单项完整配置与纯规则 `.list`，全盘接管或按需拼装都很顺手。
- **专项最高优先级，防泄漏不绕路**：Claude / Claude Code、Meta Muse、两代 Siri 与 Telegram 推送全部锁在广告和国内规则之前；国内白名单经 `felixonmars` 与 `v2fly` 双源交叉核验，配合双层 DoH，海外服务不走本地 DNS，国内主流 App 也不绕路。
- **双档去广告，克制防误杀**：提供 **Standard**（全量广告拦截）与 **Lite**（仅拦双源复核的精确广告主机）两档；对于正常业务与广告共用父域的站点只放行精确根域，避免一刀切。
- **细节省心，每日自动构建**：锁屏正常收 Telegram 推送，无需开启容易影响 Apple Watch 联网的额外隧道开关；仓库每日自动同步上游并跑完回归测试后发布。

---

## 扫码导入

直接用 iPhone 相机扫码，在 Shadowrocket 中确认下载并启用即可（也可以复制订阅链接，到「配置 → 右上角 ＋」粘贴导入，首页「全局路由」选「配置」）。日常主力推荐 **Standard**，追求极简低误杀选 **Lite**。

<table>
  <tr>
    <th width="50%">Standard 标准版（推荐）</th>
    <th width="50%">Lite 轻量版</th>
  </tr>
  <tr>
    <td align="center">
      <img src="assets/qr/standard.png" width="210" alt="Standard 订阅二维码" /><br />
      <a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/standard.conf">复制 Standard 订阅链接</a>
    </td>
    <td align="center">
      <img src="assets/qr/lite.png" width="210" alt="Lite 订阅二维码" /><br />
      <a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/lite.conf">复制 Lite 订阅链接</a>
    </td>
  </tr>
  <tr>
    <td align="center">完整广告过滤（精确主机 + 广告后缀 + IPv4 拦截）</td>
    <td align="center">轻量广告过滤（仅拦截经交叉复核的精确广告主机）</td>
  </tr>
</table>

两档共用同一套专项代理、国内白名单和 DNS 设置，仅广告过滤范围不同，下方规则数量随[每日构建](manifest.json)自动更新：

| 规则构成 | Standard 标准版 | Lite 轻量版 |
| :--- | ---: | ---: |
| 专项优先代理 | <!--count:standard.p0-->133 | <!--count:lite.p0-->133 |
| 国内业务直连 | <!--count:standard.cn-->3,750 | <!--count:lite.cn-->3,750 |
| 广告拦截 | <!--count:standard.ads-->63,330 | <!--count:lite.ads-->663 |
| 本地、Apple 服务、海外例外与兜底 | <!--count:standard.other-->85 | <!--count:lite.other-->85 |
| **总计** | **<!--count:standard.total-->67,298** | **<!--count:lite.total-->4,631** |

> **开启自动更新**：导入远程配置后，在 Shadowrocket「设置 → 自动更新 → 配置」中打开自动后台更新（间隔选 1 天），并保持系统「后台 App 刷新」开启即可自动同步新版。原有 V2 订阅可直接刷新原地址，V1 用户可继续使用 [v1 分支](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/tree/v1)。

---

## 单独导入专项规则

上方的整合版已经内置全部五项规则。如果你只需要其中某一项，可以导入下表的**单项完整配置**（与 Lite 相同的分流与 DNS，只开启所选专项）；如果你想保留自己的 Shadowrocket 配置，复制右侧的 `.list` 直链，在现有配置的「规则」里添加 `RULE-SET`（策略选 `PROXY`）并排在广告和国内直连之前即可，也可以直接引用全量合集 [all.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/lists/all.list)。

| 专项 | 覆盖范围 | 单项完整配置 | 纯规则（`RULE-SET`） |
| :--- | :--- | :--- | :--- |
| **Claude / Claude Code** | Anthropic、登录认证、API 与开发工具 | [claude.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/single/claude.conf)（<!--count:claude.total-->4,556 条） | [claude.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/lists/claude.list)（<!--count:claude.p0-->58 条） |
| **Meta Muse** | Muse、Meta AI、账号与相关后端 | [muse.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/single/muse.conf)（<!--count:muse.total-->4,531 条） | [muse.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/lists/muse.list)（<!--count:muse.p0-->33 条） |
| **二代 Siri** | Apple Intelligence、PCC 与 ChatGPT 扩展 | [siri2.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/single/siri2.conf)（<!--count:siri2.total-->4,519 条） | [siri2.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/lists/siri2.list)（<!--count:siri2.p0-->21 条） |
| **三代 Siri** | 包含二代，补充新版 Siri AI 云端接入点 | [siri3.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/single/siri3.conf)（<!--count:siri3.total-->4,530 条） | [siri3.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/lists/siri3.list)（<!--count:siri3.p0-->32 条） |
| **Telegram 推送** | Apple 推送服务 APNs 域名与网段 | [telegram.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/single/telegram.conf)（<!--count:telegram.total-->4,508 条） | [telegram.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/lists/telegram.list)（<!--count:telegram.p0-->10 条） |

<details>
<summary>展开单项配置二维码</summary>
<br />

<table>
  <tr>
    <td align="center">
      <img src="assets/qr/claude.png" width="170" alt="Claude / Claude Code 单项配置二维码" /><br />
      <a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/single/claude.conf">Claude / Claude Code</a>
    </td>
    <td align="center">
      <img src="assets/qr/muse.png" width="170" alt="Meta Muse 单项配置二维码" /><br />
      <a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/single/muse.conf">Meta Muse</a>
    </td>
    <td align="center">
      <img src="assets/qr/siri2.png" width="170" alt="二代 Siri 单项配置二维码" /><br />
      <a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/single/siri2.conf">二代 Siri</a>
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="assets/qr/siri3.png" width="170" alt="三代 Siri 单项配置二维码" /><br />
      <a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/single/siri3.conf">三代 Siri</a>
    </td>
    <td align="center">
      <img src="assets/qr/telegram.png" width="170" alt="Telegram 推送 单项配置二维码" /><br />
      <a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/main/single/telegram.conf">Telegram 推送</a>
    </td>
    <td></td>
  </tr>
</table>

</details>

各专项域名的社区来源、实测记录与取舍说明见 [RULES_SOURCES.md](RULES_SOURCES.md)。

---

## 相比 V1 解决了什么

V1 是在 Johnshall `top500` 白名单去广告配置上直接叠加专项规则，平时够用，但在既要防海外服务 DNS 泄漏、又不想国内流量绕路的场景下，几个短板一直绕不开。V2 改用独立编译器重建后，主要解决了下面三个问题：

- **解决「防 DNS 泄漏」与「国内 App 绕路」的冲突**：V1 为了让 Claude 等海外服务不走本地 DNS，把默认解析设成了代理 DoH，但 `top500` 自带的国内白名单太窄，抖音、高德、腾讯云 PCDN 等大量未收录域名会被海外 DNS 解析到境外节点，从而跳过 `GEOIP,CN` 绕去代理。V2 引入了 `felixonmars` 与 `v2fly` 双源交叉核验的三千多条国内域名白名单，国内流量直接命中规则走阿里 / 腾讯直连 DoH，海外和长尾域名继续走代理 DoH，两边互不干扰。
- **广告过滤拆成两档，降低误杀**：V1 只有一套六万多条的重装拦截规则，想轻一点没得选。V2 拆出了 **Standard** 和 **Lite** 两档，其中 Lite 只拦几百条经交叉复核的精确广告主机；对于正常业务和广告共用父域的站点（如虎扑等），国内白名单也只放行精确根域，不再一刀切。
- **从「给上游打补丁」升级为带护栏的自动构建**：V1 直接给上游配置打补丁覆盖，上游规则一抽风就容易把配置带偏。V2 改为锁定上游提交与 SHA-256 从头编译，专项代理规则锁死在最高优先级（P0），每次发布前自动跑完离线回归测试和异常变动校验，遇到上游格式异常或大面积变动会自动保留上一版。

---

## 分流与 DNS 设计

```text
本地与私网直连 → 专项代理（P0） → 广告拦截 → 海外例外 → 国内业务与基础服务 → GEOIP,CN,DIRECT → FINAL,PROXY
```

- **双层 DoH 分流**：命中直连白名单的国内域名走阿里和腾讯 DoH；其余域名默认走 Cloudflare、备用走 Google 经代理查询，避免海外 AI 服务的相关域名走本地 DNS 解析（完整配置见 [policy/base.conf.in](policy/base.conf.in)）。
- **专项最高优先级**：五项专项规则排在广告和国内规则之前，不会受上游广告列表或国内白名单变动影响。
- **克制的国内白名单**：由 [policy/cn.toml](policy/cn.toml) 控制准入，新增后缀须同时通过 `felixonmars` 与 `v2fly` 双源核验。对于正常业务与广告共用父域的站点（如虎扑等），只收录精确根域名，不连带放行广告子域。
- **Apple 服务**：[系统更新](https://support.apple.com/zh-cn/101555)的目录和下载主机、商店静态资源走直连。国内 iCloud 的 `.cn` 域名直连，共用的 `icloud-content.com` 按目标 IP 分流，境内直连、境外走代理。规则无法识别 Apple 账户地区。Siri、专用代理和推送继续按所选专项处理。
- **Telegram 推送与 Apple Watch**：导入配置后即可正常接收锁屏通知，**无需**开启 Shadowrocket 的「包括所有网络」和「包括 APNs」——开启「包括所有网络」容易引起 Apple Watch 断网，保持关闭即可。
- **节点建议**：Claude、Meta Muse、Apple Intelligence 对出口 IP 质量比较敏感，建议搭配稳定的美国或新加坡原生 / 家宽节点使用。

---

## 规则上游与维护

[![上游规则来源与构建流程](assets/upstreams.svg)](assets/upstreams.svg)

[每日构建工作流](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/actions/workflows/v2-daily.yml)会自动拉取上游最新提交并重新构建，通过全部回归测试且内容有变化时自动发布新版配置、[构建清单](manifest.json)及本页规则数。五项[专项清单](lists/)和[基础模板](policy/base.conf.in)由人工审核维护。

<details>
<summary>查看上游来源与筛选方式</summary>
<br />

| 上游 | 使用的文件 | 处理方式 |
| :--- | :--- | :--- |
| [felixonmars/dnsmasq-china-list](https://github.com/felixonmars/dnsmasq-china-list) | [accelerated-domains.china.conf](https://github.com/felixonmars/dnsmasq-china-list/blob/master/accelerated-domains.china.conf) | 提取国内加速域名，丢弃上游自带的 DNS 地址 |
| [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community) | [data/](https://github.com/v2fly/domain-list-community/tree/master/data) | 核对产品归属与 [geolocation-cn](https://github.com/v2fly/domain-list-community/blob/master/data/geolocation-cn)，排除境外例外与广告标签 |
| [AWAvenue-Ads-Rule](https://github.com/TG-Twilight/AWAvenue-Ads-Rule) | [Only Ads 规则集](https://github.com/TG-Twilight/AWAvenue-Ads-Rule/blob/main/Filters/AWAvenue-Ads-Rule-Surge-RULE-SET-Only.Ads.list) | 提取精确广告主机，排除专项命中项后交由 anti-AD 复核 |
| [anti-AD](https://github.com/privacy-protection-tools/anti-AD) | [anti-ad-surge.txt](https://github.com/privacy-protection-tools/anti-AD/blob/master/anti-ad-surge.txt) | 用于复核 AWAvenue 候选主机及国内白名单冲突检查，不整表导入 |
| [Johnshall/Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever) | [sr_ad_only.conf](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever/blob/release/sr_ad_only.conf) | 仅 Standard 版启用其中的广告后缀与 IPv4 拦截，并对已被覆盖的精确项去重 |

</details>

<details>
<summary>本地复现与维护命令</summary>
<br />

环境要求 Python 3.12+，在仓库根目录执行：

```bash
python3 -B -m unittest discover -s tests -v       # 运行离线回归测试
python3 -B build.py verify                        # 按 manifest 校验上游并建立缓存
python3 -B build.py offline                       # 使用本地缓存离线重建校验
python3 -B build.py update --out .cache/candidate # 拉取最新上游并生成候选产物
```

V2 构建会同步推送到 `v2` 兼容分支，[V1 构建](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/actions/workflows/daily-update.yml)会同步更新 `main/configs/` 和 `v1` 分支。如需暂停对应版本的自动发布，将仓库变量 `V2_PAUSED` 或 `V1_PAUSED` 设为 `true` 即可（未暂停时手动触发工作流默认仅运行检查，勾选 `publish` 后才会发布）。

</details>

---

## 致谢

感谢以下开源仓库与社区项目为本项目提供上游数据、规则参考与排查思路：

- **上游规则与基础数据**：[felixonmars/dnsmasq-china-list](https://github.com/felixonmars/dnsmasq-china-list)、[v2fly/domain-list-community](https://github.com/v2fly/domain-list-community)、[TG-Twilight/AWAvenue-Ads-Rule](https://github.com/TG-Twilight/AWAvenue-Ads-Rule)、[privacy-protection-tools/anti-AD](https://github.com/privacy-protection-tools/anti-AD)、[Johnshall/Shadowrocket-ADBlock-Rules-Forever](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever)
- **Meta Muse 参考**：[juner922/muse-loon-rules](https://github.com/juner922/muse-loon-rules)、[mahdi-salmanzade/meta-muse-teardown](https://github.com/mahdi-salmanzade/meta-muse-teardown)、[VPSDance/ai-proxy-rules](https://github.com/VPSDance/ai-proxy-rules)
- **Siri / Apple Intelligence 参考**：[ma-wenqian/ai-proxy-rules](https://github.com/ma-wenqian/ai-proxy-rules)、[iab0x00/ProxyRules](https://github.com/iab0x00/ProxyRules)、[LingJingMaster/Shadowrocket-Rules](https://github.com/LingJingMaster/Shadowrocket-Rules)、[Accademia/Additional_Rule_For_Clash](https://github.com/Accademia/Additional_Rule_For_Clash)、[blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script)、[Hawaiine/mihomo-rules](https://github.com/Hawaiine/mihomo-rules)、[BrownieCoder/SiriAI-RouteKit](https://github.com/BrownieCoder/SiriAI-RouteKit)

更多专项文档、社区帖子与实测出处见 [RULES_SOURCES.md](RULES_SOURCES.md)；构建版本与文件哈希见 [manifest.json](manifest.json)。

友情链接 · [<img src="assets/linux-do.svg" width="20" height="20" align="absmiddle" alt="" /> LINUX DO](https://linux.do/)

## 许可

本项目自有代码与文档采用 [MITNC-1.1](LICENSE)（[MIT + No Capture](https://github.com/the-shop/mitnc/tree/v1.1)）。

<p align="center">
  <img src="./assets/banner.jpg" alt="Shadowrocket-ADBlock-Rules-AI" width="100%" />
</p>

# V2 Beta 分流配置

Claude 与 Claude Code、Meta Muse、Siri 2、Siri 3、Telegram 推送优先走代理。两档共用国内白名单和 DNS 设置，区别在广告过滤范围。选择一档导入，另行配置代理节点。

| 规则数量 | Standard 标准版 | Lite 轻量版 |
| :--- | ---: | ---: |
| **总计** | **<!--count:standard.total-->64,208** | **<!--count:lite.total-->4,590** |
| 专项优先代理 | <!--count:standard.p0-->135 | <!--count:lite.p0-->135 |
| 国内业务直连 | <!--count:standard.cn-->3,755 | <!--count:lite.cn-->3,755 |
| 广告拦截 | <!--count:standard.ads-->60,254 | <!--count:lite.ads-->636 |
| 其他分流 | <!--count:standard.other-->64 | <!--count:lite.other-->64 |

按完整配置 `[Rule]` 段的有效行统计，随[每日构建](v2/beta/manifest.json)同步更新。其他分流包括本地网络、海外例外、基础服务和兜底。域名后缀可覆盖多个子域名。

## 扫码导入

建议先试 **Standard**。用 iPhone 相机扫码，在 Shadowrocket 中确认下载并选用配置。也可以复制二维码下方的订阅链接，到「配置」页点右上角的「＋」导入。

| **Standard 标准版** | **Lite 轻量版** |
| :---: | :---: |
| <img src="v2/qr/standard.png" width="220" alt="Standard 订阅二维码"> | <img src="v2/qr/lite.png" width="220" alt="Lite 订阅二维码"> |
| [Standard 订阅链接](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/standard.conf) | [Lite 订阅链接](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lite.conf) |
| 精确主机、广告后缀和 IP 拦截 | 只拦截复核过的精确广告主机 |

已有 Standard、Lite 或单项订阅可沿用原地址。旧 Routing 链接仅保留历史配置。[V1 用户可继续使用 main 分支](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/tree/main)。

**自动更新**　[GitHub 每天检查上游](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/actions/workflows/v2-daily.yml)。首次导入远程配置后，在 Shadowrocket 的「设置 → 自动更新 → 配置」里开启自动后台更新，间隔选 1 天，并允许 iOS 后台 App 刷新。设备实际刷新时间由系统安排。远程更新会覆盖本地编辑，详见[客户端更新说明](https://github.com/LOWERTOP/Shadowrocket#自动更新)。

## 单独导入专项规则

**想直接使用一项**　复制下表的 `.conf` 链接，或展开下方二维码扫码。每份单项配置沿用 Lite 的 DNS、国内白名单、广告过滤和代理兜底，只优先匹配所选专项。选用一份完整配置会替换当前生效的配置。需要同时保护多个专项时，建议使用上方整合版。

**想保留自己的配置**　复制 `.list` 直链，在现有配置的「规则」中添加 `RULE-SET`，策略选 `PROXY`，排在必要的本地规则之后、广告和国内直连之前。可以按需组合，也可引用 [all.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lists/all.list)。纯规则不改 DNS。整合版已内置全部专项。

| 专项 | 覆盖范围 | 单项配置 · 总条数 | 纯规则 · 专项条数 |
| --- | --- | --- | --- |
| **Claude / Claude Code** | Anthropic、登录验证、API 与开发工具 | [claude.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/claude.conf) · <!--count:claude.total-->4,515 | [claude.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lists/claude.list) · <!--count:claude.p0-->60 |
| **Meta Muse** | Muse、Meta AI、账号与相关后端 | [muse.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/muse.conf) · <!--count:muse.total-->4,488 | [muse.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lists/muse.list) · <!--count:muse.p0-->33 |
| **二代 Siri** | Apple Intelligence、PCC 与 ChatGPT 扩展 | [siri2.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/siri2.conf) · <!--count:siri2.total-->4,476 | [siri2.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lists/siri2.list) · <!--count:siri2.p0-->21 |
| **三代 Siri** | 包含二代和新增 Siri AI 接入点 | [siri3.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/siri3.conf) · <!--count:siri3.total-->4,487 | [siri3.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lists/siri3.list) · <!--count:siri3.p0-->32 |
| **Telegram 推送** | 多个应用共用的 Apple 推送服务 APNs | [telegram.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/telegram.conf) · <!--count:telegram.total-->4,465 | [telegram.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lists/telegram.list) · <!--count:telegram.p0-->10 |

<details>
<summary><strong>展开五个单项配置的二维码</strong></summary>

| 专项 | 扫码导入完整配置 |
| :--- | :---: |
| [Claude / Claude Code](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/claude.conf) | <img src="v2/qr/claude.png" width="210" alt="Claude / Claude Code 单项配置二维码"> |
| [Meta Muse](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/muse.conf) | <img src="v2/qr/muse.png" width="210" alt="Meta Muse 单项配置二维码"> |
| [二代 Siri](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/siri2.conf) | <img src="v2/qr/siri2.png" width="210" alt="二代 Siri 单项配置二维码"> |
| [三代 Siri](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/siri3.conf) | <img src="v2/qr/siri3.png" width="210" alt="三代 Siri 单项配置二维码"> |
| [Telegram 推送](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/telegram.conf) | <img src="v2/qr/telegram.png" width="210" alt="Telegram 推送 单项配置二维码"> |

</details>

[查看手工整理的专项规则来源、实测记录与取舍](RULES_SOURCES.md)

## 规则上游与维护

[![上游规则来源、适用版本和更新流程](assets/upstreams.svg)](assets/upstreams.svg)

<details>
<summary>查看上游仓库、规则文件与筛选方式</summary>


| 上游 | 参与构建的文件 | 处理方式 |
| --- | --- | --- |
| [felixonmars](https://github.com/felixonmars/dnsmasq-china-list) | [accelerated-domains.china.conf](https://github.com/felixonmars/dnsmasq-china-list/blob/master/accelerated-domains.china.conf) | 从国内加速表提取域名，丢弃上游指定的 DNS 地址。 |
| [v2fly](https://github.com/v2fly/domain-list-community) | [data/](https://github.com/v2fly/domain-list-community/tree/master/data) | 核对产品归属与[国内分类](https://github.com/v2fly/domain-list-community/blob/master/data/geolocation-cn)，识别境外例外、广告、遥测和共享服务。 |
| [AWAvenue](https://github.com/TG-Twilight/AWAvenue-Ads-Rule) | [Only.Ads](https://github.com/TG-Twilight/AWAvenue-Ads-Rule/blob/main/Filters/AWAvenue-Ads-Rule-Surge-RULE-SET-Only.Ads.list) | 只取精确主机，排除命中专项代理规则的条目，交给 anti-AD 复核。 |
| [anti-AD](https://github.com/privacy-protection-tools/anti-AD) | [anti-ad-surge.txt](https://github.com/privacy-protection-tools/anti-AD/blob/master/anti-ad-surge.txt) | 只保留其后缀能覆盖的候选主机，参与国内白名单冲突检查。两档都不导入整表。 |
| [Johnshall](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever) | [sr_ad_only.conf](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever/blob/release/sr_ad_only.conf) | 仅 Standard 启用其中的广告后缀和 IPv4 拒绝规则，删除已被后缀覆盖的重复精确项。 |

anti-AD 的[来源说明](https://github.com/privacy-protection-tools/anti-AD#special-thanks-to)也列有 AWAvenue，因此两者的重合只用于筛选。Sukka 等对照库仅用于前期研究。上游链接指向各自维护的分支，当前配置实际采用的提交和哈希见[构建清单](v2/beta/manifest.json)。

</details>

### 项目独立维护的规则

Claude、Meta Muse 等[专项规则](v2/beta/lists/)由维护者逐项审核，官方资料、社区参考和实测记录见 [RULES_SOURCES.md](RULES_SOURCES.md)。DNS、系统旁路、手工例外和兜底由[配置模板](policy/base.conf.in)控制。每日任务不会修改这些文件。

### 分流顺序

必要的本地和私网规则 → 专项代理 → 广告 → 海外例外 → 国内业务与基础服务 → GEOIP,CN,DIRECT → FINAL,PROXY。

- 三代 Siri 包含二代。Telegram 所用的 APNs 通道与其他应用共用。
- 直连使用阿里、腾讯 DoH。默认 Cloudflare、备用 Google DoH 标记为经代理查询。明确走代理的域名也可能由代理节点解析。保留原有系统旁路和 IPv6 选项。未识别的域名仍有机会命中中国地址直连。实际 DNS 出口、服务可用性和区域限制还取决于客户端、节点与账号。
- 配置不含节点、证书、解密和脚本。域名过滤难以区分同一主机提供的内容与广告。

### 国内白名单如何增删

两档使用同一份[准入策略](policy/cn.toml)。保留原有产品、基础域名和精确主机。新增后缀要求 felixonmars 加速表、v2fly 指定文件及国内分类路径同时支持。仅允许指定品牌与资源名称自动扩展。完全陌生的产品先复核，撤销来源或改为不合格标签则从扩展层移除。

部分正常业务和广告共用父域，只收录经过审核的精确根主机。例如 `hupu.com` 命中精确直连，不会因此让 `adx.hupu.com` 直连。没有命中域名策略时还会判断地址。Claude、Muse、两代 Siri 和 APNs 的优先级高于广告和国内规则，另将 v2fly Meta AI 清单中的 `vibes.ai` 明确列为海外代理例外。

## 更新和审计

[输入版本、哈希、数量与例外](v2/beta/manifest.json) ｜ [来源与许可](v2/beta/NOTICE)

[V2 每日更新](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/actions/workflows/v2-daily.yml)计划于北京时间每天 **10:17** 运行，GitHub 可能延迟调度。定时入口在 [main](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/blob/main/.github/workflows/v2-daily.yml)，只向 `v2` 发布。

1. [下载脚本](sources.py)先锁定上游仓库的提交，按版本获取文件并记录 SHA-256。
2. [构建脚本](build.py)从头筛选，重新计算新增和撤销。上游删除一条规则后，其他有效来源仍可能覆盖同一目标。
3. 复核专项优先级、广告、国内业务和变更幅度。下载失败、格式异常或测试失败时保留上一版。
4. 七份配置一起校验。仅在配置变化且分支仍与测试版本一致时，才将变更的配置、清单和 README 中的规则数量一起提交。没有变化就跳过发布。

<details>
<summary>维护者复现、暂停和回滚</summary>

手动运行工作流时默认只检查，勾选 `publish` 后可发布通过测试的变化。将仓库变量 `V2_PAUSED` 设为 `true` 可暂停定时构建和所有自动发布，手动检查仍可运行。需要回滚时，先暂停，再在 `v2` 撤销对应的自动更新提交，确认测试通过后恢复。发生变化的批次保留 14 天输入与产物。

使用 Python 3.12 在仓库根目录复现。

```bash
python3 -B -m unittest discover -s tests -v
python3 -B build.py verify
python3 -B build.py offline
python3 -B build.py update --out .cache/candidate
```

第二行按清单校验上游并建立本地缓存，第三行用缓存离线重建。最后一行将配置、清单和带新计数的 README 写入候选目录，重复运行请选用不存在的目录。规则未变化时不生成目录。更新脚本不会提交或推送。

</details>

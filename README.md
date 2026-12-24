<p align="center">
  <img src="./assets/banner.jpg" alt="Shadowrocket-ADBlock-Rules-AI" width="100%" />
</p>

# V2 Beta 分流配置

Claude 与 Claude Code、Meta Muse、Siri 2、Siri 3、Telegram 推送优先走代理。两档共用国内白名单和 DNS 设置，区别在广告过滤范围。选择一档导入，另行配置代理节点。

## 扫码导入

建议先试 **Standard**。用 iPhone 相机扫码，在 Shadowrocket 中确认下载并选用配置。也可以复制二维码下方的订阅链接，到「配置」页点右上角的「＋」导入。

| **Standard 标准版** | **Lite 轻量版** |
| :---: | :---: |
| <img src="v2/qr/standard.png" width="220" alt="Standard 订阅二维码"> | <img src="v2/qr/lite.png" width="220" alt="Lite 订阅二维码"> |
| [Standard 订阅链接](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/standard.conf) | [Lite 订阅链接](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lite.conf) |
| 精确主机、广告后缀和 IP 拦截 | 只拦截复核过的精确广告主机 |

已有 Standard 订阅可直接刷新，地址不变。旧 Routing 和单项完整配置保留原链接，停止更新。需要继续接收新规则的用户可改订以上任一版本。[V1 用户继续使用 main 分支](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/tree/main)。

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

[Claude](v2/beta/lists/claude.list)、[Meta Muse](v2/beta/lists/muse.list) 等[专项规则](v2/beta/lists/)由维护者结合[项目原有来源](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/blob/938364f28a6efa1354c8e5dd27cbb4b695e156da/RULES_SOURCES.md)与使用反馈逐项复核。DNS、系统旁路、手工例外和兜底顺序由[配置模板](policy/base.conf.in)控制。每日更新仅写入配置和构建清单。

### 分流顺序

必要的本地和私网规则 → 专项代理 → 广告 → 海外例外 → 国内业务与基础服务 → GEOIP,CN,DIRECT → FINAL,PROXY。

- [全部专项](v2/beta/lists/all.list) ｜ [Claude](v2/beta/lists/claude.list) ｜ [Muse](v2/beta/lists/muse.list) ｜ [Siri 2](v2/beta/lists/siri2.list) ｜ [Siri 3](v2/beta/lists/siri3.list) ｜ [Telegram](v2/beta/lists/telegram.list)。完整配置已内置，无须重复添加。Telegram 的 APNs 通道与其他应用共用。
- 直连使用阿里、腾讯 DoH。默认 Cloudflare、备用 Google DoH 标记为经代理查询。保留原有系统旁路和 IPv6 选项。未识别的域名仍有机会命中中国地址直连。实际 DNS 出口、服务可用性和区域限制还取决于客户端、节点与账号。
- 配置不含节点、证书、解密和脚本。域名过滤难以区分同一主机提供的内容与广告。

### 国内白名单如何增删

两档使用同一份[准入策略](policy/cn.toml)。保留原有产品、基础域名和精确主机。新增后缀要求 felixonmars 加速表、v2fly 指定文件及国内分类路径同时支持。仅允许指定品牌与资源名称自动扩展。完全陌生的产品先复核，撤销来源或改为不合格标签则从扩展层移除。

部分正常业务和广告共用父域，只收录经过审核的精确根主机。例如 `hupu.com` 命中精确直连，不会因此让 `adx.hupu.com` 直连。没有命中域名策略时还会判断地址。Claude、Muse、两代 Siri 和 APNs 的优先级高于广告和国内规则，另将 v2fly Meta AI 清单中的 `vibes.ai` 明确列为海外代理例外。

## 更新和审计

[输入版本、哈希、数量与例外](v2/beta/manifest.json) ｜ [来源与许可](v2/beta/NOTICE)

**Beta 阶段尚未启用定时发布。** 当前由维护者更新，提交到 v2 后自动运行测试。以下是计划中的每日更新流程，设备在刷新订阅后使用新版。

1. [下载脚本](sources.py)先锁定上游仓库的提交，按版本获取文件并记录 SHA-256。
2. [构建脚本](build.py)从头筛选，重新计算新增和撤销。上游删除一条规则后，其他有效来源仍可能覆盖同一目标。
3. 复核专项优先级、广告、国内业务和变更幅度。下载失败、格式异常或测试失败时保留上一版。
4. 仅当配置内容发生变化且校验通过时，同时更新 Standard、Lite 和构建清单。

维护者使用 Python 3.12，在本目录执行。

```bash
python3 -B -m unittest discover -s tests -v
python3 -B build.py verify
python3 -B build.py offline
python3 -B build.py update --out .cache/candidate
```

第二行按清单校验上游并建立本地缓存，第三行用缓存离线重建。最后一行只把变化写入新的候选目录，重复运行请选用不存在的目录。规则未变化时不生成目录。更新脚本不会提交或推送。

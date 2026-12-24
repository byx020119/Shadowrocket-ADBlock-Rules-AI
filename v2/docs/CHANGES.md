# V2 Beta 迁移说明

## 国内常用 App 更新

相对 [首版 Beta](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/tree/d94504e85e7fbb25573eeab1fff4c935dacd12ec)，新增 215 条直连后缀和 6 条精确直连主机。另有 9 条区域代理例外。Standard 从 783 条变为 1,013 条，Routing 从 513 条变为 743 条，计数包含 GEOIP 和 FINAL。

- 国内产品和媒体规则从 326 条增至 547 条。筛选范围扩至 60 个 v2fly 文件，并保留 felixonmars 精选后缀。两者沿用本分支原有的锁定提交。
- 对 `bytednsdoc.com`、`bytetos.com` 和 `doupay.com` 使用后缀直连。对 `cdn.ynuf.aliapp.org` 使用精确直连，保留 `zjcdn.com` 下两条精确视频规则。未增加整段 IP、共享云存储父域或 ASN 直连。
- 微博的七个海外子域和中国移动的两个香港测速域名按上游 `@!cn` 标记优先代理。已有的国内微博和视频等常规入口保持直连。
- 五个专项的规则、优先级、广告集合、DNS、GEOIP、FINAL 和二维码地址沿用上一版。无需替换 V1 订阅。

## 保留

- 原始基线为本仓库 [8d15e35](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/tree/8d15e354495f5cf90726f17620c08673cf8a2be2)。旧六份 `.conf` 与六份 `.list` 的路径未变。V2 的订阅路径独立，不替换旧订阅。
- 五个专项全部并列维护。初始快照含 Siri 2 的 21 条、Siri 3 继承的 21 条及新增 11 条、Muse 33 条、Claude 60 条和 Telegram 推送 10 条。初始去重并集为 135 条。以当前 [manifest](../beta/manifest.json) 为准。
- 保留国内阿里和腾讯 DoH、默认 Cloudflare 及备用 Google 经代理查询的设置，首版保留 IPv6 开关基线。解析器的实际使用还受客户端版本、节点解析、缓存和 App 自行解析影响。

## 改动

- V2 使用独立模板和锁定的本地数据。去掉 V1 整份 Johnshall Top500 模板、其广告与海外大表、远程 AppleNews、URL 改写和 MITM 段。部分 V1 显式直连或代理站点现在要由地址判断，旧站点行为可能改变。
- 保留基本私网及本地服务直连，按需用 no-resolve。精简 skip-proxy，移除与 Siri 专项重合的 seed-sequoia.siri.apple.com。没有照搬旧的 bypass-tun 长表。系统层接管以设备实际情况为准。
- 精选国内产品域和媒体主机。对 WeTV、国际版哔哩哔哩、海外短视频等设置代理例外。保留 App Store、时间同步及常用国内应用直连。未知非中国地址最终代理。
- Standard 和五份单项配置采用 AWAvenue Only.Ads 的精确主机子集。未经选取的条目、IP、关键词和后缀不进入广告层。Routing 省去这一层。广告覆盖与 V1 不同，实际误拦率待验证。
- V2 不在设备上临时下载多个第三方列表。全量配置只需一次下载，外部输入版本见 [来源锁](../sources.lock.json)。

## 已知限制

为避免未经验证的缩减，首次 Beta 仍保留 V1 的宽关键词、共享支付与认证域、Meta 社交域以及部分较大的 IP 范围和 ASN。含 sentry、datadog 或 sift 的无关名称也可能被代理。清理这些规则需要按服务做独立对照。不能把清单视为服务商完整、独占或官方认证的网络清单。

APNs 使用系统共享连接。一个规则无法只指定 Telegram。存在 IPv6 规则也不代表所有 IPv6 流量已进入隧道。设备系统旁路、模块、场景覆盖、第三方 DNS 与节点切换都可能改变最终结果。

这是测试分支。静态检查只覆盖文本与已知样本。任何关键路径出现异常或缺少必要设备验证，暂不晋级稳定版。

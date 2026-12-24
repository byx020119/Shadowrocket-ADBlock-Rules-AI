<div align="center">

# Shadowrocket Routes · V2 Beta

**Siri 2　·　Siri 3　·　Meta Muse　·　Claude Code　·　Telegram 推送**

面向中国大陆 Wi-Fi 和蜂窝网络的 Shadowrocket 分流配置

[选择配置](#选择配置)　·　[五个独立专项](#五个独立专项)　·　[测试与回退](v2/docs/TESTING.md)　·　[返回 V1](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/tree/main)

</div>

> **自愿参加 Beta。** 正在使用原版的用户无需更换订阅。V2 沿用你选中的代理节点，不包含节点或账号。iPhone 实际分流和推送还需要真机验证。

## 选择配置

用 iPhone 相机扫下方二维码，按系统提示打开 Shadowrocket，确认下载并选用配置。第一次试用建议先用 **Routing**，确认常用服务正常后再体验 **Standard**。两份都包含五个专项，区别只有广告过滤。

<table>
<tr><th width="50%">Standard · 轻量去广告</th><th width="50%">Routing · 纯分流</th></tr>
<tr>
<td align="center"><a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/standard.conf"><img src="v2/qr/standard.png" width="232" alt="Standard 配置二维码"></a><br><a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/standard.conf">复制 Standard 配置链接</a></td>
<td align="center"><a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/routing.conf"><img src="v2/qr/routing.png" width="232" alt="Routing 配置二维码"></a><br><a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/routing.conf">复制 Routing 配置链接</a></td>
</tr>
<tr><td>五项保护、国内直连、代理兜底，另加精选精确广告主机。</td><td>相同的分流与 DNS，不拦广告。适合先做基线或定位误拦。</td></tr>
</table>

**同一部手机看 README**　长按对应链接复制，在 Shadowrocket 的「配置 → ＋」粘贴，下载后点选「使用配置」，首页「全局路由」选择「配置」。先保留旧配置。扫码没有唤起应用时也可用此方法。

<details>
<summary>展开原始订阅地址与备用二维码</summary>

备用码与 V1 相同，直接编码 HTTPS 地址。扫码后若只看到纯文本，复制网址到 Shadowrocket 的「配置 → ＋」。

Standard

<img src="v2/qr/standard-url.png" width="210" alt="Standard 原始地址">

```text
https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/standard.conf
```

Routing

<img src="v2/qr/routing-url.png" width="210" alt="Routing 原始地址">

```text
https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/routing.conf
```

</details>

二维码随仓库保存，采用 [Shadowrocket 配置导入格式](https://github.com/LOWERTOP/Shadowrocket/blob/57ef0b35d008f3560dc288f7766b7c2c3e7a5d2f/README.md#L1841-L1844)。链接指向本仓库 `v2` 分支的 `v2/beta/` 目录。**已订阅 V2 的用户可以更新原远程配置并重新选用。** 核对文件中是否有 `DOMAIN-SUFFIX,doupay.com,DIRECT` 和 `DOMAIN,cdn.ynuf.aliapp.org,DIRECT`。本地导入的副本需重新下载。

## 五个独立专项

五项同等优先。两个整合版都先处理这些专项，再处理广告、一般国内外服务和地址兜底。每一项都有独立来源、完整配置、纯规则与测试。

| 专项 | 重点保护范围 | 单项完整配置 | 纯规则 |
|---|---|---|---|
| **Siri 2** | Apple Intelligence、ChatGPT 扩展、PCC 中继 | [siri2.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/siri2.conf) | [siri2.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lists/siri2.list) |
| **Siri 3** | 继承 Siri 2，增加新版 Siri AI 接入点 | [siri3.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/siri3.conf) | [siri3.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lists/siri3.list) |
| **Meta Muse** | Muse、Meta AI、认证、媒体与相关后端 | [muse.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/muse.conf) | [muse.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lists/muse.list) |
| **Claude** | Claude、Anthropic、Claude Code、登录验证与 API | [claude.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/claude.conf) | [claude.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lists/claude.list) |
| **Telegram 推送** | Apple 推送服务 APNs 的域名与 IPv4 / IPv6 网段 | [telegram.conf](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/telegram.conf) | [telegram.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lists/telegram.list) |

五项纯规则合集 [all.list](https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/lists/all.list) 自动去重生成。`.list` 供已有自定义配置的用户通过 `RULE-SET` 引用，调用策略选择 `PROXY`。完整配置已经内置这些规则，避免重复叠加。

<details>
<summary><strong>展开五份单项配置的二维码</strong></summary>

单项版只包含指定专项、通用分流和轻量广告。需要多项保护请直接选整合版。切换配置会改变当前生效的规则。

#### Siri 2

<a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/siri2.conf"><img src="v2/qr/siri2.png" width="190" alt="Siri 2 配置二维码"></a>

```text
https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/siri2.conf
```

#### Siri 3

<a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/siri3.conf"><img src="v2/qr/siri3.png" width="190" alt="Siri 3 配置二维码"></a>

```text
https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/siri3.conf
```

#### Meta Muse

<a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/muse.conf"><img src="v2/qr/muse.png" width="190" alt="Meta Muse 配置二维码"></a>

```text
https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/muse.conf
```

#### Claude

<a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/claude.conf"><img src="v2/qr/claude.png" width="190" alt="Claude 配置二维码"></a>

```text
https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/claude.conf
```

#### Telegram 推送

<a href="https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/telegram.conf"><img src="v2/qr/telegram.png" width="190" alt="Telegram 推送 配置二维码"></a>

```text
https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/single/telegram.conf
```

</details>

## 国内常用 App

两份整合版和五份单项版使用相同的国内规则。下表列出适合在客户端检查的代表性场景。域名命中只说明这一条连接的策略，同一个 App 还可能使用第三方登录、共享 CDN 或纯 IP。

| 场景 | 覆盖示例 | 可检查的直连域名 |
|---|---|---|
| 视频与直播 | 抖音、视频号、哔哩哔哩、快手、腾讯视频、爱奇艺、优酷、芒果 TV | `douyinvod.com`、`wxlivecdn.com`、`ksapisrv.com`、`71edge.com` |
| 社交与音乐 | 微信、QQ、小红书、微博、知乎、豆瓣、网易云音乐、QQ 音乐 | `weixinbridge.com`、`xhscdn.com`、`weibocdn.com`、`music.126.net` |
| 购物与支付 | 淘宝、天猫、闲鱼、京东、拼多多、美团、饿了么、支付宝 | `goofish.com`、`pddcdn.com`、`elemecdn.com`、`cdn.ynuf.aliapp.org` |
| 网盘与下载 | 百度网盘、夸克、阿里云盘、腾讯微云、115、123 云盘 | `baidupcs.com`、`pan.quark.cn`、`alipan.com`、`115cdn.com` |
| 办公与会议 | 飞书、钉钉、企业微信、腾讯会议、WPS | `feishucdn.com`、`work.weixin.qq.com`、`meeting.tencent.com` |
| 国内 AI | 豆包、DeepSeek、腾讯元宝、千问、Kimi | `doubao.com`、`deepseek.com`、`yuanbao.tencent.com`、`qianwen.com`、`kimi.com` |
| 出行与物流 | 高德、滴滴、携程、去哪儿、菜鸟、顺丰、中通 | `amap.com`、`didistatic.com`、`c-ctrip.com`、`cainiao.com` |
| 金融与运营商 | 银联、银行、东方财富、雪球、移动、联通、电信 | `95516.com`、`dfcfw.com`、`10086.cn`、`10010.com`、`189.cn` |

查看 [产品域名](v2/policy/cn/products.toml)、[补充后缀](v2/vendor/felix/selected.txt)、[精确主机](v2/policy/cn/hosts.list)、[视频主机](v2/policy/cn/media.list) 和 [海外例外](v2/policy/overseas.list)。部分入口已由 `.cn` 或产品父域覆盖。广告、海外例外和五个专项都在国内直连规则之前。

## 日常使用

- **节点与解析**　核心服务使用 `PROXY`。建议同一会话保持节点稳定。国内直连配置使用阿里与腾讯 DoH，默认与备用 DoH 使用 Cloudflare 和 Google 的代理查询。节点可能自己解析域名，客户端版本、系统旁路与应用自带解析都会影响实际路径。
- **国内网络**　对抖音、哔哩哔哩、小红书、微信、QQ、淘宝、京东、美团、支付宝等按产品选择规则。共享视频域名尽量只指定已确认的主机。未命中显式规则时交给 `GEOIP,CN,DIRECT`，其余走 `FINAL,PROXY`。
- **Telegram 与手表**　APNs 是多个 App 共用的系统推送通道。先沿用当前隧道开关，核对锁屏收推、切网重连及 Apple Watch。规则只作用于实际被接管的流量，不要求所有设备开启「包括所有网络」。
- **隐私与兼容**　配置无需证书、HTTPS 解密、外部脚本或实时远程规则集。Beta 初版保留 V1 的部分宽关键词与网段，也沿用 `ipv6 = false`。若出现登录、播放或通知异常，先切回原配置。不要公开上传数据库、订阅、节点、完整 URL 或凭据。

## 参与测试和维护

[验收顺序与问题反馈](v2/docs/TESTING.md) · [构建和更新](v2/docs/MAINTAINING.md) · [版本差异](v2/docs/CHANGES.md) · [产物清单](v2/beta/manifest.json) · [来源和许可证](v2/NOTICE)

原有 [main 分支](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI) 的六份配置、六份规则地址继续保留。V2 Beta 只在维护者审核并推送后变化。没有自动替换 V1、强制迁移或自动发布 Stable 的流程。

生成器代码沿用 [MIT](LICENSE)。第三方数据保留各自许可，含 AWAvenue 广告子集的配置及对应源文件见 [NOTICE](v2/NOTICE) 与 [许可证目录](v2/beta/licenses)。

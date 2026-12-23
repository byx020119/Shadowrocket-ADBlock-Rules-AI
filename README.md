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

二维码是随仓库保存的本地图片，内容采用 [Shadowrocket 配置导入格式](https://github.com/LOWERTOP/Shadowrocket/blob/57ef0b35d008f3560dc288f7766b7c2c3e7a5d2f/README.md#L1841-L1844)。链接指向本仓库的 `v2` 分支，分支中的目录是 `v2/beta/`。**若当前只在本地查看，需先推送这个分支才可使用 GitHub 地址。** 可以直接把本地 [Routing](v2/beta/routing.conf) 或 [Standard](v2/beta/standard.conf) 传到手机，从文件导入。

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

## 日常使用

- **节点与解析**　核心服务使用 `PROXY`。建议同一会话保持节点稳定。国内直连配置使用阿里与腾讯 DoH，默认与备用 DoH 使用 Cloudflare 和 Google 的代理查询。节点可能自己解析域名，客户端版本、系统旁路与应用自带解析都会影响实际路径。
- **国内网络**　对抖音、哔哩哔哩、小红书、微信、QQ、淘宝、京东、美团、支付宝等按产品选择规则。共享视频域名尽量只指定已确认的主机。未命中显式规则时交给 `GEOIP,CN,DIRECT`，其余走 `FINAL,PROXY`。
- **Telegram 与手表**　APNs 是多个 App 共用的系统推送通道。先沿用当前隧道开关，核对锁屏收推、切网重连及 Apple Watch。规则只作用于实际被接管的流量，不要求所有设备开启「包括所有网络」。
- **隐私与兼容**　配置无需证书、HTTPS 解密、外部脚本或实时远程规则集。Beta 初版保留 V1 的部分宽关键词与网段，也沿用 `ipv6 = false`。若出现登录、播放或通知异常，先切回原配置。不要公开上传数据库、订阅、节点、完整 URL 或凭据。

## 参与测试和维护

[验收顺序与问题反馈](v2/docs/TESTING.md) · [构建和更新](v2/docs/MAINTAINING.md) · [版本差异](v2/docs/CHANGES.md) · [产物清单](v2/beta/manifest.json) · [来源和许可证](v2/NOTICE)

原有 [main 分支](https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI) 的六份配置、六份规则地址继续保留。V2 Beta 只在维护者审核并推送后变化。没有自动替换 V1、强制迁移或自动发布 Stable 的流程。

生成器代码沿用 [MIT](LICENSE)。第三方数据保留各自许可，含 AWAvenue 广告子集的配置及对应源文件见 [NOTICE](v2/NOTICE) 与 [许可证目录](v2/beta/licenses)。

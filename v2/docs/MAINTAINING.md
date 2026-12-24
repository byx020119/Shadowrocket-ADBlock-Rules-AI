# 维护与发布

在仓库根目录执行以下命令。生成器使用 Python 3.12 标准库。普通构建、回放、差异检查和测试均不请求外网。

```sh
python3 -m v2.routes verify
python3 -m unittest discover -s tests -v
python3 -m v2.routes build --locked --offline
python3 -m v2.routes explain challenges.cloudflare.com --profile standard
python3 -m v2.routes explain wetv.qq.com --profile routing
python3 -m v2.routes explain 17.249.0.1
python3 -m v2.routes explain unknown.example --ip 203.0.113.7 --country SG
python3 -m v2.routes diff --base v2/beta/routing.conf --candidate v2/beta/standard.conf
```

`explain` 以第一条文本命中为准，同时列出后续可匹配项。IP、国家和 ASN 是外部提供的模拟输入，不会自动联网查询。没有命中且缺少地址判断依据时报告 UNRESOLVED。它不重现客户端的预匹配、缓存、系统接管或远程 DNS。

## 文件与策略

| 位置 | 用途 |
|---|---|
| `v2/policy/services/` | 独立维护五份纯规则。Siri 3 文件只存相对 Siri 2 的增量 |
| `v2/policy/profiles.toml` | 名称与继承。all 由编译器生成，禁止手改生成物 |
| `v2/policy/general.toml`、`local.list` | DNS、接管例外和局域网 |
| `v2/policy/overseas.list` | 国内父后缀前的境外例外 |
| `v2/policy/cn/` | 精选产品、基础设施和精确媒体主机 |
| `v2/policy/ads/approved.list` | 逐条选择的广告主机，仅允许上游原有的精确 DOMAIN |
| `v2/vendor/`、`v2/sources.lock.json` | 离线输入、原文件和本地子集 SHA-256、上游版本与许可 |
| `v2/routes/` | 模型、校验、编译、解释、对照、候选更新检查 |
| `v2/beta/` | 已生成的分支订阅、来源、许可证和哈希清单 |
| `v2/qr/` | 二维码 PNG、目标地址、内容及哈希 |
| `tests/` | 合成样本、五个专项、发布路径和失败场景 |

本地网络优先。随后是五个专项、已批准的精确广告例外、普通境外保护、国内产品与通用后缀、GEOIP 和唯一 FINAL。整合版包含全部五项。单项版只激活对应专项。Siri 3 始终包含 Siri 2。每次构建校验旧版专项覆盖下限，不能静默删除。单项和整合版使用同一份源。第三方数据不能覆盖 P0。

## 审查公开上游

国内规则分三类维护。在 `policy/cn/products.toml` 按上游文件名选择产品域名，通过 `vendor/felix/selected.txt` 补充后缀。共享资源只把已复核的主机加到 `policy/cn/hosts.list`，使用精确 `DOMAIN`。保留 `media.list` 的两条视频基线供 B2 诊断。增加规则时在 `tests/test_domestic.py` 同时检查业务主机、未知同级主机及海外版本。

新增父后缀前，检查所有已锁定文件的 `@!cn` 子域。例如微博和中国移动的区域例外同时需要上游标记和 `policy/overseas.list` 的显式批准。编译器拒绝缺失的例外、未经批准的交叉匹配，以及覆盖专项规则的普通直连或广告规则。

```sh
mkdir -p build
python3 -m v2.routes refresh --report-only > build/candidates.json
```

这是唯一需要联网的编译器命令。它读取三个固定 GitHub 仓库，先确定提交再读取文件，只输出差异报告。任何失败都先检查退出码，不能用空报告更新版本。不会写入策略或订阅。

1. 对照当前锁中的 repo、commit、path 和 SHA-256，检查变更及授权。v2fly 按产品逐项选取，不展开 include，不将海外、广告和遥测标签当作直连来源。已有父后缀可能仍覆盖子域，海外例外必须明确处理。
2. felixonmars 只提取经过审阅的域名，去掉上游解析器地址。报告只检查已选成员消失及全库哈希变化。审查新域名时从上游原文件提取，不把整个数据库加入直连。
3. 修改相应 vendor 快照、选择表与来源锁。原文件哈希和本地子集哈希分别填写。重跑 build、verify 和测试，检查 git diff。尤其复核更广的通配范围、跨策略遮蔽、字节级变化和新增来源许可。
4. `python3 -m v2.routes diagnostics` 仅在忽略的 build/diagnostics 下生成 V1 对照版。B1 只插入七个产品后缀，B2 只插入两个精确媒体主机，B3 取并集。保留原始 V1 作为对照，不要将诊断文件当作订阅发布。

## 分支和回滚

当前使用同仓 `v2` 分支，源码与准备试用的 Beta 文件一起审阅。GitHub Raw 地址中的第一个 v2 是分支，第二个 v2 是目录。自上次测试起只要路径没变，无需重做二维码。改路径时同步修改 BASE、README 和测试，用 `python3 -m pip install segno==1.6.6` 后运行 `python3 -m v2.qr_codes`，并独立解码验证。二维码不含节点。

分支 CI 仅有读取权限，先检查已提交文件，再从本地输入重建，不拉取最新规则、提交或发布。V1 原有的每日工作流只在本分支存档为 `v2/legacy/daily-update.yml.disabled`，不要把它恢复成可将 HEAD 强推到 main 的任务。main 的旧任务独立运行，不能直接合并整条测试分支或对 main 强推。

Beta 由维护者审核后推送。推送后检查 Raw 文件与 manifest 哈希、二维码导入和 [真机清单](TESTING.md)。出现异常时以新提交恢复同一已测版本的源码、锁和生成物。保留原 URL，避免重写分支历史。未来若设置独立 Stable 频道，直接复制验证过的文件并比对哈希，不再抓上游。本分支没有开启自动晋级或设置 V1 停更时间。

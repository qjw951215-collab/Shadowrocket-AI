# Shadowrocket · Siri AI 和 Apple 服务双出口

[项目与订阅总目录](https://github.com/qjw951215-collab/OpenClash-Loon-Rules#项目与订阅总目录) / 规则源 · Siri 和 ChatGPT · [Stash 版](https://github.com/qjw951215-collab/Apple-ai)

Shadowrocket module for separate Siri, Apple Intelligence, ChatGPT and Apple service routing using configurable outbound policies.

**快速入口 / Quick links：** [模块订阅](https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-AI/main/AppleAI.sgmodule) · [Stash 对应版](https://github.com/qjw951215-collab/Apple-ai)


两项参数默认为 `PROXY`，跟随首页选择的代理。要分开走两个节点，直接在「编辑参数」里分别填写本机节点的完整名称，无需创建代理分组。

| 编辑参数 | 负责的服务 | 默认值 |
| --- | --- | --- |
| 固定出口 | Siri、听写、Apple 搜索、Apple 智能、ChatGPT 和下列 6 条 iCloud 例外 | `PROXY` |
| Apple出口 | 其余 iCloud、App Store、Apple Music、系统更新和其他已列出的 Apple 服务 | `PROXY` |

## 更新与设置

已订阅的用户在 **配置 → 模块** 刷新原来的 **Siri AI + OpenAI**。新用户可用下面的地址添加模块。

~~~
https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-AI/main/AppleAI.sgmodule
~~~

1. 打开 **Siri AI + OpenAI → 编辑参数**。旧版「固定出口」继续负责 AI 服务。更新后检查该值，新参数「Apple出口」默认跟随首页。
2. 分别填写本机完整节点名或已存在的策略组名，保留名称中的空格和符号。也可以保留 `PROXY`。不要填写订阅链接或密码。模块不会自动创建节点或策略组。
3. 保存并启用模块，首页「全局路由」选择 **配置**，断开并重新连接。若同时使用其他模块，从上到下排为 **综合去广告 → Siri AI + OpenAI → 国内直连**，避免 `.cn` 直连规则优先匹配。
4. 在 **配置 → 测试规则** 检查匹配结果，再到连接记录核对实际出口。若节点改名或失效，请重新检查参数。

可选的「代理分组」入口在 **配置 → 当前使用的配置文件右侧 ⓘ → 代理分组 → ＋**。如果没有这个入口，直接填节点名即可。

两项都填 `PROXY` 时通常使用同一首页节点。要保持 AI 的独立出口，可只把「固定出口」填成指定节点名。照片同步、备份和系统更新可能消耗较多代理流量，如需普通 Apple 服务直连，可把「Apple出口」单独改为 `DIRECT`。

## Apple 出口直连时

把「Apple出口」设置为 `DIRECT` 时，以下 6 条规则仍使用「固定出口」，与原版 Siri 分流保持一致。只对 `ubiq.icloud.com` 使用后缀匹配，其余 5 条仅匹配列出的主机。

- `mask-api.icloud.com`、`mask-api.fe2.apple-dns.net`
- `gateway.icloud.com`、`probe.icloud.com`、`metrics.icloud.com`
- `ubiq.icloud.com` 及其子域名

这些域名也会承载其他 iCloud 请求，可能产生代理流量。若 Siri 仍提示每日请求上限，可先把「Apple出口」改回 `PROXY`，重连后用同一问题对比。

## 检查分流

Siri AI 规则排在普通 Apple 规则前面。部分地区判断、登录验证和支付域名也走「固定出口」，可能影响其他应用。

| 测试域名 | 预期策略 |
| --- | --- |
| `guzzoni.apple.com`、`seed.siri.apple.com`、`gspe1-ssl.ls.apple.com` | 固定出口 |
| `apple-relay.apple.com`、`apple-relay.cloudflare.com`、`cp4.cloudflare.com` | 固定出口 |
| `api.openai.com`、`chatgpt.com` | 固定出口 |
| `gateway.icloud.com`、`sync.ubiq.icloud.com` | 固定出口 |
| `p107-caldav.icloud.com`、`www.icloud.com.cn`、`uts-api.itunes.apple.com` | Apple出口 |
| `apps.apple.com`、`music.apple.com`、`updates.cdn-apple.com` | Apple出口 |
| `*.apple-mapkit.com`（地图服务）、`token.safebrowsing.apple`（Safari 欺诈网站警告）、`app-site-association.networking.apple`（App 通用链接） | Apple出口 |
| `www.12306.cn` | 交给其他规则或主配置 |

规则测试只能检查匹配结果。它无法验证节点连通性、Apple 服务可用性或 Siri AI 每日额度。

## 更新机制

[工作流](.github/workflows/shadowrocket.yml) 每天北京时间 04:17 检查 Apple 和 OpenAI 网络文档，在固定规则基础上合并允许范围内的域名。抓取失败或测试未通过时保留上次版本。可在 Actions → Update Shadowrocket 手动运行。

更换节点只需修改本机模块参数。仓库自动更新时保留参数模板，更新后请核对实际出口。

固定规则维护在 [build.py](build.py)。本地运行 `python3 build.py && python3 -m unittest -v` 可重新生成并测试模块。测试覆盖域名边界、重复匹配、节点参数和文档格式异常。


## 支持项目 / Support this project

如果这个项目为你节省了时间、解决了实际问题，欢迎自愿请维护者喝杯咖啡，支持项目后续工作，包括双出口分流模块的维护与客户端兼容性核对。每一份鼓励都能让持续维护多一份动力。

| 支付宝 | 微信支付 |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/alipay.jpg"><img src="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/alipay.jpg" alt="支付宝自愿赞赏二维码" width="180"></a> | <a href="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/wechat.jpg"><img src="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/wechat.jpg" alt="微信自愿赞赏二维码" width="180"></a> |
| [查看原图](https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/alipay.jpg) | [查看原图](https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/wechat.jpg) |

**赞赏完全自愿。** 本仓库现有免费功能和使用方式保持不变，是否赞赏不影响下载、订阅或更新，也不承诺额外服务。感谢每一位使用、反馈和支持此项目的朋友！

### 反馈与 Star / Feedback

如果项目对你有帮助，欢迎在仓库右上角点击 ⭐ Star，方便之后找到更新。If this project helps, consider starring it. [反馈问题 / Issues](https://github.com/qjw951215-collab/Shadowrocket-AI/issues) 时请不要附上账号、密码或私有订阅地址。

**相关项目 / Related projects：** [Apple-ai](https://github.com/qjw951215-collab/Apple-ai) · [Shadowrocket-CN](https://github.com/qjw951215-collab/Shadowrocket-CN) · [Shadowrocket-Stash-AdBlock](https://github.com/qjw951215-collab/Shadowrocket-Stash-AdBlock)

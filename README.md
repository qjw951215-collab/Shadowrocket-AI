# Shadowrocket · Siri 和 ChatGPT 分流

Siri 语音、听写、Apple 搜索、Apple Intelligence 云端请求及 ChatGPT 使用同一节点。模块仅提供分流规则，不含节点。

## 模块订阅地址

~~~
https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-AI/main/AppleAI.sgmodule
~~~

1. 确认小火箭中已有节点 `🇺🇸 美国01-[中继]`，包括国旗、空格及方括号。
2. 打开 **配置 → 模块 → ＋**，粘贴订阅地址并保存。
3. 如已使用 Apple-ai 仓库的旧模块，停用旧版后再启用新版，避免重复匹配。
4. 全局路由选择 **配置**，重新连接。在连接记录中核对 `guzzoni.apple.com`、`apple-relay.apple.com` 和 `chatgpt.com` 的实际出口。

iCloud 的 icloud.com、icloud.com.cn、icloudcdn.com、icloud-content.com 及其子域名和 mask-api.fe2.apple-dns.net 使用 DIRECT。部分定位、验证和支付域名也走该节点，可能影响其他应用。请在客户端更新模块以获取最新版本。规则无法保证节点可用或设备支持 ChatGPT 扩展。

## 更新机制

[工作流](.github/workflows/shadowrocket.yml) 每天北京时间 04:17 检查 Apple 和 OpenAI 网络文档，在固定规则基础上合并允许范围内的域名。抓取失败时保留上次版本。可在 Actions → Update Shadowrocket 手动运行。

要永久调整节点，请修改工作流中的 `node` 以及模块描述。直接修改生成的模块会在后续更新时被覆盖。

## 可选模块 · 轻量去广告

在「配置 → 模块 → ＋」单独添加下方地址，保留原 AI 模块并使用「配置」路由。

~~~
https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-AI/main/AdBlockLite.sgmodule
~~~

仅按完整主机名拦截部分广告，无需证书、脚本或 HTTPS 解密。此清单独立维护，不随 AI 规则每日更新。同域视频广告可能仍会显示。若应用无法加载奖励广告或其他功能出现异常，先停用「轻量去广告」再重试。

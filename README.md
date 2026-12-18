# Shadowrocket · iCloud、Siri 和 ChatGPT 分流

iCloud、Siri 语音、听写、Apple 搜索、Apple Intelligence 云端请求及 ChatGPT 使用同一节点。模块仅提供分流规则，不含节点。

## 模块订阅地址

~~~
https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-AI/main/AppleAI.sgmodule
~~~

## 指定节点

1. 新用户进入 **配置 → 模块 → ＋**，粘贴上面的地址并下载。已安装的用户直接刷新原模块。若同时安装了 Apple-ai 旧模块，请先停用旧版。
2. 点 **Siri AI + OpenAI → 编辑参数 → 固定出口**。默认沿用 `🇺🇸 美国01-[中继]`，如与本机不同，请改为首页节点详情中的完整名称。例如，若节点名是 `美国 01-[中继]`，就只填 `美国 01-[中继]`。保留空格和符号，单独显示的旗帜图标不用填。
3. 也可填已有的手动策略组名，并在组内选定一个节点。避免使用自动测速组。无需提供订阅链接或密码。
4. 保存并启用模块，全局路由选择 **配置**，重新连接。同步 iCloud、使用 Siri 和 ChatGPT 后，在连接记录中核对 `gateway.icloud.com`、`guzzoni.apple.com`、`apple-relay.apple.com` 和 `chatgpt.com` 的实际出口。节点改名或失效后请重新检查参数，固定节点无法保证公网 IP 不变。

`icloud.com`、`icloud.com.cn`、`icloudcdn.com`、`icloud-content.com` 及其子域名，以及 `mask-api.fe2.apple-dns.net` 均使用固定出口。iCloud 照片、云盘同步和备份可能消耗较多代理流量。如果启用了「国内直连」模块，请将本模块排在它前面，避免 `icloud.com.cn` 被 `.cn` 直连规则优先匹配。

部分定位、验证和支付域名也走该节点，可能影响其他应用。请在客户端更新模块以获取最新版本。规则无法保证节点可用或设备支持 ChatGPT 扩展。

## 更新机制

[工作流](.github/workflows/shadowrocket.yml) 每天北京时间 04:17 检查 Apple 和 OpenAI 网络文档，在固定规则基础上合并允许范围内的域名。抓取失败时保留上次版本。可在 Actions → Update Shadowrocket 手动运行。

更换节点只需修改本机模块参数。仓库自动更新时保留参数模板，更新后请核对实际出口。

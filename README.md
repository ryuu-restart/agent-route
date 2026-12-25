<a id="about"></a>
<a id="agentroute"></a>

# AgentRoute

已有代理客户端和可用节点？用这套规则让国内站点直连、海外站点走你的节点，并拦截广告。只对客户端接管的流量生效。项目不提供节点。

[按客户端取规则](#rule-subscriptions) · [VPS 用法](docs/VPS.md) · [English](#english)

<a id="让我的-agent-接入"></a>
<a id="agent-prompt"></a>

## 快速开始

复制给能操作目标设备的 **Codex**。先核对方案，再决定是否应用。

```text
请打开 GitHub 仓库
ryuu-restart/agent-route，
在 master 分支读取 AGENTS.md
和其中的公开规则索引。
识别我在用的客户端和配置，
保留节点订阅、例外和解析去向。
列出改动，等我确认后备份，
替换业务分流和兜底并重载。
按授权实测，列出未验证项和恢复步骤。
```

[接入规范](https://raw.githubusercontent.com/ryuu-restart/agent-route/master/AGENTS.md) · 只用 Codex。节点订阅刷新、外部检测、DNS 和 WebRTC 变更另行确认。

<a id="rule-subscriptions"></a>
<a id="按客户端拿规则"></a>

## 规则直链

复制文件链接到客户端的规则集。**索引给 Codex 读取**，不能当节点订阅导入。最小示例只接一条，合并前先备份。

<!-- rule-catalog:clients -->

<a id="mihomo"></a>

### Mihomo / Clash Meta · YAML

[private](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/mihomo/private.yaml) · [reject](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/mihomo/reject.yaml) · [proxy](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/mihomo/proxy.yaml) · [direct](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/mihomo/direct.yaml) · [cn-ip](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/mihomo/cn-ip.yaml)

可选 [webrtc-guard](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/mihomo/webrtc-guard.yaml)

[最小示例](docs/CLIENTS.md#mihomo) · [索引](https://raw.githubusercontent.com/ryuu-restart/agent-route/master/subscriptions/mihomo.json)

<a id="surge"></a>
<a id="shadowrocket"></a>

### Surge / Shadowrocket · LIST

[private](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/surge/private.list) · [reject](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/surge/reject.list) · [proxy](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/surge/proxy.list) · [direct](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/surge/direct.list) · [cn-ip](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/surge/cn-ip.list)

可选 [webrtc-guard](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/surge/webrtc-guard.list)

[Surge 最小示例](docs/CLIENTS.md#surge) · [Surge 索引](https://raw.githubusercontent.com/ryuu-restart/agent-route/master/subscriptions/surge.json)

[Shadowrocket 最小示例](docs/CLIENTS.md#shadowrocket) · [Shadowrocket 索引](https://raw.githubusercontent.com/ryuu-restart/agent-route/master/subscriptions/shadowrocket.json)

<a id="sing-box"></a>

### sing-box · JSON

[private](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/sing-box/private.json) · [reject](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/sing-box/reject.json) · [proxy](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/sing-box/proxy.json) · [direct](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/sing-box/direct.json) · [cn-ip](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/sing-box/cn-ip.json)

可选 [webrtc-guard](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/sing-box/webrtc-guard.json)

[最小示例](docs/CLIENTS.md#sing-box) · [索引](https://raw.githubusercontent.com/ryuu-restart/agent-route/master/subscriptions/sing-box.json)

<!-- /rule-catalog:clients -->

业务顺序为 `private` 内网直连 → `reject` 拦截 → `proxy` 代理 → `direct` 国内直连 → `cn-ip` 中国 IP 直连，其余走代理。保留节点、内网技术规则和用户例外。域名缺失或混合解析时看[匹配限制](docs/CLIENTS.md#资源与规则语义)。

[可选 WebRTC 防护](docs/WEBRTC-GUARD.md) 可能影响通话。启用时放在必要技术规则之后、普通公网 DNS 例外和业务规则之前。Mihomo 用 `classical`。

[全部资源](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/index.json) · [MRS / SRS / DOMAIN-SET](docs/FORMATS.md) · [完整示例](examples/README.md)

## VPS

[A 指定应用](docs/VPS.md#a) · [B 已有代理入站](docs/VPS.md#b) · [C 按业务选出口](docs/VPS.md#c) · [D 自托管规则](docs/VPS.md#d)

客户端直连走本地网络，VPS 直连走服务器网络。VPS 只当节点时，在客户端分流即可。

<a id="browser-checks"></a>

## 浏览器防护与验收

按授权核对实际命中、出口和刷新后的结果。更改 DNS 可能影响内网解析。检测站能看到请求信息，只在同意后访问。

[IP 检测](https://ippure.com/) · [DNS 检测](https://ippure.com/DNS-Leak-Detect.html) · [WebRTC 检测](https://ippure.com/Browser-WebRTC-Leak-Detect.html) · [验收方法](docs/DNS-WEBRTC.md#acceptance)

<a id="test-results"></a>

[一次历史实测及局限](docs/TEST-RESULTS.md)仅供参考。未测设备的效果需单独验证。

<a id="记得经常更新"></a>
<a id="updates"></a>

## 更新状态

计划每日构建，建议每 24 小时刷新。以[清单](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/manifest.json)时间为准。超过 48 小时或校验失败时保留已验证版本。[同步与恢复](docs/SYNC.md) · [构建](https://github.com/ryuu-restart/agent-route/actions/workflows/run.yml) · [时效检查](https://github.com/ryuu-restart/agent-route/actions/workflows/freshness.yml)

<a id="反馈问题"></a>

## 问题反馈

[提交 Issue](https://github.com/ryuu-restart/agent-route/issues/new/choose) 前请[脱敏](AGENTS.md#issue-feedback)。[维护](docs/MAINTAINING.md) · [来源](sources.json) · [说明](NOTICE.md) · [许可](LICENSE) · [上游许可](licenses/)

## English

Bring a working client and proxy. For traffic it handles, route local and Chinese destinations directly, block listed ads and proxy other traffic. Copy this into **Codex**.

```text
In ryuu-restart/agent-route
on GitHub, read AGENTS.md
on master, then index.json
on the release branch.
Identify my active profile.
Keep nodes, subscriptions,
exceptions and DNS paths.
Plan and wait for approval.
Back up, replace routing and
fallback, then reload.
Test only as authorized.
Report gaps and rollback steps.
```

Use [Mihomo / Clash Meta](#mihomo), [Surge](#surge), [Shadowrocket](#shadowrocket) or [sing-box](#sing-box). Use the five routing files in order. Each example (最小示例) adds one rule. Index files are for Codex. Enable the optional WebRTC guard only with approval, ahead of the five rules. It can disrupt calls. Refresh daily and [keep the last verified copy](docs/SYNC.md) on failure.

[VPS examples](docs/VPS.md) cover one app, an existing inbound, fixed exits by service and a static mirror. Direct traffic leaves from the machine that routes it. Check actual matches, exits and persistence before claiming success.

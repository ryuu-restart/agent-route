<h1>
<a id="about"></a>
<a id="agentroute"></a>
<picture>
  <source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="assets/routes-mobile-dark.svg">
  <source media="(max-width: 767px)" srcset="assets/routes-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/routes-dark.svg">
  <img src="assets/routes.svg" width="900" alt="AgentRoute · 直连 Direct · 代理 Proxy · 拦截 Block">
</picture>
</h1>

**国内直连，海外走代理，按名单拦截广告。**<br>
自备客户端和节点，仅分流已接管的流量。

**[用 Codex 接入](#agent-prompt)**　[规则直链](#rule-subscriptions)　[VPS](#vps)　[English](#english)

<a id="让我的-agent-接入"></a>
<a id="agent-prompt"></a>

## 快速开始

发给能操作该设备的 **Codex**，先看方案。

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

[接入规范](https://raw.githubusercontent.com/ryuu-restart/agent-route/master/AGENTS.md)仅限 Codex。刷新节点订阅、外部检测、改 DNS 或 WebRTC 都需另行确认。

<a id="rule-subscriptions"></a>
<a id="按客户端拿规则"></a>

## 规则直链

先备份，再复制**文件链接**到客户端的规则集。最小示例只接一条广告规则。索引供 Codex 读取，不能当节点订阅导入。

<details>
<summary><strong>文件用途、匹配顺序和可选防护</strong></summary>

保留节点、必要的技术规则和个人例外。业务规则按下列顺序匹配，均未命中时走代理。

| 文件与动作 | 匹配对象 |
| --- | --- |
| `private` 直连 | 内网域名 |
| `reject` 拦截 | 广告名单 |
| `proxy` 代理 | 海外域名 |
| `direct` 直连 | 国内域名 |
| `cn-ip` 直连 | 中国 IP 名单 |

缺少域名或解析结果混合时，先看[匹配限制](docs/CLIENTS.md#资源与规则语义)。[WebRTC 防护](docs/WEBRTC-GUARD.md)可能干扰通话。获准启用后排在必要技术规则之后、普通公网 DNS 例外及业务规则之前。Mihomo 用 `classical`。

[全部资源](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/index.json) · [MRS / SRS / DOMAIN-SET](docs/FORMATS.md) · [完整示例](examples/README.md)

</details>

<!-- rule-catalog:clients -->

<a id="mihomo"></a>

### Mihomo / Clash Meta · YAML

[private](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/mihomo/private.yaml) · [reject](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/mihomo/reject.yaml) · [proxy](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/mihomo/proxy.yaml) · [direct](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/mihomo/direct.yaml) · [cn-ip](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/mihomo/cn-ip.yaml)<br>
可选 · [webrtc-guard](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/mihomo/webrtc-guard.yaml)（可能影响通话）

**[最小示例](docs/CLIENTS.md#mihomo)** · [索引](https://raw.githubusercontent.com/ryuu-restart/agent-route/master/subscriptions/mihomo.json)

<a id="surge"></a>
<a id="shadowrocket"></a>

### Surge / Shadowrocket · LIST

[private](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/surge/private.list) · [reject](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/surge/reject.list) · [proxy](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/surge/proxy.list) · [direct](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/surge/direct.list) · [cn-ip](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/surge/cn-ip.list)<br>
可选 · [webrtc-guard](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/surge/webrtc-guard.list)（可能影响通话）

Surge · **[最小示例](docs/CLIENTS.md#surge)** · [索引](https://raw.githubusercontent.com/ryuu-restart/agent-route/master/subscriptions/surge.json)

Shadowrocket · **[最小示例](docs/CLIENTS.md#shadowrocket)** · [索引](https://raw.githubusercontent.com/ryuu-restart/agent-route/master/subscriptions/shadowrocket.json)

<a id="sing-box"></a>

### sing-box · JSON

[private](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/sing-box/private.json) · [reject](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/sing-box/reject.json) · [proxy](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/sing-box/proxy.json) · [direct](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/sing-box/direct.json) · [cn-ip](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/sing-box/cn-ip.json)<br>
可选 · [webrtc-guard](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/sing-box/webrtc-guard.json)（可能影响通话）

**[最小示例](docs/CLIENTS.md#sing-box)** · [索引](https://raw.githubusercontent.com/ryuu-restart/agent-route/master/subscriptions/sing-box.json)

<!-- /rule-catalog:clients -->

## VPS

**只把 VPS 当节点？** 在客户端分流即可。客户端直连走本地网络，VPS 直连走服务器网络。改服务器须单独授权。

| 要做的事 | [VPS 示例](docs/VPS.md) |
| --- | --- |
| 只接一个应用 | [A · 应用出站](docs/VPS.md#a) |
| 隔离管理面和私网 | [B · 代理入站](docs/VPS.md#b) |
| 每项业务固定出口 | [C · 多出口](docs/VPS.md#c) |
| 保留可回退的副本 | [D · 规则镜像](docs/VPS.md#d) |

C 的共享 SOCKS5 入口只收指定 TCP，**拒绝全部 UDP**。仅在可信单用户主机上为固定 UDP 目标另配回环端口。出口故障时，未经授权不得切换备线或改走直连。

<a id="browser-checks"></a>

## 浏览器防护与验收

按授权核对[实际命中、出口和刷新结果](docs/DNS-WEBRTC.md#acceptance)。DNS 改动可能影响内网解析。外部检测会暴露请求信息，只在同意后访问。

[IP 检测](https://ippure.com/) · [DNS 检测](https://ippure.com/DNS-Leak-Detect.html) · [WebRTC 检测](https://ippure.com/Browser-WebRTC-Leak-Detect.html)

<a id="test-results"></a>

[历史实测及局限](docs/TEST-RESULTS.md)只适用于当时的环境。未测项目请明确标注。

<a id="记得经常更新"></a>
<a id="updates"></a>

## 更新状态

计划每天构建，建议每 24 小时刷新。若[清单](https://raw.githubusercontent.com/ryuu-restart/agent-route/release/manifest.json)超过 48 小时或校验失败，保留上次验证通过的版本。

[同步与恢复](docs/SYNC.md) · [构建记录](https://github.com/ryuu-restart/agent-route/actions/workflows/run.yml) · [时效检查](https://github.com/ryuu-restart/agent-route/actions/workflows/freshness.yml)

<a id="反馈问题"></a>

## 问题反馈

[提交 Issue](https://github.com/ryuu-restart/agent-route/issues/new/choose) 前请[移除敏感信息](AGENTS.md#issue-feedback)。

[维护](docs/MAINTAINING.md) · [来源](sources.json) · [说明](NOTICE.md) · [许可](LICENSE) · [上游许可](licenses/)

## English

**AgentRoute** blocks listed ads, routes local and Chinese sites directly and sends other traffic through your proxy. It covers only requests your client handles.

**[Get rules](#rule-subscriptions)**　[VPS guide](docs/VPS.md)　[中文](#agentroute)

### Set up with Codex

Paste this into Codex on the target device.

```text
On GitHub, open
ryuu-restart/agent-route.
Read AGENTS.md on master and
index.json on release.
Find my client and profile.
Keep nodes, subscriptions,
exceptions and DNS paths.
Plan and wait for approval.
Back up, replace routing and
fallback, then reload.
Test only as authorized.
List gaps and how to revert.
```

Use Codex only. Get separate approval for subscription refreshes, external tests and DNS or WebRTC changes. Verify rule hits, exits and persistence.

### Rule files

[Mihomo / Clash Meta](#mihomo) · [Surge](#surge) · [Shadowrocket](#shadowrocket) · [sing-box](#sing-box)

Copy the [file links](#rule-subscriptions) into your rule sets in order. The first match wins. Unmatched traffic uses the proxy. Each example (最小示例) adds one ad rule. Indexes (索引) are for Codex.

The optional [WebRTC guard](docs/WEBRTC-GUARD.md) can disrupt calls. If approved, place it after essential technical rules and before public DNS exceptions and routing rules. Refresh daily. [Keep the last verified copy](docs/SYNC.md) if checks fail or the manifest is over 48 hours old.

### On a server

[One app](docs/VPS.md#a) · [Inbound](docs/VPS.md#b) · [Fixed exits](docs/VPS.md#c) · [Mirror](docs/VPS.md#d)

Get separate server approval. Direct traffic leaves from the routing machine. In C, the shared SOCKS5 inbound accepts only approved TCP destinations and rejects all UDP. Use separate loopback ports only for fixed UDP peers on a trusted single-user host. Never switch exits or go direct on failure without approval.

# render-proxy-node

Render 免费节点：VLESS + WebSocket，出口可换。

- 入站：VLESS over WebSocket，路径默认 `/vless`，Render 边缘做 TLS。
- 出口：默认 Render 机房直连；设 `UPSTREAM_PROXY_URL` 后走上游 HTTP 代理。
- 免费档限制：750 小时/月、5GB 流量/月、15 分钟无流量休眠（醒来约 60 秒）。

## 环境变量（在 Render 控制台设置，仓库里不放密钥）

| 变量 | 说明 |
| --- | --- |
| `VLESS_UUID` | 必填，VLESS 用户 ID |
| `WS_PATH` | 可选，默认 `/vless` |
| `UPSTREAM_PROXY_URL` | 可选，如 `http://令牌@主机:端口`，设了就走上游代理出口 |
| `PORT` | Render 自动注入，不用手动设 |

## 客户端（服务跑起来后，把 `你的域名.onrender.com` 换进去）

VLESS 链接：

```
vless://<VLESS_UUID>@<域名>.onrender.com:443?encryption=none&security=tls&sni=<域名>.onrender.com&type=ws&path=%2Fvless#Render-Node
```

Clash 配置片段：

```yaml
proxies:
  - name: "Render-Node"
    type: vless
    server: <域名>.onrender.com
    port: 443
    uuid: <VLESS_UUID>
    tls: true
    servername: <域名>.onrender.com
    network: ws
    ws-opts:
      path: /vless
```

# Render 免费节点：VLESS + WebSocket，出口可换
#
# 部署在 Render 免费 Hobby 档（Oregon，$0/月，750 小时/月，5GB 流量/月，
# 15 分钟无流量休眠）。Render 只给一个 HTTP 入口（$PORT），所以入站是
# VLESS over WebSocket，Render 边缘负责 TLS，客户端连 wss://域名:443/路径。
#
# 出口：默认直连（即 Render 的机房 IP）。等日本家宽重新抽到后，
# 在 Render 控制台把 UPSTREAM_PROXY_URL 设成它的 HTTP 代理地址
# （格式 http://令牌@主机:端口），重启服务即可换出口，代码不用改。
# 仓库里没有任何密钥：UUID 和上游代理地址都走 Render 环境变量。

FROM alpine:3.20

RUN apk add --no-cache ca-certificates curl python3 \
    && curl -sL -o /tmp/sb.tar.gz \
       https://github.com/SagerNet/sing-box/releases/download/v1.14.9/sing-box-1.14.9-linux-amd64.tar.gz \
    && tar xzf /tmp/sb.tar.gz -C /tmp \
    && mv /tmp/sing-box-1.14.9-linux-amd64/sing-box /usr/local/bin/sing-box \
    && chmod +x /usr/local/bin/sing-box \
    && rm -rf /tmp/sb.tar.gz /tmp/sing-box-1.14.9-linux-amd64 \
    && apk del curl

COPY entrypoint.py /entrypoint.py
RUN chmod +x /entrypoint.py

EXPOSE 10000
CMD ["python3", "/entrypoint.py"]

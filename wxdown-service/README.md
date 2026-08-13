# wxdown-service

这是给 https://mp.sotool.top 使用的本地助手服务。

它基于 mitmproxy 插件运行，负责从微信客户端打开公众号文章时的请求中识别文章链接和临时凭据，然后通过 WebSocket 推送给网站。

## 支持的链接

```text
https://mp.weixin.qq.com/s/xxxxxx
https://mp.weixin.qq.com/s?__biz=xxx&mid=xxx&idx=1&sn=xxx
```

## 启动

安装依赖：

```bash
pip install -r requirements.txt
```

Windows：

```bat
start-windows.bat
```

Linux/macOS：

```bash
chmod +x start-linux.sh
./start-linux.sh
```

手动启动：

```bash
mitmdump -s wxdown_service.py -q
```

默认 WebSocket 地址：

```text
ws://127.0.0.1:65001
```

## 使用

1. 启动服务
2. 在网站「会话中心」连接 `ws://127.0.0.1:65001`
3. 配置微信客户端走 mitmproxy 代理
4. 在微信客户端中打开公众号文章
5. 网站会显示识别到的公众号

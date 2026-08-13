# 常见问题

## 为什么浏览器打开文章识别不到？

本地助手依赖微信客户端访问公众号文章时产生的请求。浏览器直接打开公开文章通常只能下载正文，无法拿到同步历史文章所需的微信登录态。

## 支持 `mp.weixin.qq.com/s/...` 这种短链接吗？

支持。网站会解析文章页面中的公众号信息，识别出公众号 fakeid 和种子文章。

如果短链接只能识别单篇文章，但同步历史失败，通常是因为当前凭据不完整或已过期。请重新在微信客户端中打开文章后再试。

## `GET /credentials` 一直 404 是什么原因？

通常是只启动了普通静态文件服务，没有运行 mitmproxy 插件。

正确启动方式：

```bash
mitmdump -s credential.py -q
```

不要用下面这种方式替代：

```bash
python -m http.server
```

## 证书下载后提示需要密码怎么办？

mitmproxy 的 CA 证书通常不需要业务密码。请访问：

```text
http://mitm.it
```

选择当前系统对应的证书，并安装到受信任的根证书颁发机构。

## wxdown-service 为什么需要安装证书？

网站通过 `wss://127.0.0.1:65001` 连接本地助手。这个地址属于本地安全 WebSocket，浏览器需要信任 wxdown-service 使用的 mitmproxy CA 证书后才允许连接。

如果没有安装或信任证书，常见表现是：

- 会话中心连接本地助手失败
- 连接后很快断开
- 浏览器控制台出现证书或 WebSocket 连接错误

处理方式：启动 `wxdown-service.exe`，按程序提示安装证书，并把证书放到 Windows 的「受信任的根证书颁发机构」。安装后关闭并重新打开浏览器，再回到网站连接本地助手。

Windows 常见安装命令：

```bat
certutil -addstore root "%userprofile%\.mitmproxy\mitmproxy-ca-cert.cer"
```

PowerShell 常见安装命令：

```powershell
certutil -addstore root "$env:USERPROFILE\.mitmproxy\mitmproxy-ca-cert.cer"
```

macOS 可以参考：

```bash
sudo security add-trusted-cert -d -p ssl -p basic -k /Library/Keychains/System.keychain ~/.mitmproxy/mitmproxy-ca-cert.pem
```

Firefox 需要单独在证书设置里导入 `%USERPROFILE%\.mitmproxy\mitmproxy-ca-cert.pem`。

## Windows 代理应该怎么设置？

如果微信客户端打开文章后网站没有识别到数据，先检查 Windows 手动代理。

![Windows 手动代理设置](images/windows-proxy-settings.svg)

1. 打开 Windows「设置」->「网络和 Internet」->「代理」
2. 打开「使用代理服务器」
3. 地址填写 `127.0.0.1`
4. 端口填写 wxdown-service 控制台显示的 mitmproxy 代理端口，默认是 `65000`
5. 勾选「请勿将代理服务器用于本地(Intranet)地址」
6. 点击「保存」
7. 回到微信客户端打开公众号文章
8. 使用完成后关闭代理，避免影响其他软件联网

如果启动 wxdown-service 时用了 `-p` 指定代理端口，就填写你指定的端口。

## wxdown-service 端口被占用怎么办？

默认 mitmproxy 代理端口是 `65000`，WebSocket 端口是 `65001`。端口被占用时可以换端口启动：

```bash
wxdown-service.exe -p 65005 -w 65006
```

如果改了 WebSocket 端口，网站「会话中心」里的地址也要改成对应端口，例如：

```text
wss://127.0.0.1:65006
```

## wxdown-service 日志在哪里？

打包版日志通常在：

```text
<程序目录>\_internal\resources\logs\wxdown.log
```

源码运行时日志通常在：

```text
resources\logs\wxdown.log
```

需要更多运行细节时，可以用调试模式启动：

```bash
wxdown-service.exe -d
```

## 提示 `freq control` 是什么？

这是微信侧的频控限制。短时间内重复同步、重复搜索或同一 IP 请求过多，都可能触发。建议暂停一段时间后再试。

## 导出为空怎么办？

先确认文章库里是否已经有已下载正文的文章。只有文章列表但没有正文时，导出 TXT、Markdown、HTML 等格式可能没有内容。

处理方式：

1. 先抓取文章正文
2. 确认预览页能看到正文
3. 再执行导出

## 为什么同步历史文章后数量不对？

可能原因：

- 微信接口返回了重复文章
- 当前列表存在筛选条件
- 凭据已过期
- 微信接口频控
- 部分文章已删除或不可见

建议清空筛选条件，重新打开微信文章获取新凭据，再同步一次。

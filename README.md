# 公众号文章下载工具

公众号文章下载工具是一个面向资料整理、内容备份和运营归档场景的在线工具，支持单篇文章下载、文章库管理、批量导出，以及通过本地助手同步公众号历史文章。

在线使用：

https://mp.sotool.top

本仓库提供使用文档、本地助手下载文件和 mitmproxy 插件。

## 主要能力

- 单篇公众号文章解析、预览和下载
- 支持 `https://mp.weixin.qq.com/s/...` 短链接和带 `__biz/mid/idx/sn` 参数的文章链接
- 文章库统一管理，支持筛选、搜索、预览和批量操作
- 支持 TXT、Markdown、HTML、JSON、Excel 等格式导出
- 支持公众号历史文章同步
- 支持本地助手识别微信客户端中的临时凭据
- 支持评论、阅读量等需要微信登录态的数据补充
- 数据优先保存在本地浏览器中，适合个人资料整理

## 快速开始

1. 打开 https://mp.sotool.top
2. 进入「单篇下载」
3. 粘贴公众号文章链接
4. 点击抓取文章内容
5. 在「文章库」中预览、筛选和导出

公开文章正文通常可以直接下载，不需要扫码登录。

如果需要同步某个公众号的历史文章，请进入「会话中心」连接本地助手，然后在微信客户端中打开该公众号任意一篇文章。

## 下载 wxdown-service

下载地址：

https://github.com/sunshey/wx-article-download/releases

推荐下载最新版本的 `wxdown-service-windows.zip`。

当前发布版本基于 `wechat-article/wxdown-service` 源码修复并重新打包，支持：

- WebSocket 地址：`wss://127.0.0.1:65001`
- 识别 `mp.weixin.qq.com/s/...`
- 识别 `mp.weixin.qq.com/s?__biz=...`
- 自动把识别结果推送给网站「会话中心」
- 保留 `Set-Cookie`，供网站解析 `wap_sid2`、`appmsg_token` 等临时凭据

说明来源参考官方项目：`wechat-article/wxdown-service`。

## 本地助手使用流程

1. 下载并解压 `wxdown-service-windows.zip`
2. 双击运行 `wxdown-service.exe`
3. 按程序提示安装并信任 mitmproxy CA 证书
4. 等待控制台出现服务启动或监听成功提示，保持程序窗口不要关闭
5. 打开网站「会话中心」
6. 点击「连接本地助手」
7. 选择 `wxdown 程序版`
8. 使用程序显示的 WebSocket 地址，默认是 `wss://127.0.0.1:65001`
9. 点击开始监听
10. 在微信客户端中打开公众号文章
11. 网站识别到公众号后，添加公众号或同步历史文章

### Windows 代理设置

如果程序没有自动设置系统代理，需要在 Windows 中手动打开代理：

![Windows 手动代理设置](docs/images/windows-proxy-settings.svg)

1. 打开 Windows「设置」->「网络和 Internet」->「代理」
2. 找到「手动设置代理」
3. 打开「使用代理服务器」
4. 地址填写 `127.0.0.1`
5. 端口填写 wxdown-service 控制台显示的 mitmproxy 代理端口，默认是 `65000`
6. 勾选「请勿将代理服务器用于本地(Intranet)地址」
7. 点击「保存」
8. 回到微信客户端打开公众号文章
9. 使用完成后关闭「使用代理服务器」，避免影响其他软件联网

### 证书安装

前端可以是 https 站点，也可以是本地 `http://localhost` 开发环境。本服务启用了 wss，也就是 WebSocket Secure；浏览器允许页面连接 wss。

`wss://127.0.0.1:65001` 的 TLS 证书由本机 mitmproxy CA 自动签发。只要按下面指引安装 mitmproxy CA，Chrome、Edge、Safari 通常会自动信任。

Firefox 使用独立的 CA 信任库，不共享系统证书存储。需要另外在 Firefox 设置里进入「隐私与安全」->「证书」->「查看证书」->「证书颁发机构」手动导入：

```text
%USERPROFILE%\.mitmproxy\mitmproxy-ca-cert.pem
```

导入时勾选信任该证书颁发机构用于识别网站。

如果出现证书问题，请按程序界面显示的命令安装证书。程序界面里的命令更稳，它已经把路径展开为绝对路径，在 cmd、PowerShell、Windows Terminal、bash、zsh 下均可直接粘贴执行。

Windows cmd 参考命令：

```bat
certutil -addstore root "%userprofile%\.mitmproxy\mitmproxy-ca-cert.cer"
```

Windows PowerShell 参考命令：

```powershell
certutil -addstore root "$env:USERPROFILE\.mitmproxy\mitmproxy-ca-cert.cer"
```

macOS 可以参考：

```bash
sudo security add-trusted-cert -d -p ssl -p basic -k /Library/Keychains/System.keychain ~/.mitmproxy/mitmproxy-ca-cert.pem
```

详细教程见：

- [本地助手使用说明](docs/local-helper.md)
- [常见问题](docs/faq.md)
- [隐私与安全说明](docs/privacy.md)

## 常见场景

### 单篇文章下载

直接把文章链接粘贴到「单篇下载」即可。

### 同步公众号历史文章

需要通过本地助手获取微信客户端临时凭据。识别到公众号后，回到「公众号」页面执行同步。

### 导出文章

先确保文章正文已经抓取成功，再到「导出中心」选择 TXT、Markdown、HTML、JSON 或 Excel。

## 注意事项

- 使用 `wxdown-service` 前需要安装并信任 mitmproxy CA 证书，否则浏览器可能无法连接 `wss://127.0.0.1:65001`
- 必须在微信客户端中打开文章，本地助手才有机会识别到需要的请求
- 浏览器直接打开文章只能用于单篇下载，通常不能获取历史同步凭据
- 微信接口存在频控，遇到 `freq control` 时请暂停一段时间
- cookie、key、pass_ticket、wap_sid2 都属于敏感信息，不要截图或发送给他人
- 通过本工具获取的文章内容版权归原作者所有，请合理使用

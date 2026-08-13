# 本地助手使用说明

本地助手用于帮助网站识别微信客户端中的公众号文章请求。识别成功后，网站可以获得公众号 fakeid、文章链接和部分临时凭据，用于添加公众号、同步历史文章或下载需要登录态的数据。

## 方案一：wxdown-service

推荐优先使用 `wxdown-service`。

本说明根据 `wechat-article/wxdown-service` 官方 README 整理，并结合本站使用方式补充。

### 步骤

1. 从 Releases 下载 `wxdown-service-windows.zip`：https://github.com/sunshey/wx-article-download/releases
2. 解压后双击运行 `wxdown-service.exe`
3. 按程序提示安装并信任 mitmproxy CA 证书
4. 等待控制台出现服务启动或监听成功提示
5. 保持程序窗口不要关闭
6. 打开 https://mp.sotool.top
7. 进入「会话中心」
8. 点击「连接本地助手」
9. 选择 `wxdown 程序版`
10. 填入程序显示的 WebSocket 地址，默认是：

```text
wss://127.0.0.1:65001
```

11. 点击开始监听
12. 在微信客户端里打开目标公众号文章
13. 网站识别到公众号后，点击添加公众号或同步历史文章

### Windows 手动代理设置

`wxdown-service` 需要让微信客户端的网络请求经过本机代理。如果程序没有自动设置系统代理，或者微信打开文章后网站一直没有识别到数据，可以按下面步骤手动配置。

![Windows 手动代理设置](images/windows-proxy-settings.svg)

1. 打开 Windows「设置」
2. 进入「网络和 Internet」
3. 点击左侧「代理」
4. 在「手动设置代理」中打开「使用代理服务器」
5. 地址填写：

```text
127.0.0.1
```

6. 端口填写 wxdown-service 控制台显示的 mitmproxy 代理端口。默认端口是：

```text
65000
```

7. 勾选「请勿将代理服务器用于本地(Intranet)地址」
8. 点击「保存」
9. 回到微信客户端打开目标公众号文章
10. 网站识别成功后，再回到这里关闭「使用代理服务器」

注意：截图中的端口仅作示意，实际端口以 wxdown-service 控制台显示为准。如果启动时使用了 `-p 65005`，这里就填写 `65005`。

### 安装 wxdown-service 证书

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

macOS 参考命令：

```bash
sudo security add-trusted-cert -d -p ssl -p basic -k /Library/Keychains/System.keychain ~/.mitmproxy/mitmproxy-ca-cert.pem
```

证书安装后建议关闭并重新打开浏览器，再回到网站「会话中心」连接本地助手。

### 常用启动选项

默认情况下，mitmproxy 代理端口是 `65000`，WebSocket 端口是 `65001`。

指定 mitmproxy 代理端口：

```bash
wxdown-service.exe -p 65005
```

指定 WebSocket 端口：

```bash
wxdown-service.exe -w 65006
```

开启调试日志：

```bash
wxdown-service.exe -d
```

查看版本号：

```bash
wxdown-service.exe -v
```

如果修改了 WebSocket 端口，网站「会话中心」里也要填写对应的新地址，例如 `wss://127.0.0.1:65006`。

### 常见故障

#### 端口被占用

如果提示端口占用，可以通过 `-p` 或 `-w` 改端口。改了 WebSocket 端口后，网站里也要同步修改连接地址。

#### 未检测到证书

按程序窗口提示重新安装 mitmproxy CA 证书。如果之前装过旧证书，可以先在 Windows 证书管理器中删除旧的 mitmproxy 证书，再重新安装。

#### 前端连接 wss 失败

优先检查三点：

- mitmproxy CA 是否已经安装并受信任
- Firefox 是否已经单独导入证书
- 浏览器是否需要重启以刷新证书状态

#### 代理链路异常

如果 HTTPS 请求校验失败或代理链路异常，可能是 Windows 手动代理没有正确指向 wxdown-service、环境变量中存在 `HTTP_PROXY` / `HTTPS_PROXY` 干扰，或者防火墙、安全软件拦截了本地代理。

#### 查看日志

打包版日志通常在：

```text
<程序目录>\_internal\resources\logs\wxdown.log
```

源码运行时日志通常在：

```text
resources\logs\wxdown.log
```

使用 `-d` 启动可以看到更多调试信息。

### 注意

- 必须在微信客户端里打开文章，浏览器直接打开通常抓不到需要的凭据
- 未安装或未信任 mitmproxy CA 证书时，网站可能无法连接 `wss://127.0.0.1:65001`
- 当前 wxdown-service 修复版已支持 `mp.weixin.qq.com/s/...` 短链接识别
- 程序运行期间不要关闭窗口
- 凭据有时效，识别后尽快同步
- 遇到微信 `freq control` 时，先暂停一段时间再试

## 方案二：mitmproxy + credential.py

当 `wxdown-service` 不可用，或需要手动调试时，可以使用 mitmproxy 插件。

### 安装 mitmproxy

Windows 建议使用官方安装包。安装后重新打开命令行，检查：

```bash
mitmdump --version
```

如果提示 `mitmdump 不是内部或外部命令`，说明 mitmproxy 没有安装成功，或者安装目录没有加入 PATH。

### 启动插件

下载本仓库中的插件：

```text
plugins/credential.py
```

进入插件所在目录后运行：

```bash
mitmdump -s credential.py -q
```

启动后命令行会显示本次会话密钥。这个密钥需要填到网站的「连接本地助手」弹窗中。

插件会同时启动一个本地接口：

```text
http://127.0.0.1:8088
```

网站会通过以下接口读取识别到的凭据：

```text
GET http://127.0.0.1:8088/credentials
Authorization: 本次会话密钥
```

### 配置代理和证书

1. 保持 `mitmdump -s credential.py -q` 正在运行
2. 将微信所在设备的代理指向运行 mitmproxy 的电脑
3. 代理端口通常是 `8080`
4. 访问 `http://mitm.it`
5. 下载当前系统对应的 mitmproxy 证书
6. 将证书安装到受信任的根证书颁发机构
7. 回到微信客户端打开公众号文章

## 成功路径

1. 启动 wxdown-service 或 mitmproxy
2. 在网站「会话中心」连接本地助手
3. 在微信客户端打开公众号文章
4. 网站识别到公众号
5. 添加公众号
6. 同步历史文章或下载正文

## 敏感信息提醒

`cookie`、`key`、`pass_ticket`、`wap_sid2` 都属于敏感信息。不要公开、截图或发送给其他人。

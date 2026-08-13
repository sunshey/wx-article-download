# 本地助手使用说明

本地助手用于帮助网站识别微信客户端中的公众号文章请求。识别成功后，网站可以获得公众号 fakeid、文章链接和部分临时凭据，用于添加公众号、同步历史文章或下载需要登录态的数据。

## 方案一：wxdown-service

推荐优先使用 `wxdown-service`。

### 步骤

1. 从 Releases 下载 `wxdown-service-windows.zip`：https://github.com/sunshey/wx-article-download/releases
2. 解压后双击运行 `wxdown-service.exe`
3. 按程序提示安装并信任本地证书
4. 保持程序窗口不要关闭
5. 打开 https://mp.sotool.top
6. 进入「会话中心」
7. 点击「连接本地助手」
8. 选择 `wxdown 程序版`
9. 填入程序显示的 WebSocket 地址，默认是：

```text
wss://127.0.0.1:65001
```

10. 点击开始监听
11. 在微信客户端里打开目标公众号文章
12. 网站识别到公众号后，点击添加公众号或同步历史文章

### 安装 wxdown-service 证书

`wxdown-service` 使用本地安全 WebSocket 地址连接网站，默认地址是 `wss://127.0.0.1:65001`。首次使用时需要安装并信任程序生成的本地证书，否则浏览器会拒绝连接本地助手。

常见处理方式：

1. 启动 `wxdown-service.exe`
2. 按程序窗口提示下载或安装证书
3. 将证书安装到 Windows 的「受信任的根证书颁发机构」
4. 关闭并重新打开浏览器
5. 回到网站「会话中心」重新连接本地助手

### 注意

- 必须在微信客户端里打开文章，浏览器直接打开通常抓不到需要的凭据
- 未安装或未信任证书时，网站可能无法连接 `wss://127.0.0.1:65001`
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

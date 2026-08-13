# 公众号文章下载工具

这是一个在线公众号文章下载与导出工具的发布仓库。本仓库只提供产品介绍、使用说明和本地助手相关文件，不包含网站源码。

在线地址：

https://mp.sotool.top

## 功能

- 单篇公众号文章解析与下载
- 公众号文章列表管理
- 已下载文章导出为 TXT、Markdown、HTML、JSON、Excel 等格式
- 支持通过本地助手识别公众号凭据，用于同步历史文章或补充评论、阅读量等需要登录态的数据
- 支持 `mp.weixin.qq.com/s/...` 文章短链接识别

## 快速开始

1. 打开 https://mp.sotool.top
2. 在「单篇下载」中粘贴公众号文章链接，抓取正文内容
3. 在「文章库」中查看、筛选和批量导出文章
4. 如果需要同步公众号历史文章，进入「会话中心」连接本地助手

大部分公开文章正文可以不登录直接下载。历史文章同步、评论、阅读量等能力通常需要微信侧登录态，建议使用本地助手辅助识别。

## 本地助手

本仓库提供两种本地助手方式：

- `wxdown-service`：推荐方式，配置较简单
- `mitmproxy + credential.py`：备用方式，适合需要手动调试请求的场景

详细说明见：

- [本地助手使用说明](docs/local-helper.md)
- [常见问题](docs/faq.md)

## 文件说明

```text
.
├─ README.md
├─ LICENSE
├─ docs/
│  ├─ local-helper.md
│  ├─ faq.md
│  └─ privacy.md
├─ plugins/
│  └─ credential.py
├─ service/
│  └─ wx_download.service
└─ downloads/
   └─ README.md
```

## 下载

`wxdown-service` 建议通过 GitHub Releases 发布，避免把二进制文件直接提交到仓库。

下载页：

https://github.com/qiye45/wechatDownload/releases

如果你使用自己的 GitHub 仓库发布，请把网站内的下载地址和这里的 Releases 地址改成你的仓库地址。

## 安全说明

本地助手会读取微信文章请求中的 cookie、key、pass_ticket 等临时凭据信息。请只在自己的电脑和自己的微信账号上使用，不要把识别到的凭据截图或发送给他人。

通过本工具获取的公众号文章内容，版权归原作者所有。请在合理范围内学习、备份和整理使用。


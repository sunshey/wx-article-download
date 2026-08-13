# 下载文件

建议不要把 `wxdown-service` 二进制文件直接提交到 Git 仓库，而是放到 GitHub Releases。

当前下载地址：

https://github.com/qiye45/wechatDownload/releases

推荐发布结构：

```text
Release v1.0.0
├─ wxdown-service-windows-x64.zip
├─ wxdown-service-macos-arm64.zip
├─ wxdown-service-linux-x64.tar.gz
└─ checksums.txt
```

如果只有 Windows 版本，可以先只发布：

```text
wxdown-service-windows-x64.zip
```

发布后，把 README 中的下载地址改成你的新 GitHub Releases 地址。


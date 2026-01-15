# 📥 通用企业邮箱下载工具

# Generic Enterprise Email Downloader

[![Python](https://img.shields.io/badge/Python-3.6%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()
![Supports](https://img.shields.io/badge/支持-网易%20%7C%20139%20%7C%20自定义IMAP-orange.svg)

**一款功能强大、简单易用的企业邮箱备份工具。**
轻松将您的 **网易企业邮箱**、**中国移动 139 邮箱** 或任何 **自定义 IMAP** 服务器的邮件备份到本地电脑。

[English Documentation](README_EN.md) | [报告问题](https://github.com/yourusername/eMailDownloader/issues)

---

## ✨ 核心功能

- **🚀 多邮箱支持**：内置网易企业邮箱 (163) 和中国移动 (139) 预设，同时支持任意自定义 IMAP 服务器。
- **⚡ 高性能下载**：采用多线程下载引擎，速度比普通下载器快 3-5 倍。
- **🛡️ 智能断点续传**：自动跳过已下载的邮件。如果下载中断，重启程序即可从断点处继续。
- **📂 完整备份**：保存完整的邮件内容（HTML/文本）和所有附件，并保持清晰的文件夹结构。
- **🧠 零配置模式**：交互式向导引导您完成设置 - 无需编写代码或复杂的配置文件。
- **🔍 智能筛选**：支持按日期（如“仅下载 2023 年后的邮件”）或文件夹（收件箱/已发送）筛选，节省时间和空间。

---

## 🚀 快速开始

### 1. 选择您的平台

| 平台 | 操作 | 启动脚本 |
| :--- | :--- | :--- |
| **Windows** | 双击运行 | `Windows/start_downloader_simple.bat` |
| **macOS** | 双击运行 | `Mac/start_downloader.command` |
| **Linux** | 终端运行 | `Linux/start_downloader.sh` |

### 2. 交互式设置

运行脚本后，只需按照提示回答几个简单问题：

```text
【步骤 1】选择邮箱服务商
  1. 网易企业邮箱
  2. 139 邮箱
  3. 自定义 IMAP 服务器
> 1

【步骤 2】输入账号信息
邮箱账号: yourname@company.com
邮箱密码: ********* (推荐使用授权码)

【步骤 3】选择下载内容
  1. 只下载收件箱
  2. 只下载已发送
  3. 全部下载 (推荐)
> 3
```

🎉 **就是这么简单！** 下载器将立即开始备份您的邮件。

---

## 📂 项目结构

```text
eMailDownloader/
├── Mac/                         # macOS 启动脚本
├── Windows/                     # Windows 启动脚本
├── Linux/                       # Linux 启动脚本
├── Docs/                        # 详细文档
│   ├── README_simple.md         # 快速入门指南
│   └── user_guide_non_tech.md   # 详细用户手册
├── easy_mail_downloader.py      # 核心应用程序
├── downloader.py                # 下引擎共享模块
├── mail_config_auto.json        # 自动生成的配置 (可安全删除)
└── env_check.py                 # 环境诊断工具
```

---

## ⚙️ 高级用法

对于高级用户，您可以使用配置文件 `mail_config.json` 来代替交互式向导，这在需要自动化运行时非常有用。

1. 将 `mail_config.json.example` 复制为 `mail_config.json`。
2. 编辑文件内容：

   ```json
   {
     "email_account": "user@example.com",
     "imap_server": "imap.custom-server.com",
     "download_options": {
       "max_workers": 5,
       "folders": ["INBOX", "ProjectX"]
     }
   }
   ```

3. 运行 `python3 download_netease_mail_config.py`。

---

## 🛠️ 故障排除

**常见问题：**

- **"Python not found" (未找到 Python)**：请确保已安装 Python 3.6+ 并将其添加到了系统 PATH 中。[下载 Python](https://www.python.org/downloads/)。
- **"Login failed" (登录失败)**：请检查密码。如果您使用的是网易/163/QQ 邮箱，通常需要使用 **授权码** 而不是登录密码。
- **"Connection timeout" (连接超时)**：请检查您的网络连接或 VPN 设置。

👉 更多详情请参阅 [故障排除指南](Windows/troubleshooting.md)。

---

## 🤝 贡献代码

欢迎提交 Pull Request 来改进这个项目！

1. Fork 本项目
2. 创建您的特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交您的更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 提交 Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证。详见 `LICENSE` 文件。

---

**祝您使用愉快！** 📧

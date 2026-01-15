# � Generic Enterprise Email Downloader

# 通用企业邮箱下载工具

[![Python](https://img.shields.io/badge/Python-3.6%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()
![Supports](https://img.shields.io/badge/Supports-Netease%20%7C%20139%20%7C%20Custom%20IMAP-orange.svg)

**A powerful, user-friendly email downloader designed for enterprise mailboxes.**
Easily backup your emails from **Netease Enterprise**, **China Mobile 139**, or any **Custom IMAP** server to your local machine.

[中文文档](Docs/README_simple.md) | [Report Issue](https://github.com/yourusername/eMailDownloader/issues)

---

## ✨ Key Features

- **🚀 Multi-Provider Support**: Built-in presets for Netease Enterprise (163) and China Mobile (139), plus support for any custom IMAP server.
- **⚡ High Performance**: Multi-threaded downloading engine speeds up the process by 3-5x compared to standard downloaders.
- **🛡️ Smart Resume**: Automatically skips already downloaded emails. Interrupted? Just restart and it continues where it left off.
- **📂 Complete Backup**: Saves full email content (HTML/Text) and all attachments in a structured folder hierarchy.
- **🧠 Zero-Config Mode**: Interactive wizard guides you through setup - no coding or complex config files needed.
- **🔍 Smart Filtering**: Filter by date (e.g., "Only emails from 2023") or folder (Inbox/Sent) to save space and time.

---

## 🚀 Quick Start

### 1. Choose Your Platform

| Platform | Action | Launch Script |
| :--- | :--- | :--- |
| **Windows** | Double-click | `Windows/start_downloader_simple.bat` |
| **macOS** | Double-click | `Mac/start_downloader.command` |
| **Linux** | Terminal | `./Linux/start_downloader.sh` |

### 2. Interactive Setup

When you run the script, simply answer the prompts:

```text
【Step 1】Select Email Provider
  1. Netease Enterprise Mail
  2. 139 Mail
  3. Custom IMAP Server
> 1

【Step 2】Enter Account Info
Email: yourname@company.com
Password: ********* (Auth code recommended)

【Step 3】Select Folders
  1. Login Only
  2. Sent Only
  3. All (Recommended)
> 3
```

🎉 **That's it!** The downloader will start fetching your emails immediately.

---

## � Project Structure

```text
eMailDownloader/
├── Mac/                         # macOS startup scripts
├── Windows/                     # Windows startup scripts
├── Linux/                       # Linux startup scripts
├── Docs/                        # Documentation
│   ├── README_simple.md         # Beginner's Guide
│   ├── user_guide_non_tech.md   # Detailed User Manual
│   └── changelog_en.md          # Version History
├── easy_mail_downloader.py      # Core Application
├── downloader.py                # Shared Download Engine
├── mail_config_auto.json        # Auto-generated config (safe to delete)
└── env_check.py                 # Environment Diagnostic Tool
```

---

## ⚙️ Advanced Usage

For power users, you can use the configuration file `mail_config.json` instead of the interactive wizard.

1. Copy `mail_config.json.example` to `mail_config.json`.
2. Edit the file:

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

3. Run `python3 download_netease_mail_config.py`.

---

## 🛠️ Troubleshooting

**Common Issues:**

- **"Python not found"**: Ensure Python 3.6+ is installed and added to your system PATH. [Download Python](https://www.python.org/downloads/).
- **"Login failed"**: Double-check your password. If using Netease/163/QQ, you might need an **Authorization Code** instead of your login password.
- **"Connection timeout"**: Check your network or VPN settings.

👉 See [Troubleshooting Guide](Windows/troubleshooting.md) for more details.

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## � License

Distributed under the MIT License. See `LICENSE` for more information.

---

**Happy Downloading!** 📧

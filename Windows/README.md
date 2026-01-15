# 🪟 Windows 版使用说明 (通用企业邮箱下载工具)

## ⚡ 快速开始

### 推荐方式（如遇到问题优先尝试）

1. **双击运行**：`start_downloader_simple.bat` ⭐ 推荐
2. **或使用标准版**：`start_downloader.bat`
3. **按照向导操作**：程序会问您几个简单问题，回答后自动开始下载

### ⚠️ 如果遇到 'n' 命令错误或进入 Python 交互模式

立即尝试：

1. 运行 `start_downloader_simple.bat`
2. 或运行 `debug_info.bat` 收集诊断信息
3. 查看 `troubleshooting.md` 的"问题 0"部分

---

## 📋 准备工作

确保已安装 Python 3：

- 下载地址：<https://www.python.org/downloads/>
- 安装时勾选"Add Python to PATH"

---

## 💡 提示

- 确保已连接网络
- 建议使用授权码而不是密码
- 下载完成后会自动打开文件夹

---

## 🔧 需要帮助？

### 遇到问题？

1. **快速诊断**：双击运行 `check_env.bat` 或 `debug_info.bat`
2. **使用简化版**：双击运行 `start_downloader_simple.bat`
3. **查看故障排除**：打开 `troubleshooting.md` ⭐ 新增
4. **环境检查**：返回上级目录，运行 `env_check.py`

### 可用的工具

- `start_downloader.bat` - 标准版启动脚本
- `start_downloader_simple.bat` - 简化版启动脚本（推荐） ⭐ 新增
- `check_env.bat` - Python 环境诊断工具
- `debug_info.bat` - 详细调试信息收集工具 ⭐ 新增
- `troubleshooting.md` - 详细的问题解决方案 ⭐ 新增

### 查看详细文档

- `Docs\README_simple.md`
- `Docs\user_guide_non_tech.md`
- `troubleshooting.md` ⭐ 新增

---

## ⚠️ 常见问题速查

### 问题 1: 'python' 不是内部或外部命令

**解决方法**：

1. 下载并安装 Python：<https://www.python.org/downloads/>
2. ⚠️ 安装时务必勾选 **"Add Python to PATH"**
3. 安装完成后重启命令提示符
4. 或运行 `check_env.bat` 进行诊断

### 问题 2: 'n' 不是内部或外部命令 + Python 进入交互模式

**解决方法**：

1. 使用 `start_downloader_simple.bat` 代替标准版
2. 运行 `debug_info.bat` 收集诊断信息
3. 查看 `troubleshooting.md` 的"问题 0"获取详细解决方案

### 问题 3: 其他错误

请查看 `troubleshooting.md`，里面包含了所有常见问题的详细解决方案。

---

**祝您使用愉快！** 🎉

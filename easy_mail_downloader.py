#!/usr/bin/env python3
"""
网易/139企业邮箱下载工具 - 性能优化版
专为非技术人员设计，通过交互式问答完成配置和下载
"""

import os
import sys
import json
import time
from datetime import datetime
from downloader import EmailDownloader

def print_header():
    """打印程序头部"""
    print("\n" + "=" * 70)
    print(" " * 18 + "通用企业邮箱下载工具")
    print(" " * 20 + "支持网易/139/自定义邮箱")
    print("=" * 70)


def get_user_input(prompt, default=None, password=False):
    """获取用户输入"""
    if default:
        prompt_text = f"{prompt} [默认: {default}]: "
    else:
        prompt_text = f"{prompt}: "

    if password:
        import getpass
        value = getpass.getpass(prompt_text)
    else:
        value = input(prompt_text).strip()

    return value if value else default


def yes_no_question(prompt, default=True):
    """是/否问题"""
    default_text = "Y/n" if default else "y/N"
    answer = input(f"{prompt} [{default_text}]: ").strip().lower()

    if not answer:
        return default

    return answer in ['y', 'yes', '是']

def save_config(config, filename="mail_config_auto.json"):
    """保存配置到文件（不保存密码）"""
    try:
        config_to_save = config.copy()
        if 'email_password' in config_to_save:
            config_to_save['email_password'] = ''

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(config_to_save, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"保存配置失败: {e}")
        return False


def load_saved_config(filename="mail_config_auto.json"):
    """加载已保存的配置"""
    try:
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception:
        pass
    return None


def interactive_setup():
    """交互式配置向导"""
    print_header()

    print("\n欢迎使用通用邮箱下载工具！")
    print("本工具将帮助您轻松下载邮箱中的所有邮件到电脑。")
    print("\n✨ 特性：")
    print("  - 支持网易企业邮箱、139邮箱及自定义IMAP服务")
    print("  - 多线程并发下载，速度提升3-5倍")
    print("  - 批量获取邮件信息，减少网络请求")
    print("  - 默认只下载2020年后的邮件，节省时间和空间")
    print("  - 智能断点续传，下载中断可继续")
    print("\n接下来，我会问您几个简单的问题，请按照提示操作即可。\n")

    # 检查是否有已保存的配置
    saved_config = load_saved_config()
    if saved_config and saved_config.get('email_account'):
        print("检测到之前保存的配置：")
        print(f"  邮箱账号: {saved_config.get('email_account')}")
        imap_host = saved_config.get('imap_server', 'Unknown')
        print(f"  IMAP服务: {imap_host}")
        print(f"  保存目录: {saved_config.get('save_dir')}")
        if yes_no_question("\n是否使用之前的配置（仍需重新输入密码）？", True):
            print("\n请重新输入密码：")
            saved_config['email_password'] = get_user_input("请输入邮箱密码或授权码", password=True)
            while not saved_config['email_password']:
                print("✗ 密码不能为空，请重新输入")
                saved_config['email_password'] = get_user_input("请输入邮箱密码或授权码", password=True)
            return saved_config
        print()

    config = {}

    # 第0步：选择邮箱服务商
    print("【步骤 1/7】选择邮箱服务商")
    print("-" * 70)
    print("请选择您的邮箱类型：")
    print("  1. 网易企业邮箱 (imap.qiye.163.com)")
    print("  2. 139 邮箱 (imap.139.com)")
    print("  3. 自定义 IMAP 服务器")
    
    provider_choice = get_user_input("请选择 [1-3]", default="1")
    
    if provider_choice == "1":
        config['imap_server'] = "imap.qiye.163.com"
        config['imap_port'] = 993
        print("✓ 已选择: 网易企业邮箱")
    elif provider_choice == "2":
        config['imap_server'] = "imap.139.com"
        config['imap_port'] = 993
        print("✓ 已选择: 139 邮箱")
    else:
        config['imap_server'] = get_user_input("请输入 IMAP 服务器地址")
        config['imap_port'] = int(get_user_input("请输入 IMAP 端口", default="993"))
        print(f"✓ 已设置服务器: {config['imap_server']}:{config['imap_port']}")

    # 第1步：邮箱账号
    print("\n【步骤 2/7】输入邮箱信息")
    print("-" * 70)
    config['email_account'] = get_user_input("请输入您的邮箱账号（如: zhangsan@company.com）")

    while not config['email_account'] or '@' not in config['email_account']:
        print("✗ 邮箱格式不正确，请重新输入")
        config['email_account'] = get_user_input("请输入您的邮箱账号")

    # 第2步：密码
    print("\n【步骤 3/7】输入密码")
    print("-" * 70)
    print("提示：建议使用「授权码」而不是直接使用邮箱密码")
    
    config['email_password'] = get_user_input("请输入邮箱密码或授权码", password=True)

    while not config['email_password']:
        print("✗ 密码不能为空，请重新输入")
        config['email_password'] = get_user_input("请输入邮箱密码或授权码", password=True)

    # 第3步：保存位置
    print("\n【步骤 4/7】选择保存位置")
    print("-" * 70)
    default_dir = os.path.join(os.path.expanduser("~"), "邮件下载")
    config['save_dir'] = get_user_input(
        "邮件将保存到哪个文件夹？",
        default=default_dir
    )

    # 第4步：选择要下载的文件夹
    print("\n【步骤 5/7】选择要下载的邮件")
    print("-" * 70)
    print("您想下载哪些邮件？")
    print("  1. 只下载收件箱")
    print("  2. 只下载已发送")
    print("  3. 同时下载已发送和收件箱（推荐）")
    print("  4. 自定义（连接后手动选择）")

    choice = get_user_input("请选择 [1-4]", default="3")

    if choice == "1":
        folders = ["INBOX"]
    elif choice == "2":
        folders = ["Sent"]
    elif choice == "3":
        folders = ["Sent", "INBOX"]
    else:
        folders = None

    # 第5步：日期范围（默认2020年后）
    print("\n【步骤 6/7】选择日期范围")
    print("-" * 70)
    print("为了提高下载速度和节省存储空间，建议只下载近期邮件。")

    date_choice = input("请选择：\n"
                        "  1. 只下载2020年后的邮件（推荐，默认）\n"
                        "  2. 只下载2022年后的邮件\n"
                        "  3. 只下载2023年后的邮件\n"
                        "  4. 下载所有邮件（不推荐，耗时长）\n"
                        "  5. 自定义日期\n"
                        "您的选择 [默认: 1]: ").strip() or "1"

    start_date = None
    if date_choice == "1":
        start_date = "01-Jan-2020"
    elif date_choice == "2":
        start_date = "01-Jan-2022"
    elif date_choice == "3":
        start_date = "01-Jan-2023"
    elif date_choice == "4":
        start_date = None
    elif date_choice == "5":
        year = get_user_input("请输入年份（如：2020）", default="2020")
        start_date = f"01-Jan-{year}"

    if start_date:
        print(f"✓ 将下载 {start_date} 之后的邮件")
    else:
        print("⚠ 将下载全部邮件，这可能需要很长时间")

    # 第6步：高级选项
    print("\n【步骤 7/7】高级选项")
    print("-" * 70)

    download_all = yes_no_question("是否下载所有符合条件的邮件？", True)

    max_count = None
    if not download_all:
        try:
            max_count = int(get_user_input("请输入每个文件夹最大下载数量", default="100"))
        except ValueError:
            max_count = 100

    skip_existing = yes_no_question("是否跳过已下载的邮件（断点续传）？", True)
    
    auto_confirm = True # 交互模式下默认自动确认，因为前面已经问过了

    config['download_options'] = {
        'folders': folders,
        'max_count': max_count,
        'start_date': start_date,
        'skip_existing': skip_existing, 
        'auto_confirm': auto_confirm
    }
    
    # 保存配置
    save_config(config)
    print("✓ 配置已保存")

    return config


def main():
    try:
        # 获取配置
        config = interactive_setup()
        
        # 实例化下载器
        downloader = EmailDownloader(
            username=config['email_account'],
            password=config['email_password'],
            save_dir=config['save_dir'],
            imap_server=config['imap_server'],
            imap_port=config['imap_port']
        )
        
        # 连接登录
        if not downloader.connect():
            return
        if not downloader.login():
            return
            
        # 准备下载选项
        opts = config['download_options']
        folders = opts['folders']
        
        # 如果需要手动选择文件夹
        if not folders:
            all_folders = downloader.get_folders()
            if not all_folders:
                print("未找到任何文件夹")
                return
            
            print("\n可用文件夹:")
            for i, f in enumerate(all_folders, 1):
                print(f"  {i}. {f}")
            
            indices = get_user_input("请输入要下载的文件夹序号（逗号分隔，如 1,3）")
            if indices:
                try:
                    selected_indices = [int(x.strip()) for x in indices.split(',')]
                    folders = [all_folders[i-1] for i in selected_indices if 0 < i <= len(all_folders)]
                except:
                    print("输入无效，默认下载收件箱")
                    folders = ["INBOX"]
            else:
                 folders = ["INBOX"]
        
        # 开始下载任务
        total_stats = {'success': 0, 'failed': 0, 'skipped': 0, 'total': 0}
        start_time = time.time()
        
        for folder in folders:
            stats = downloader.download_emails(
                folder=folder,
                max_count=opts['max_count'],
                start_date=opts['start_date'],
                skip_existing=opts['skip_existing'],
                auto_confirm=opts['auto_confirm']
            )
            for k in total_stats:
                total_stats[k] += stats[k]
                
        # 最终总结
        elapsed = time.time() - start_time
        print("\n" + "=" * 70)
        print("全部任务完成！")
        print(f"总耗时: {int(elapsed // 60)}分{int(elapsed % 60)}秒")
        print(f"总成功: {total_stats['success']}")
        print(f"总文件位置: {config['save_dir']}")
        print("=" * 70)
        
    except KeyboardInterrupt:
        print("\n\n用户取消操作")
    except Exception as e:
        print(f"\n发生未预期的错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
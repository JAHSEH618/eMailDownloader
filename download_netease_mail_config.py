#!/usr/bin/env python3
"""
企业邮箱批量下载脚本 - 配置文件版本
支持使用JSON配置文件来管理账号和下载选项，支持网易/139/自定义IMAP
"""

import os
import sys
import json
import time
from datetime import datetime
from downloader import EmailDownloader

def load_config(config_file):
    """加载配置文件"""
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return config
    except FileNotFoundError:
        print(f"错误: 配置文件 {config_file} 不存在")
        print("请复制 mail_config.json.example 为 mail_config.json 并填写正确的配置")
        return None
    except json.JSONDecodeError as e:
        print(f"错误: 配置文件格式错误: {e}")
        return None


def main():
    """主函数"""
    print("\n" + "=" * 70)
    print(" " * 15 + "企业邮箱批量下载工具 (Config模式)")
    print("=" * 70)

    # 读取配置文件
    config_file = "mail_config.json"
    if len(sys.argv) > 1:
        config_file = sys.argv[1]

    config = load_config(config_file)
    if not config:
        return

    # 获取配置
    email_account = config.get('email_account')
    email_password = config.get('email_password')
    save_dir = config.get('save_dir', './mail_downloads')
    imap_server = config.get('imap_server', 'imap.qiye.163.com')
    imap_port = config.get('imap_port', 993)
    max_workers = config.get('max_workers', 3)
    download_options = config.get('download_options', {})

    # 验证必要的配置
    if not email_account or email_account == "your_email@company.com":
        print("✗ 错误: 请在配置文件中填写正确的邮箱账号")
        return

    if not email_password or email_password == "your_password_or_auth_code":
        print("✗ 错误: 请在配置文件中填写正确的邮箱密码或授权码")
        return

    print(f"\n账号: {email_account}")
    print(f"服务器: {imap_server}")
    print(f"保存目录: {save_dir}")

    # 创建下载器实例
    downloader = EmailDownloader(
        email_account,
        email_password,
        save_dir,
        imap_server,
        imap_port,
        max_workers=max_workers
    )

    # 连接和登录
    if not downloader.connect():
        return

    if not downloader.login():
        return

    try:
        # 获取文件夹列表
        print("\n正在获取邮箱文件夹列表...")
        available_folders = downloader.get_folders()
        if available_folders:
            print("\n可用的文件夹:")
            for idx, folder in enumerate(available_folders, 1):
                print(f"  {idx}. {folder}")

        # 从配置中获取下载选项
        folders = download_options.get('folders', ['INBOX'])
        max_count = download_options.get('max_count')
        start_date = download_options.get('start_date')
        skip_existing = download_options.get('skip_existing', True)
        auto_confirm = download_options.get('auto_confirm', False)

        # 兼容旧配置格式（folder）
        if 'folder' in download_options and 'folders' not in download_options:
            folders = [download_options['folder']]

        # 确保 folders 是列表
        if not isinstance(folders, list):
            folders = [folders]

        # 打印下载配置
        print(f"\n下载配置:")
        print(f"  文件夹: {', '.join(folders)}")
        print(f"  数量限制: {'无限制（全部下载）' if max_count is None else f'{max_count} 封'}")
        print(f"  日期筛选: {start_date if start_date else '无'}")
        print(f"  断点续传: {'是' if skip_existing else '否'}")
        print(f"  自动确认: {'是' if auto_confirm else '否'}")

        # 下载所有指定文件夹的邮件
        total_stats = {
            'success': 0,
            'failed': 0,
            'skipped': 0,
            'total': 0
        }

        overall_start_time = time.time()

        for idx, folder in enumerate(folders, 1):
            print(f"\n{'#' * 70}")
            print(f"正在处理文件夹 [{idx}/{len(folders)}]: {folder}")
            print(f"{'#' * 70}")

            # 下载邮件
            stats = downloader.download_emails(
                folder=folder,
                max_count=max_count,
                start_date=start_date,
                skip_existing=skip_existing,
                auto_confirm=auto_confirm
            )

            # 累加统计
            total_stats['success'] += stats['success']
            total_stats['failed'] += stats['failed']
            total_stats['skipped'] += stats['skipped']
            total_stats['total'] += stats['total']

        # 总体统计信息
        overall_elapsed = time.time() - overall_start_time

        print(f"\n{'=' * 70}")
        print(" " * 25 + "总体统计")
        print(f"{'=' * 70}")
        print(f"  处理文件夹数: {len(folders)}")
        print(f"  成功下载: {total_stats['success']} 封")
        print(f"  下载失败: {total_stats['failed']} 封")
        print(f"  跳过已下载: {total_stats['skipped']} 封")
        print(f"  邮件总数: {total_stats['total']} 封")
        print(f"  总用时: {int(overall_elapsed//60)}分{int(overall_elapsed%60)}秒")
        if total_stats['success'] > 0 and overall_elapsed > 0:
            print(f"  平均速度: {total_stats['success']/overall_elapsed:.2f} 封/秒")
        print(f"  保存位置: {save_dir}")
        print(f"{'=' * 70}\n")

    finally:
        # 关闭连接
        downloader.close()


if __name__ == "__main__":
    main()
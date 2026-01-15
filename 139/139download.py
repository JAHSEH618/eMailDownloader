import imaplib
import email
from email.header import decode_header
import os
import re
import math
import concurrent.futures
import threading

# ================= 配置区域 =================
EMAIL_USER = '18502529712@139.com'  # 替换为你的139邮箱地址
EMAIL_PASS = '7ba24b3f3335ce952400'  # 替换为开启IMAP服务时获取的授权码 (不是登录密码)
IMAP_SERVER = 'imap.139.com'
BASE_SAVE_FOLDER = '/Users/okonma/Downloads/Yakey'
MAX_WORKERS = 8  # 线程数 (建议 4-10，设置过大可能会被139服务器暂时封锁IP)

# 目标文件夹
TARGET_FOLDERS = {
    "草稿箱": "&g0l6P3ux-",
    "已发送": "&XfJT0ZAB-"
}
# ===========================================

# 打印锁，防止多个线程同时打印导致控制台乱码
print_lock = threading.Lock()


def safe_print(msg):
    with print_lock:
        print(msg)


def clean_filename(filename):
    return re.sub(r'[\\/*?:"<>|]', "", filename).strip()


def decode_str(s):
    if not s: return ""
    value, encoding = decode_header(s)[0]
    if isinstance(value, bytes):
        try:
            value = value.decode(encoding if encoding else 'utf-8', errors='ignore')
        except:
            value = value.decode('utf-8', errors='ignore')
    return str(value)


def download_chunk(folder_code, folder_name, save_dir, email_ids_chunk, start_index):
    """
    工作线程函数：负责建立独立连接并下载分配到的那一批邮件
    """
    try:
        # 每个线程必须建立自己的连接
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(EMAIL_USER, EMAIL_PASS)
        mail.select(folder_code)

        for i, e_id in enumerate(email_ids_chunk):
            global_index = start_index + i
            try:
                # 检查文件是否已存在
                # 这里我们无法预知文件名(需要Subject)，所以先下载头信息或者直接覆盖
                # 为追求速度，建议先全部下载，若需跳过逻辑需在 fetch 前处理

                _, msg_data = mail.fetch(e_id, "(RFC822)")
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        subject = decode_str(msg.get("Subject", "无标题"))
                        safe_subject = clean_filename(subject) or "无标题"

                        file_name = f"{global_index}_{safe_subject}.eml"
                        file_path = os.path.join(save_dir, file_name)

                        # 简单的跳过逻辑
                        if os.path.exists(file_path):
                            safe_print(f"  [跳过] {folder_name} - {file_name}")
                            continue

                        with open(file_path, "wb") as f:
                            f.write(response_part[1])

                        safe_print(f"  [√] {folder_name} [{global_index}] 下载完毕: {safe_subject[:15]}...")

            except Exception as e:
                safe_print(f"  [!] 下载失败 (ID: {e_id}): {e}")
                continue

        mail.logout()
    except Exception as e:
        safe_print(f"  [!] 线程连接错误: {e}")


def main():
    if not os.path.exists(BASE_SAVE_FOLDER):
        os.makedirs(BASE_SAVE_FOLDER)

    # 1. 主线程：只负责获取邮件列表，不负责下载内容
    print(f"[*] 主线程正在连接 {IMAP_SERVER} 以获取邮件列表...")
    try:
        master_mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        master_mail.login(EMAIL_USER, EMAIL_PASS)
    except Exception as e:
        print(f"[!] 登录失败，请检查账号密码: {e}")
        return

    # 2. 遍历每个文件夹
    for folder_name, folder_code in TARGET_FOLDERS.items():
        print(f"\n{'=' * 40}")
        print(f"正在分析文件夹: 【{folder_name}】")

        current_save_path = os.path.join(BASE_SAVE_FOLDER, folder_name)
        if not os.path.exists(current_save_path):
            os.makedirs(current_save_path)

        try:
            status, _ = master_mail.select(folder_code)
            if status != 'OK':
                print(f"[-] 无法打开 {folder_name}，跳过。")
                continue

            status, messages = master_mail.search(None, "ALL")
            if not messages or messages[0] is None:
                print(f"[-] {folder_name} 是空的。")
                continue

            # 获取所有邮件ID列表
            all_email_ids = messages[0].split()
            total_emails = len(all_email_ids)
            print(f"[*] 共发现 {total_emails} 封邮件。")

            if total_emails == 0:
                continue

            # 3. 任务切片 (Chunking)
            # 如果邮件少于线程数，就只开需要的线程数
            num_threads = min(MAX_WORKERS, total_emails)
            chunk_size = math.ceil(total_emails / num_threads)

            print(f"[*] 启动 {num_threads} 个线程并发下载，每线程处理约 {chunk_size} 封...")

            futures = []
            with concurrent.futures.ThreadPoolExecutor(max_workers=num_threads) as executor:
                for i in range(num_threads):
                    start = i * chunk_size
                    end = min(start + chunk_size, total_emails)
                    if start >= end:
                        break

                    # 切割出当前线程需要下载的 ID 列表
                    chunk_ids = all_email_ids[start:end]

                    # 提交任务
                    # 参数: 文件夹代码, 文件夹名, 保存路径, ID切片, 起始序号(用于文件名)
                    futures.append(
                        executor.submit(download_chunk, folder_code, folder_name, current_save_path, chunk_ids,
                                        start + 1)
                    )

            # 等待所有线程完成当前文件夹的下载
            concurrent.futures.wait(futures)
            print(f"[+] 文件夹 【{folder_name}】 下载完成！")

        except Exception as e:
            print(f"[!] 处理文件夹 {folder_name} 时出错: {e}")

    master_mail.logout()
    print(f"\n{'=' * 40}")
    print("[+] 所有文件夹处理完毕！")


if __name__ == "__main__":
    main()
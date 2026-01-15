#!/usr/bin/env python3
"""
通用邮件下载核心模块
支持多线程并发下载、批量获取邮件头、断 point 续传等功能
"""

import imaplib
import email
from email.header import decode_header
import os
import json
import time
from datetime import datetime
import threading
import queue

class EmailDownloader:
    def __init__(self, username, password, save_dir, imap_server, imap_port=993, max_workers=3):
        """
        初始化邮件下载器
        
        Args:
            username: 邮箱账号
            password: 邮箱密码
            save_dir: 保存目录
            imap_server: IMAP服务器地址
            imap_port: IMAP端口
            max_workers: 最大并发线程数
        """
        self.username = username
        self.password = password
        self.save_dir = save_dir
        self.imap_server = imap_server
        self.imap_port = imap_port
        self.mail = None
        self.current_folder = None
        self.last_noop_time = time.time()

        # 线程锁
        self.connection_lock = threading.Lock()

        # 重试配置
        self.max_retries = 3
        self.retry_delay = 2
        self.download_delay = 0.05
        self.noop_interval = 60

        # 多线程配置
        self.max_workers = max_workers

        # 批量获取配置
        self.batch_size = 50

        # 创建保存目录
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

    def connect(self):
        """连接到IMAP服务器"""
        try:
            print(f"正在连接到 {self.imap_server}...")
            self.mail = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
            self.mail.sock.settimeout(60)
            print("✓ 连接成功！")
            return True
        except Exception as e:
            print(f"✗ 连接失败 ({self.imap_server}): {e}")
            return False

    def login(self):
        """登录邮箱"""
        try:
            print(f"正在登录账号 {self.username}...")
            self.mail.login(self.username, self.password)
            print("✓ 登录成功！")
            self.last_noop_time = time.time()
            return True
        except Exception as e:
            print(f"✗ 登录失败: {e}")
            print("提示: 请检查账号密码是否正确，或尝试使用授权码")
            return False

    def create_connection(self):
        """创建新的IMAP连接（用于多线程）"""
        try:
            mail = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
            mail.sock.settimeout(60)
            mail.login(self.username, self.password)
            return mail
        except Exception as e:
            # print(f"创建连接失败: {e}") # 降低噪点
            return None

    def reconnect(self, select_folder=None):
        """重新连接到服务器"""
        try:
            print("\n[连接断开] 正在尝试重新连接...")

            if self.mail:
                try:
                    self.mail.logout()
                except Exception:
                    pass

            if not self.connect():
                return False

            if not self.login():
                return False

            if select_folder:
                status, _ = self.mail.select(select_folder, readonly=True)
                if status == 'OK':
                    self.current_folder = select_folder
                    print(f"✓ 已重新选择文件夹: {select_folder}")
                    return True
                else:
                    print(f"✗ 无法重新选择文件夹: {select_folder}")
                    return False

            print("✓ 重新连接成功！")
            return True

        except Exception as e:
            print(f"✗ 重新连接失败: {e}")
            return False

    def get_folders(self):
        """获取所有邮箱文件夹"""
        try:
            status, folders = self.mail.list()
            if status == 'OK':
                folder_list = []
                for folder in folders:
                    folder_str = folder.decode()
                    parts = folder_str.split('"')
                    if len(parts) >= 3:
                        folder_name = parts[-2]
                        folder_list.append(folder_name)
                    else:
                        # 尝试其他格式解析，有些服务器返回格式可能不同
                         pass 
                
                # 如果列表为空，尝试简单的空格分割（针对某些服务器）
                if not folder_list and folders:
                     for folder in folders:
                        folder_str = folder.decode()
                        # 这是一个非常简化的fallback，可能需要根据具体服务器调整
                        if ' ' in folder_str:
                             folder_list.append(folder_str.split(' ')[-1].strip('"'))

                return folder_list
            return []
        except Exception as e:
            print(f"获取文件夹列表失败: {e}")
            return []

    def decode_str(self, s):
        """解码邮件头部字符串"""
        if s is None:
            return ""

        try:
            value, charset = decode_header(s)[0]
        except Exception:
            return str(s)
            
        if charset:
            try:
                value = value.decode(charset)
            except Exception:
                try:
                    value = value.decode('utf-8', errors='replace')
                except Exception:
                    value = str(value)
        elif isinstance(value, bytes):
            try:
                value = value.decode('utf-8', errors='replace')
            except Exception:
                value = str(value)

        return str(value)

    def clean_filename(self, filename):
        """清理文件名中的非法字符"""
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename

    def get_downloaded_mail_ids(self, folder_dir):
        """获取已下载的邮件ID列表"""
        downloaded_ids = set()
        if os.path.exists(folder_dir):
            for item in os.listdir(folder_dir):
                if os.path.isdir(os.path.join(folder_dir, item)):
                    mail_id = item.split('_')[0]
                    downloaded_ids.add(mail_id)
        return downloaded_ids

    def fetch_email_headers_batch(self, mail_ids, batch_size=50):
        """批量获取邮件头信息（性能优化关键）"""
        email_headers = {}
        total = len(mail_ids)

        print(f"正在批量获取邮件头信息...")

        for i in range(0, total, batch_size):
            batch = mail_ids[i:i + batch_size]
            progress = ((i + len(batch)) / total) * 100
            print(f"\r  进度: {progress:.1f}% ({i + len(batch)}/{total})", end='', flush=True)

            try:
                # 批量获取
                mail_id_str = b','.join(batch)
                with self.connection_lock:
                    status, data = self.mail.fetch(mail_id_str, '(BODY.PEEK[HEADER])')

                if status == 'OK':
                    # 解析批量返回的数据
                    j = 0
                    while j < len(data):
                        if isinstance(data[j], tuple):
                            try:
                                header_data = data[j][1]
                                msg = email.message_from_bytes(header_data)
                                
                                # 尝试解析邮件ID
                                # 注意：imaplib的fetch返回顺序并不一定严格对应请求顺序，
                                #但在大多数实现中是对应的。
                                # 更严谨的做法是解析 fetch 响应中的 ID，但这比较复杂。
                                # 暂时假设顺序一致，或者对于 headers 来说 ID 不那么关键（仅用于显示日志）
                                
                                # 实际上，我们需要知道哪个 ID 对应哪个 Header
                                # data[j] 格式通常是 (b'ID (BODY[HEADER] {size}', b'content')
                                # 可以从 data[j][0] 中解析出 ID
                                response_part = data[j][0]
                                if isinstance(response_part, bytes):
                                     resp_str = response_part.decode()
                                     current_id = resp_str.split()[0]
                                     
                                     email_headers[current_id] = {
                                        'subject': self.decode_str(msg['Subject']),
                                        'from': self.decode_str(msg['From']),
                                        'to': self.decode_str(msg['To']),
                                        'date': self.decode_str(msg['Date'])
                                    }
                            except Exception:
                                pass
                        j += 1

            except Exception as e:
                # 批量失败，尝试逐个获取
                for mail_id in batch:
                    try:
                        with self.connection_lock:
                            status, data = self.mail.fetch(mail_id, '(BODY.PEEK[HEADER])')
                        if status == 'OK' and data[0]:
                            header_data = data[0][1]
                            msg = email.message_from_bytes(header_data)
                            email_headers[mail_id.decode()] = {
                                'subject': self.decode_str(msg['Subject']),
                                'from': self.decode_str(msg['From']),
                                'to': self.decode_str(msg['To']),
                                'date': self.decode_str(msg['Date'])
                            }
                    except Exception:
                        continue

        print()  # 换行
        return email_headers

    def download_single_email(self, mail_id, folder, folder_dir, mail_connection):
        """
        下载单封邮件
        """
        try:
            # 获取邮件
            status, msg_data = mail_connection.fetch(mail_id, '(RFC822)')

            if status != 'OK':
                return False, "获取邮件失败"

            # 解析邮件
            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)

            # 获取邮件信息
            subject = self.decode_str(msg['Subject'])
            from_addr = self.decode_str(msg['From'])
            to_addr = self.decode_str(msg['To'])
            date = self.decode_str(msg['Date'])

            # 创建邮件保存目录
            # 限制主题长度，避免文件名过长
            clean_sub = self.clean_filename(subject[:50])
            mail_dir_name = f"{mail_id.decode()}_{clean_sub}"
            mail_dir = os.path.join(folder_dir, mail_dir_name)
            
            if not os.path.exists(mail_dir):
                os.makedirs(mail_dir)

            # 保存邮件元数据
            metadata = {
                'id': mail_id.decode(),
                'subject': subject,
                'from': from_addr,
                'to': to_addr,
                'date': date,
                'folder': folder,
                'download_time': datetime.now().isoformat()
            }

            with open(os.path.join(mail_dir, 'metadata.json'), 'w', encoding='utf-8') as f:
                json.dump(metadata, f, ensure_ascii=False, indent=2)

            # 保存原始邮件
            with open(os.path.join(mail_dir, 'raw_email.eml'), 'wb') as f:
                f.write(raw_email)

            # 提取邮件内容和附件
            attachment_count = self.extract_email_content(msg, mail_dir)

            return True, {
                'subject': subject,
                'from': from_addr,
                'date': date,
                'attachments': attachment_count
            }

        except Exception as e:
            raise e

    def extract_email_content(self, msg, save_dir):
        """提取邮件内容和附件"""
        body_text = ""
        body_html = ""
        attachment_count = 0

        attachments_dir = os.path.join(save_dir, 'attachments')

        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get('Content-Disposition', ''))

            try:
                if content_type == 'text/plain' and 'attachment' not in content_disposition:
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or 'utf-8'
                        try:
                            body_text += payload.decode(charset, errors='replace')
                        except Exception:
                            body_text += payload.decode('utf-8', errors='replace')

                elif content_type == 'text/html' and 'attachment' not in content_disposition:
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or 'utf-8'
                        try:
                            body_html += payload.decode(charset, errors='replace')
                        except Exception:
                            body_html += payload.decode('utf-8', errors='replace')

                elif content_disposition and 'attachment' in content_disposition:
                    filename = part.get_filename()
                    if filename:
                        filename = self.decode_str(filename)
                        filename = self.clean_filename(filename)

                        if not os.path.exists(attachments_dir):
                            os.makedirs(attachments_dir)

                        filepath = os.path.join(attachments_dir, filename)

                        counter = 1
                        base_name, ext = os.path.splitext(filename)
                        while os.path.exists(filepath):
                            filename = f"{base_name}_{counter}{ext}"
                            filepath = os.path.join(attachments_dir, filename)
                            counter += 1

                        with open(filepath, 'wb') as f:
                            f.write(part.get_payload(decode=True))

                        attachment_count += 1

            except Exception as e:
                continue

        if body_text:
            with open(os.path.join(save_dir, 'content.txt'), 'w', encoding='utf-8') as f:
                f.write(body_text)

        if body_html:
            with open(os.path.join(save_dir, 'content.html'), 'w', encoding='utf-8') as f:
                f.write(body_html)

        return attachment_count

    def download_emails(self, folder="INBOX", max_count=None, start_date=None, skip_existing=True, auto_confirm=False):
        """
        下载指定文件夹的邮件（多线程版本）
        """
        try:
            print(f"\n{'=' * 60}")
            print(f"正在处理文件夹: {folder}")
            print(f"{'=' * 60}")

            status, messages = self.mail.select(folder, readonly=True)
            if status != 'OK':
                print(f"✗ 无法选择文件夹 {folder}")
                return {'success': 0, 'failed': 0, 'skipped': 0, 'total': 0}

            self.current_folder = folder

            # 搜索邮件
            if start_date:
                search_criteria = f'(SINCE "{start_date}")'
                status, data = self.mail.search(None, search_criteria)
                print(f"✓ 搜索条件: {start_date} 之后的邮件")
            else:
                status, data = self.mail.search(None, 'ALL')

            if status != 'OK':
                print("✗ 搜索邮件失败")
                return {'success': 0, 'failed': 0, 'skipped': 0, 'total': 0}

            # 兼容有些服务器返回 list of bytes vs string
            if not data or not data[0]:
                 print("没有找到邮件")
                 return {'success': 0, 'failed': 0, 'skipped': 0, 'total': 0}

            mail_ids = data[0].split()
            total_mails = len(mail_ids)

            if total_mails == 0:
                print("没有找到邮件")
                return {'success': 0, 'failed': 0, 'skipped': 0, 'total': 0}

            print(f"✓ 找到 {total_mails} 封邮件")

            # 创建文件夹目录
            folder_dir = os.path.join(self.save_dir, self.clean_filename(folder))
            if not os.path.exists(folder_dir):
                os.makedirs(folder_dir)

            # 检查已下载的邮件
            downloaded_ids = self.get_downloaded_mail_ids(folder_dir) if skip_existing else set()
            if downloaded_ids:
                print(f"✓ 已下载 {len(downloaded_ids)} 封邮件（将跳过）")

            # 过滤已下载的邮件
            mail_ids_to_download = [mid for mid in mail_ids if mid.decode() not in downloaded_ids]

            if not mail_ids_to_download:
                print("✓ 所有邮件都已下载完成！")
                return {'success': 0, 'failed': 0, 'skipped': len(downloaded_ids), 'total': total_mails}

            # 限制下载数量
            original_count = len(mail_ids_to_download)
            if max_count and max_count < len(mail_ids_to_download):
                mail_ids_to_download = mail_ids_to_download[-max_count:]
                print(f"⚠ 限制下载数量: {len(mail_ids_to_download)} 封（总共 {original_count} 封待下载）")

            # 下载前确认
            if not auto_confirm and len(mail_ids_to_download) > 100:
                print(f"\n⚠ 警告: 准备下载 {len(mail_ids_to_download)} 封邮件，这可能需要较长时间。")
                confirm = input("是否继续？(y/N): ").strip().lower()
                if confirm != 'y':
                    print("已取消下载")
                    return {'success': 0, 'failed': 0, 'skipped': 0, 'total': total_mails}

            # 批量获取邮件头（可选，用于展示进度，不影响下载）
            # email_headers = self.fetch_email_headers_batch(mail_ids_to_download, self.batch_size)
            
            # 开始多线程下载
            print(f"\n开始下载 {len(mail_ids_to_download)} 封邮件...")
            print(f"使用 {self.max_workers} 个并发线程")
            print("-" * 60)

            start_time = time.time()

            # 任务队列
            mail_queue = queue.Queue()
            for mid in mail_ids_to_download:
                mail_queue.put(mid)
            
            # 使用线程安全的计数器和锁
            success_count = 0
            failed_count = 0
            stats_lock = threading.Lock()
            completed = 0
            
            # 工作线程函数
            def worker_func():
                nonlocal completed, success_count, failed_count
                
                # 每个线程维护一个长连接
                conn = self.create_connection()
                if conn:
                    try:
                        conn.select(folder, readonly=True)
                    except Exception:
                        conn = None
                
                while True:
                    try:
                        # 非阻塞获取，带超时以便优雅退出
                        mail_id = mail_queue.get(timeout=0.5)
                    except queue.Empty:
                        break
                        
                    # 确保连接可用
                    if conn is None:
                        conn = self.create_connection()
                        if conn:
                            conn.select(folder, readonly=True)
                            
                    if conn is None:
                        # 连接彻底失败
                        with stats_lock:
                            failed_count += 1
                            completed += 1
                            print(f"\r[{completed}/{len(mail_ids_to_download)}] 连接失败，跳过", end='', flush=True)
                        mail_queue.task_done()
                        continue
                        
                    # 尝试下载，带重试机制
                    item_success = False
                    retry_c = 0
                    
                    while retry_c <= self.max_retries:
                        try:
                            ok, _ = self.download_single_email(mail_id, folder, folder_dir, conn)
                            if ok:
                                item_success = True
                                break
                            else:
                                raise Exception("Download returns False")
                        except Exception as e:
                            retry_c += 1
                            if retry_c <= self.max_retries:
                                # 尝试重连
                                try:
                                    conn.logout()
                                except Exception:
                                    pass
                                time.sleep(self.retry_delay)
                                conn = self.create_connection()
                                if conn:
                                    conn.select(folder, readonly=True)
                            else:
                                pass # 最终失败
                                
                    with stats_lock:
                        if item_success:
                            success_count += 1
                        else:
                            failed_count += 1
                        completed += 1
                        
                        # 计算剩余时间
                        progress = (completed / len(mail_ids_to_download)) * 100
                        elapsed = time.time() - start_time
                        if completed > 1:
                            avg_time = elapsed / completed
                            eta_seconds = avg_time * (len(mail_ids_to_download) - completed)
                            eta_str = f"ETA: {int(eta_seconds // 60)}分{int(eta_seconds % 60)}秒"
                        else:
                            eta_str = "ETA: 计算中..."

                        print(f"\r[{completed}/{len(mail_ids_to_download)}] ({progress:.1f}%) "
                              f"成功:{success_count} 失败:{failed_count} {eta_str}          ",
                              end='', flush=True)

                    mail_queue.task_done()
                
                # 线程结束清理
                if conn:
                    try:
                        conn.logout()
                    except Exception:
                        pass
            
            # 启动线程
            threads = []
            for _ in range(self.max_workers):
                t = threading.Thread(target=worker_func)
                t.daemon = True # 设置为守护线程
                t.start()
                threads.append(t)
                
            # 等待所有线程完成
            for t in threads:
                t.join()

            print()  # 换行

            # 统计信息
            elapsed_total = time.time() - start_time
            print(f"\n{'=' * 60}")
            print(f"下载完成！")
            print(f"  成功: {success_count} 封")
            print(f"  失败: {failed_count} 封")
            print(f"  跳过: {len(downloaded_ids)} 封（已下载）")
            print(f"  总计: {total_mails} 封")
            print(f"  用时: {int(elapsed_total // 60)}分{int(elapsed_total % 60)}秒")
            if success_count > 0 and elapsed_total > 0:
                print(f"  平均速度: {success_count / elapsed_total:.2f} 封/秒")
            print(f"  保存位置: {folder_dir}")
            print(f"{'=' * 60}")

            return {
                'success': success_count,
                'failed': failed_count,
                'skipped': len(downloaded_ids),
                'total': total_mails
            }

        except Exception as e:
            print(f"✗ 下载邮件时出错: {e}")
            import traceback
            traceback.print_exc()
            return {'success': 0, 'failed': 0, 'skipped': 0, 'total': 0}

    def close(self):
        """关闭连接"""
        if self.mail:
            try:
                self.mail.close()
                self.mail.logout()
                print("\n已断开连接")
            except Exception:
                pass

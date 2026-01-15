import imaplib
import re

# ================= 配置区域 =================
EMAIL_USER = '18502529712@139.com'  # 替换为你的139邮箱地址
EMAIL_PASS = '7ba24b3f3335ce952400'  # 替换为开启IMAP服务时获取的授权码 (不是登录密码)
IMAP_SERVER = 'imap.139.com'


# ===========================================

def decode_imap_utf7(s):
    """
    将 IMAP 特有的 Modified UTF-7 编码解码为可读中文。
    例如将 '&XfJT0ZAB-' 解码为 '已发送'
    """
    if not s:
        return ""

    try:
        # 1. 提取 &...- 之间的内容
        # 2. 将 IMAP 特有的字符替换回标准 Base64 字符
        # (& -> +) 和 (, -> /)
        # 3. 使用 utf-7 解码
        res = []
        parts = re.split(r'(&[A-Za-z0-9+,]+-)', s)
        for part in parts:
            if part.startswith('&') and part.endswith('-'):
                b64_part = part[1:-1].replace(',', '/')
                # 需要补全 padding 才能正确解码
                padding = len(b64_part) % 4
                if padding:
                    b64_part += '=' * (4 - padding)
                # 这是一个简化的转换，标准库 utf-7 可以处理大部分情况，
                # 但 Python 的 utf-7 实现与 IMAP 修改版略有不同，
                # 这里使用变通方法：先替换为 + 号再用 utf-7 解码
                try:
                    decoded = ('+' + b64_part).encode('ascii').decode('utf-7')
                    res.append(decoded)
                except:
                    res.append(part)  # 解码失败保留原样
            else:
                res.append(part)
        return "".join(res)
    except Exception as e:
        return s


def list_folders():
    print(f"[*] 正在连接 {IMAP_SERVER}...")
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(EMAIL_USER, EMAIL_PASS)
        print("[+] 登录成功，正在获取文件夹列表...\n")

        # 获取列表
        status, folders = mail.list()

        print(f"{'中文名称 (仅参考)':<20} | {'代码所需的原始名称 (复制这个)':<30}")
        print("-" * 60)

        for folder_bytes in folders:
            # folder_bytes 类似于: b'(\\HasNoChildren) "/" "&XfJT0ZAB-"'
            folder_str = folder_bytes.decode('utf-8', 'ignore')

            # 使用正则提取双引号中的文件夹名称
            # 格式通常是: (\Flags) "/" "Folder Name"
            match = re.search(r'"([^"]+)"$', folder_str)

            if match:
                raw_name = match.group(1)  # 获取原始名称，如 &XfJT0ZAB-
                readable_name = decode_imap_utf7(raw_name)  # 解码为中文

                # 如果是 INBOX，通常不需要解码
                if raw_name == "INBOX":
                    readable_name = "收件箱 (INBOX)"

                print(f"{readable_name:<20} | {raw_name:<30}")
            else:
                # 没匹配到引号，直接打印
                print(f"{folder_str:<20} | {folder_str:<30}")

        mail.logout()

    except Exception as e:
        print(f"[!] 发生错误: {e}")


if __name__ == "__main__":
    list_folders()
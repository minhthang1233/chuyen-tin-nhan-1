import os
from telethon.sync import TelegramClient, events
import re
import urllib.parse

# Lấy thông tin từ biến môi trường
api_id = int(os.getenv("API_ID"))  # API_ID từ biến môi trường
api_hash = os.getenv("API_HASH")  # API_HASH từ biến môi trường
source_group = os.getenv("SOURCE_GROUP")  # Nhóm nguồn
destination_group = os.getenv("DESTINATION_GROUP")  # Nhóm đích
affiliate_id = os.getenv("AFFILIATE_ID", "17385530062")  # Affiliate ID từ biến môi trường

# Kết nối với tài khoản Telegram
client = TelegramClient('user', api_id, api_hash)

# Biến trạng thái cho phép chuyển tiếp tin nhắn
is_forwarding_enabled = False

# Username được phép gửi lệnh
authorized_user = "t3248"  # Username của user được phép bật/tắt bot

def add_https_to_links(text):
    """Thêm https:// trước các liên kết bắt đầu bằng s.shopee.vn"""
    return re.sub(r'\bs\.shopee\.vn', r'https://s.shopee.vn', text)

def convert_to_full_shopee_link(text, affiliate_id):
    """Chuyển đổi link ngắn Shopee thành link đầy đủ với affiliate ID"""
    matches = re.findall(r'https://s.shopee.vn/(\S+)', text)
    for match in matches:
        origin_link = urllib.parse.quote_plus(f'https://s.shopee.vn/{match}')
        full_link = f"https://shope.ee/an_redir?origin_link={origin_link}&affiliate_id={affiliate_id}&sub_id=1review"
        text = text.replace(f"https://s.shopee.vn/{match}", full_link)
    return text

@client.on(events.NewMessage(chats=source_group))  # Lắng nghe tin nhắn từ nhóm nguồn
async def forward_message(event):
    global is_forwarding_enabled
    if not is_forwarding_enabled:
        return  # Không làm gì nếu chuyển tiếp bị tắt

    try:
        message = event.message
        if message.text:
            modified_text = add_https_to_links(message.text)
            modified_text = convert_to_full_shopee_link(modified_text, affiliate_id)
        else:
            modified_text = message.text

        await client.send_message(destination_group, modified_text)
        print(f"Đã chuyển tiếp tin nhắn: {modified_text}")
    except Exception as e:
        print(f"Lỗi khi chuyển tiếp tin nhắn: {e}")

@client.on(events.NewMessage)  # Lắng nghe tất cả các tin nhắn
async def handle_commands(event):
    global is_forwarding_enabled
    sender = await event.get_sender()  # Lấy thông tin người gửi
    sender_username = sender.username  # Username của người gửi

    # Chỉ xử lý lệnh nếu người gửi là user được ủy quyền
    if sender_username != authorized_user:
        return

    # Kiểm tra nội dung tin nhắn
    message = event.message.text.strip()

    if message == "/onbot":
        is_forwarding_enabled = True
        await event.reply("Bot đã được bật.")
        print("Bot đã được bật.")

    elif message == "/offbot":
        is_forwarding_enabled = False
        await event.reply("Bot đã được tắt.")
        print("Bot đã được tắt.")

# Bắt đầu lắng nghe
print("Đang lắng nghe tin nhắn...")
client.start()
client.run_until_disconnected()

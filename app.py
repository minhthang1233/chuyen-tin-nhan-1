import os
import re
import urllib.parse
import asyncio
from telethon.sync import TelegramClient, events

# Lấy thông tin từ biến môi trường
api_id = int(os.getenv("API_ID"))  # API_ID từ biến môi trường
api_hash = os.getenv("API_HASH")  # API_HASH từ biến môi trường
source_group = os.getenv("SOURCE_GROUP")  # Nhóm nguồn
destination_group = os.getenv("DESTINATION_GROUP")  # Nhóm đích
affiliate_id = os.getenv("AFFILIATE_ID", "17385530062")  # Affiliate ID từ biến môi trường
new_affiliate_id = "17305270177"  # Affiliate ID mới

# Kết nối với tài khoản Telegram
client = TelegramClient('user', api_id, api_hash)

# Biến đếm số lượng tin nhắn chứa affiliate_id cũ
message_count = 0

# Thời gian của lần gửi tin nhắn gần nhất
last_sent_time = 0

def add_https_to_links(text):
    """Thêm https:// trước các liên kết bắt đầu bằng s.shopee.vn"""
    return re.sub(r'\bs\.shopee\.vn', r'https://s.shopee.vn', text)

def convert_to_full_shopee_link(text, affiliate_id):
    """Chuyển đổi link ngắn Shopee thành link đầy đủ với affiliate ID"""
    matches = re.findall(r'https://s\.shopee\.vn/(\S+)', text)
    for match in matches:
        encoded_link = urllib.parse.quote(f"https://s.shopee.vn/{match}", safe="")
        full_link = f"https://shope.ee/an_redir?origin_link={encoded_link}&affiliate_id={affiliate_id}&sub_id=1review"
        text = text.replace(f"https://s.shopee.vn/{match}", full_link)
    return text

@client.on(events.NewMessage(chats=source_group))  # Lắng nghe tin nhắn từ nhóm nguồn
async def forward_message(event):
    global message_count, last_sent_time
    try:
        # Lấy nội dung tin nhắn
        message = event.message

        # Tính thời gian hiện tại
        current_time = asyncio.get_event_loop().time()

        # Kiểm tra nếu chưa đủ 10 giây kể từ lần gửi cuối
        if current_time - last_sent_time < 10:
            await asyncio.sleep(10 - (current_time - last_sent_time))

        # Xử lý nội dung tin nhắn
        if message.text:
            modified_text = add_https_to_links(message.text)  # Thêm https:// vào link
            affiliate_to_use = affiliate_id

            # Đếm số lượng tin nhắn có affiliate_id cũ
            message_count += 1

            if message_count == 3:
                affiliate_to_use = new_affiliate_id
                message_count = 0  # Reset bộ đếm

            modified_text = convert_to_full_shopee_link(modified_text, affiliate_to_use)

            # Gửi tin nhắn đã chỉnh sửa
            await client.send_message(destination_group, modified_text)
            last_sent_time = asyncio.get_event_loop().time()  # Cập nhật thời gian gửi
            print(f"Đã chuyển tiếp tin nhắn: {modified_text}")
        else:
            print("Tin nhắn không chứa văn bản.")
    except Exception as e:
        print(f"Lỗi khi chuyển tiếp tin nhắn: {e}")

# Bắt đầu lắng nghe
print("Đang lắng nghe tin nhắn...")
client.start()
client.run_until_disconnected()

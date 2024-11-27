import os
import requests
import urllib.parse
from telethon import TelegramClient, events
import re

# Lấy thông tin từ biến môi trường (đảm bảo đã thiết lập đúng API_ID, API_HASH)
api_id = int(os.getenv("API_ID"))  # API_ID từ biến môi trường
api_hash = os.getenv("API_HASH")  # API_HASH từ biến môi trường
source_group = os.getenv("SOURCE_GROUP")  # Nhóm nguồn
destination_group = os.getenv("DESTINATION_GROUP")  # Nhóm đích

# Kết nối với tài khoản Telegram qua Telethon
client = TelegramClient('user_session', api_id, api_hash)

# Hàm chuyển đổi link Shopee
def convert_shopee_link(short_url, affiliate_id="17385530062", sub_id="1review"):
    try:
        # Bước 1: Lấy link cuối cùng sau khi tất cả các chuyển hướng
        response = requests.get(short_url, allow_redirects=True)
        resolved_url = response.url  # Link cuối cùng được duyệt
        
        # Bước 2: Encode link cuối cùng
        encoded_url = urllib.parse.quote(resolved_url, safe="")
        
        # Bước 3: Tạo link đầy đủ
        full_url = (
            f"https://shope.ee/an_redir?"
            f"origin_link={encoded_url}&affiliate_id={affiliate_id}&sub_id={sub_id}"
        )
        return full_url
    except Exception as e:
        return f"Error: {e}"

# Thêm https:// vào các liên kết bắt đầu bằng s.shopee.vn
def add_https_to_links(text):
    """Thêm https:// trước các liên kết bắt đầu bằng s.shopee.vn"""
    return re.sub(r'\bs\.shopee\.vn', r'https://s.shopee.vn', text)

# Lắng nghe tin nhắn từ nhóm nguồn và xử lý liên kết Shopee
@client.on(events.NewMessage(chats=source_group))  # Lắng nghe tin nhắn từ nhóm nguồn
async def forward_message(event):
    try:
        # Lấy nội dung tin nhắn
        message = event.message

        # Nếu tin nhắn chứa link Shopee, chuyển đổi liên kết
        if message.text and "https://s.shopee.vn/" in message.text:
            short_url = message.text.strip()
            full_url = convert_shopee_link(short_url)
            modified_text = f"Link đã chuyển đổi: {full_url}"
        else:
            # Sửa nội dung tin nhắn nếu có liên kết cần chỉnh sửa
            modified_text = add_https_to_links(message.text) if message.text else message.text

        # Gửi tin nhắn đã sửa đến nhóm đích
        await client.send_message(destination_group, modified_text)
        print(f"Đã chuyển tiếp tin nhắn: {modified_text}")
    except Exception as e:
        print(f"Lỗi khi chuyển tiếp tin nhắn: {e}")

# Khởi chạy ứng dụng
if __name__ == "__main__":
    print("Đang lắng nghe tin nhắn...")
    client.start()  # Kết nối với tài khoản Telegram
    client.run_until_disconnected()  # Chạy và lắng nghe tin nhắn đến

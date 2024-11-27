import os
from telethon.sync import TelegramClient, events
import re
import requests
import urllib.parse

# Lấy thông tin từ biến môi trường
api_id = int(os.getenv("API_ID"))  # API_ID từ biến môi trường
api_hash = os.getenv("API_HASH")  # API_HASH từ biến môi trường
source_group = os.getenv("SOURCE_GROUP")  # Nhóm nguồn
destination_group = os.getenv("DESTINATION_GROUP")  # Nhóm đích

# Kết nối với tài khoản Telegram
client = TelegramClient('user', api_id, api_hash)

# Hàm chuyển đổi link Shopee
def convert_shopee_link(short_url, affiliate_id="17385530062", sub_id="1review"):
    try:
        # Bước 1: Lấy link cuối cùng duyệt được
        response = requests.get(short_url, allow_redirects=True)
        resolved_url = response.url
        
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

# Hàm để thêm https:// trước các liên kết Shopee
def add_https_to_links(text):
    """Thêm https:// trước các liên kết bắt đầu bằng s.shopee.vn và chuyển đổi link Shopee ngắn"""
    text = re.sub(r'\bs\.shopee\.vn', r'https://s.shopee.vn', text)
    
    # Tìm tất cả các link Shopee ngắn và chuyển đổi chúng
    links = re.findall(r'https://s\.shopee\.vn/\S+', text)
    for link in links:
        try:
            full_link = convert_shopee_link(link)
            text = text.replace(link, full_link)
        except Exception as e:
            print(f"Lỗi khi chuyển đổi link: {e}")
    
    return text

@client.on(events.NewMessage(chats=source_group))  # Lắng nghe tin nhắn từ nhóm nguồn
async def forward_message(event):
    try:
        # Lấy nội dung tin nhắn
        message = event.message

        # Sửa nội dung tin nhắn nếu có liên kết cần chỉnh sửa
        if message.text:
            modified_text = add_https_to_links(message.text)
        else:
            modified_text = message.text

        # Gửi tin nhắn đã chỉnh sửa đến nhóm đích
        await client.send_message(destination_group, modified_text)
        print(f"Đã chuyển tiếp tin nhắn: {modified_text}")
    except Exception as e:
        print(f"Lỗi khi chuyển tiếp tin nhắn: {e}")

# Bắt đầu lắng nghe
print("Đang lắng nghe tin nhắn...")
client.start()
client.run_until_disconnected()

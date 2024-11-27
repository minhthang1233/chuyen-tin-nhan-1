import os
from telethon.sync import TelegramClient, events
import re
import urllib.parse

# Lấy thông tin từ biến môi trường
api_id = int(os.getenv("API_ID"))  # API_ID từ biến môi trường
api_hash = os.getenv("API_HASH")  # API_HASH từ biến môi trường
source_group = os.getenv("SOURCE_GROUP")  # Nhóm nguồn
destination_group = os.getenv("DESTINATION_GROUP")  # Nhóm đích

# Kết nối với tài khoản Telegram
client = TelegramClient('user', api_id, api_hash)

def convert_shopee_link(short_url, affiliate_id="17385530062", sub_id="1review"):
    """Chuyển đổi link ngắn Shopee thành link đầy đủ với affiliate ID."""
    try:
        # Lấy link cuối cùng duyệt được
        response = requests.get(short_url, allow_redirects=True)
        resolved_url = response.url
        
        # Encode link cuối cùng
        encoded_url = urllib.parse.quote(resolved_url, safe="")
        
        # Tạo link đầy đủ
        full_url = (
            f"https://shope.ee/an_redir?"
            f"origin_link={encoded_url}&affiliate_id={affiliate_id}&sub_id={sub_id}"
        )
        return full_url
    except Exception as e:
        print(f"Error converting link: {e}")
        return short_url  # Trả về link ban đầu nếu xảy ra lỗi

def process_message_text(text):
    """Xử lý nội dung tin nhắn, thay thế các link ngắn Shopee bằng link đầy đủ."""
    # Tìm tất cả các liên kết Shopee ngắn
    links = re.findall(r"https://s\.shopee\.vn/\S+", text)
    for link in links:
        # Chuyển đổi từng link ngắn thành link đầy đủ
        converted_link = convert_shopee_link(link)
        # Thay thế link ngắn bằng link đầy đủ trong nội dung tin nhắn
        text = text.replace(link, converted_link)
    return text

@client.on(events.NewMessage(chats=source_group))  # Lắng nghe tin nhắn từ nhóm nguồn
async def forward_message(event):
    try:
        # Lấy nội dung tin nhắn
        message = event.message

        if message.text:
            # Xử lý nội dung tin nhắn, thay thế các link Shopee
            modified_text = process_message_text(message.text)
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

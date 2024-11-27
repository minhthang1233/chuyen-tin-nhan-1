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

def add_https_to_links(text):
    """Thêm https:// trước các liên kết bắt đầu bằng s.shopee.vn"""
    return re.sub(r'\bs\.shopee\.vn', r'https://s.shopee.vn', text)

def convert_to_full_shopee_link(text, affiliate_id):
    """Chuyển đổi link ngắn Shopee thành link đầy đủ với affiliate ID"""
    # Tìm các link Shopee ngắn trong tin nhắn
    matches = re.findall(r'https://s.shopee.vn/(\S+)', text)
    full_links = []
    for match in matches:
        # Tạo link đầy đủ Shopee từ link ngắn
        full_link = f"https://shope.ee/an_redir?origin_link={urllib.parse.quote(f'https://s.shopee.vn/{match}')}&affiliate_id={affiliate_id}&sub_id=1review"
        # Lưu trữ các liên kết đầy đủ vào danh sách
        full_links.append(full_link)
        
        # Thay thế liên kết ngắn bằng link đầy đủ
        text = text.replace(f"https://s.shopee.vn/{match}", full_link)
    
    # Trả về text đã thay đổi và danh sách các liên kết đầy đủ
    return text, full_links

@client.on(events.NewMessage(chats=source_group))  # Lắng nghe tin nhắn từ nhóm nguồn
async def forward_message(event):
    try:
        # Lấy nội dung tin nhắn
        message = event.message

        # Sửa nội dung tin nhắn: thêm https:// trước liên kết và chuyển đổi thành link đầy đủ
        if message.text:
            modified_text = add_https_to_links(message.text)  # Thêm https:// vào link
            modified_text, full_links = convert_to_full_shopee_link(modified_text, affiliate_id)  # Chuyển đổi link thành đầy đủ

            # Nếu có các link đầy đủ, chỉ sử dụng link cuối cùng trong danh sách làm origin_link
            if full_links:
                final_link = full_links[-1]
                # Tránh thêm origin_link trùng lặp
                base_url = final_link.split('?')[0]  # Chỉ lấy phần trước dấu ?
                final_full_link = f"{base_url}?origin_link={urllib.parse.quote(base_url)}&affiliate_id={affiliate_id}&sub_id=1review"
                
                # Cập nhật lại modified_text
                modified_text = modified_text.replace(full_links[-1], final_full_link)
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

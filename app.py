import os
from telethon.sync import TelegramClient, events

# Lấy thông tin từ biến môi trường
api_id = int(os.getenv("API_ID"))  # API_ID từ biến môi trường
api_hash = os.getenv("API_HASH")  # API_HASH từ biến môi trường
source_group = os.getenv("SOURCE_GROUP")  # Nhóm nguồn
destination_group = os.getenv("DESTINATION_GROUP")  # Nhóm đích

# Kết nối với tài khoản Telegram
client = TelegramClient('user', api_id, api_hash)

@client.on(events.NewMessage(chats=source_group))  # Lắng nghe tin nhắn từ nhóm nguồn
async def forward_message(event):
    try:
        # Lấy nội dung tin nhắn
        message = event.message

        # Chuyển tiếp tin nhắn đến nhóm đích
        await client.send_message(destination_group, message)
        print(f"Đã chuyển tiếp tin nhắn: {message.text}")
    except Exception as e:
        print(f"Lỗi khi chuyển tiếp tin nhắn: {e}")

# Bắt đầu lắng nghe
print("Đang lắng nghe tin nhắn...")
client.start()
client.run_until_disconnected()

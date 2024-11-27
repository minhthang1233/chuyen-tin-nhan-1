import os
from telethon.sync import TelegramClient, events

# Lấy thông tin từ biến môi trường
api_id = int(os.getenv("API_ID"))  # Lấy API_ID từ biến môi trường
api_hash = os.getenv("API_HASH")  # Lấy API_HASH từ biến môi trường
source_group = os.getenv("SOURCE_GROUP")  # Nhóm nguồn
destination_group = os.getenv("DESTINATION_GROUP")  # Nhóm đích

# Kết nối với tài khoản người dùng
client = TelegramClient('user', api_id, api_hash)

@client.on(events.NewMessage(chats=source_group))  # Lắng nghe tin nhắn mới từ nhóm nguồn
async def forward_message(event):
    try:
        # Lấy nội dung tin nhắn
        message = event.message
        # Forward tin nhắn đến nhóm đích
        await client.send_message(destination_group, message)
        print(f"Forwarded message: {message.text}")
    except Exception as e:
        print(f"Error forwarding message: {e}")

print("Listening for new messages...")
client.start()
client.run_until_disconnected()

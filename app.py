from telethon.sync import TelegramClient, events
import os

# Lấy thông tin từ biến môi trường
api_id = int(os.getenv("API_ID"))
api_hash = os.getenv("API_HASH")
source_group = os.getenv("SOURCE_GROUP")  # @username hoặc ID nhóm nguồn
destination_group = os.getenv("DESTINATION_GROUP")  # @username hoặc ID nhóm đích

# Kết nối Telegram Client
client = TelegramClient('user', api_id, api_hash)

@client.on(events.NewMessage(chats=source_group))
async def forward_message(event):
    try:
        # Lấy nội dung tin nhắn
        message = event.message
        # Chuyển tiếp tin nhắn đến nhóm đích
        await client.send_message(destination_group, message)
        print(f"Đã chuyển tiếp tin nhắn: {message.text}")
    except Exception as e:
        print(f"Lỗi khi chuyển tiếp tin nhắn: {e}")

print("Đang lắng nghe tin nhắn mới...")
client.start()
client.run_until_disconnected()

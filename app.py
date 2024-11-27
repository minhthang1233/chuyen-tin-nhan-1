
from telethon import TelegramClient, events
import os
from datetime import datetime

# Tải API ID và API HASH từ biến môi trường
api_id = int(os.environ['API_ID'])
api_hash = os.environ['API_HASH']

# Tải các nhóm nguồn và nhóm đích từ biến môi trường
group_a_sources = os.environ['GROUP_A_SOURCE'].split(",")  # Nhóm nguồn cho nhóm A
group_b_sources = os.environ['GROUP_B_SOURCE'].split(",")  # Nhóm nguồn cho nhóm B
group_a_destination = os.environ['GROUP_A_DESTINATION']    # Nhóm đích cho nhóm A
group_b_destination = os.environ['GROUP_B_DESTINATION']    # Nhóm đích cho nhóm B

# Khởi tạo client với session người dùng
client = TelegramClient('user.session', api_id, api_hash)

# Xử lý tin nhắn từ nhóm A và chỉ chuyển tiếp vào mốc thời gian đã chỉ định
@client.on(events.NewMessage(chats=group_a_sources))
async def handler_group_a(event):
    # Kiểm tra thời gian hiện tại của tin nhắn
    message_time = datetime.now()
    # Chỉ chuyển tiếp nếu giây nằm trong khoảng 1-10, 20-30, hoặc 40-50
    if (1 <= message_time.second <= 10) or (20 <= message_time.second <= 30) or (40 <= message_time.second <= 50):
        message = event.message
        await client.send_message(group_a_destination, message)
    else:
        print(f"Tin nhắn từ nhóm A bỏ qua vì giây không nằm trong các khoảng yêu cầu: {message_time}")

# Xử lý tin nhắn từ nhóm B và chuyển tiếp ngay khi có tin nhắn mới
@client.on(events.NewMessage(chats=group_b_sources))
async def handler_group_b(event):
    message = event.message
    await client.send_message(group_b_destination, message)

async def main():
    await client.start()
    print("Bot đang chạy, đợi tin nhắn từ các nhóm nguồn...")
    await client.run_until_disconnected()

client.loop.run_until_complete(main())

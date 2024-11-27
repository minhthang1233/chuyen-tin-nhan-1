import os
import requests
import urllib.parse
from telegram import Update
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext
from telethon.sync import TelegramClient, events
import re

# Lấy thông tin từ biến môi trường (đảm bảo đã thiết lập đúng API_ID, API_HASH)
api_id = int(os.getenv("API_ID"))  # API_ID từ biến môi trường
api_hash = os.getenv("API_HASH")  # API_HASH từ biến môi trường
source_group = os.getenv("SOURCE_GROUP")  # Nhóm nguồn
destination_group = os.getenv("DESTINATION_GROUP")  # Nhóm đích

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

# Hàm xử lý tin nhắn chứa link trong Telegram
def handle_message(update: Update, context: CallbackContext):
    text = update.message.text
    if "https://s.shopee.vn/" in text:
        try:
            # Tách link trong tin nhắn
            short_url = text.strip()
            full_url = convert_shopee_link(short_url)
            update.message.reply_text(f"Link đã chuyển đổi: {full_url}")
        except Exception as e:
            update.message.reply_text(f"Đã xảy ra lỗi: {e}")
    else:
        update.message.reply_text("Vui lòng gửi link ngắn Shopee bắt đầu bằng 'https://s.shopee.vn/'.")

# Thêm https:// vào các liên kết bắt đầu bằng s.shopee.vn
def add_https_to_links(text):
    """Thêm https:// trước các liên kết bắt đầu bằng s.shopee.vn"""
    return re.sub(r'\bs\.shopee\.vn', r'https://s.shopee.vn', text)

# Kết nối với Telegram Client (sử dụng Telethon)
client = TelegramClient('user', api_id, api_hash)

# Lắng nghe tin nhắn từ nhóm nguồn và gửi tin nhắn đã sửa đến nhóm đích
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

# Hàm khởi chạy bot Telegram
def main():
    # Thay TOKEN bằng token của bot Telegram của bạn
    TOKEN = "YOUR_BOT_TOKEN"
    updater = Updater(TOKEN, use_context=True)

    dispatcher = updater.dispatcher

    # Thêm handler cho tin nhắn văn bản
    dispatcher.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_message))

    # Khởi chạy bot
    updater.start_polling()
    print("Bot đang chạy...")
    updater.idle()

# Bắt đầu chạy Telethon client và bot Telegram
if __name__ == "__main__":
    main()
    client.start()
    client.run_until_disconnected()

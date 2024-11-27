from telegram import Update
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext
import requests

# Hàm chuyển đổi link Shopee
def convert_shopee_link(short_url, affiliate_id="17385530062", sub_id="1review"):
    try:
        # Bước 1: Lấy link cuối cùng duyệt được
        response = requests.get(short_url, allow_redirects=True)
        resolved_url = response.url  # Link cuối cùng duyệt được

        # Bước 2: Tạo link đầy đủ không mã hóa link gốc
        full_url = (
            f"https://shope.ee/an_redir?"
            f"origin_link={resolved_url}&affiliate_id={affiliate_id}&sub_id={sub_id}"
        )
        return full_url
    except Exception as e:
        return f"Error: {e}"

# Hàm xử lý tin nhắn chứa link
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

# Hàm khởi chạy bot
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

if __name__ == "__main__":
    main()

# Bắt đầu từ image Python chính thức
FROM python:3.10-slim

# Cập nhật và cài đặt các thư viện hệ thống cần thiết
RUN apt-get update && apt-get install -y --no-install-recommends gcc && rm -rf /var/lib/apt/lists/*

# Thiết lập thư mục làm việc
WORKDIR /app

# Sao chép tất cả các file vào container
COPY . .

# Cài đặt các phụ thuộc trong requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Chạy ứng dụng Python của bạn
CMD ["python", "app.py"]  # Thay thế app.py bằng tên file chính của bạn

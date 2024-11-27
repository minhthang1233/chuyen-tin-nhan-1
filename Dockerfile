# Sử dụng Python làm image cơ sở
FROM python:3.10-slim

# Cài đặt các gói cần thiết
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Đặt thư mục làm việc
WORKDIR /app

# Sao chép mã nguồn vào container
COPY . .

# Cài đặt thư viện Python từ requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Chạy ứng dụng
CMD ["python", "main.py"]

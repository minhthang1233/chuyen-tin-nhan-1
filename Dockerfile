# Sử dụng Python base image
FROM python:3.9-slim

# Cài đặt các thư viện cần thiết
WORKDIR /app
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ mã nguồn vào thư mục làm việc
COPY . /app/

# Mở cổng mà ứng dụng Flask sử dụng
EXPOSE 8080

# Chạy ứng dụng
CMD ["python", "app.py"]

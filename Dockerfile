# Chọn Python 3.9 làm base image
FROM python:3.9-slim

# Cập nhật thư viện và cài đặt phụ thuộc
WORKDIR /app
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ mã nguồn vào thư mục làm việc trong container
COPY . /app/

# Lệnh để chạy ứng dụng
CMD ["python", "app.py"]

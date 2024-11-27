# Sử dụng image Python chính thức
FROM python:3.9-slim

# Cài đặt thư viện yêu cầu
WORKDIR /app
COPY requirements.txt /app/

RUN pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ mã nguồn vào thư mục làm việc trong container
COPY . /app/

# Chạy ứng dụng khi container bắt đầu
CMD ["python", "app.py"]

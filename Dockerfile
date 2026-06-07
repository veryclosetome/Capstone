# Gunakan image Python ringan sebagai base image
FROM python:3.10-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    TF_ENABLE_ONEDNN_OPTS=0

# Instal Node.js (diperlukan untuk mem-build Vite)
RUN apt-get update && apt-get install -y \
    curl \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Tentukan direktori kerja di dalam container
WORKDIR /app

# Salin dependencies terlebih dahulu untuk caching layer Docker
COPY requirements.txt .

# Install Python dependencies
# Gunakan --no-cache-dir untuk mengurangi ukuran image
RUN pip install --no-cache-dir -r requirements.txt

# Salin seluruh file proyek
COPY . .

# Build Frontend Vite
WORKDIR /app/frontend-vite
RUN npm install
RUN npm run build

# Kembali ke root direktori
WORKDIR /app

# Ekspos port yang akan digunakan FastAPI
EXPOSE 8000

# Perintah untuk menjalankan aplikasi
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]

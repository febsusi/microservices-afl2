# 1076012614908 Microservice Development: All About Docker Desktop

Aplikasi web autentikasi (Register, Login, dan Dashboard Interaktif) berbasis Python Flask + PostgreSQL dengan arsitektur Microservice, Docker Volume, Docker Network, Docker Compose, dan Nginx Load Balancer.

## Fitur Aplikasi
- **Register (`/register`)**: Form registrasi dengan validasi panjang username, konfirmasi password, dan password hashing.
- **Login (`/login`)**: Autentikasi user ke database PostgreSQL dengan session management.
- **Dashboard (`/dashboard`)**: Menampilkan sapaan username yang login, User ID, total user terdaftar, waktu server, daftar user di PostgreSQL, serta badge **Container ID** real-time untuk membuktikan Load Balancer.

## Cara Menjalankan
1. Jalankan perintah berikut di terminal pada folder proyek:
   ```bash
   docker-compose up --build -d
   ```
2. Buka browser dan akses: `http://localhost:8080`

from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flasgger import Swagger

# Inisialisasi ekstensi tanpa mengikat langsung ke instance app (pola Application Factory)
jwt = JWTManager()
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "60 per hour"],
    storage_uri="memory://"
)

# [Pertemuan 13] Instance Flasgger OpenAPI Engine. template berisi urutan & deskripsi tag per modul.
swagger = Swagger(template={
    "tags": [
        {"name": "Autentikasi", "description": "Register, login (JWT), profil, panel admin, audit login (MongoDB)"},
        {"name": "MySQL - Produk", "description": "CRUD tabel products (MySQL)"},
        {"name": "MySQL - Pagination & Transaksi", "description": "Pagination, pencarian, dan transaksi atomik kategori + produk"},
        {"name": "MongoDB - Log Aktivitas", "description": "CRUD koleksi activity_logs (MongoDB)"},
        {"name": "Produk In-Memory (Layered)", "description": "Arsitektur route - service - repository"},
        {"name": "Demo Validasi & Error", "description": "Demo validasi Marshmallow dan Global Error Handler"},
        {"name": "Catalog Products", "description": "Katalog contoh dari modul 13 (GET publik, POST/DELETE admin)"},
    ]
})

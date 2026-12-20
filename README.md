# Tugas Pertemuan 13 — Dokumentasi Interaktif OpenAPI 3.0 (Flasgger + Swagger UI + Bearer JWT)

Mata Kuliah: Dasar Pemrograman Backend (KK112105) — STIKOM PGRI Banyuwangi
Nama / NIM / Kelas: **[isi nama, NIM, dan kelas]**

Lanjutan Tugas Terstruktur 7 (JWT & RBAC) dan Pertemuan 12 (CORS). Pada tugas ini seluruh endpoint proyek
semester didokumentasikan dengan standar **OpenAPI 3.0.2** dan dapat diuji langsung dari peramban lewat **Swagger UI**.

## Yang dikerjakan

1. **Integrasi Swagger UI & OpenAPI 3.0.2** — Flasgger dipasang pada Application Factory. Portal ada di `/apidocs/`, spesifikasi mentah di `/apispec_1.json`.
2. **Dokumentasi seluruh endpoint (26 operasi)** — modul Autentikasi, MySQL (CRUD + pagination/search + transaksi), MongoDB (log), produk in-memory, dan demo validasi. Spesifikasi ditulis sebagai **berkas YAML eksternal** di `app/docs/` dan dipasang dengan `@swag_from`; modul katalog contoh dari modul 13 memakai `@swag_from({...})` langsung.
3. **Bearer Auth** — skema `BearerAuth` (`http`, `bearer`, `JWT`) aktif; tombol **Authorize** dan ikon gembok muncul pada endpoint berproteksi.
4. **Komponen bersama (`$ref`)** — 15 skema data dan 7 respons galat (400/401/403/404/422/429/500) didefinisikan sekali di `app/config.py` lalu dirujuk dari semua berkas YAML.
5. **Pengujian otomatis** — `uji_swagger.py` memeriksa kelengkapan dokumentasi dan mencocokkan kode respons nyata dengan yang tertulis di dokumentasi.

## Struktur proyek

```
backend-modul13-app/
├── app/
│   ├── __init__.py          # factory: swagger.init_app, loader galat JWT, logging, limiter dikecualikan untuk /apidocs
│   ├── config.py            # [UPDATE] SWAGGER: OpenAPI 3.0.2, BearerAuth, components.schemas & components.responses
│   ├── extensions.py        # [UPDATE] Swagger(template=...) berisi urutan dan deskripsi tag
│   ├── docs/                # [BARU] 23 berkas YAML OpenAPI (satu per operasi)
│   │   ├── auth_*.yml       #   Autentikasi
│   │   ├── db_products_*.yml    # MySQL CRUD
│   │   ├── adv_products_*.yml   # pagination/search + transaksi
│   │   ├── logs_*.yml           # MongoDB
│   │   ├── mem_products_*.yml, val_*.yml
│   ├── routes/              # [UPDATE] tiap fungsi diberi @swag_from('../docs/<berkas>.yml')
│   │   └── swagger_doc_routes.py   # katalog contoh modul 13 (@swag_from berbentuk dict)
│   └── ...                  # models, schemas, services, utils (tidak berubah)
├── uji_swagger.py           # [UPDATE] 64 skenario: portal, spesifikasi, kelengkapan, kode respons
├── uji_keamanan.py, cek_koneksi.py, run.py, requirements.txt, .env.example
└── docs/
    ├── hasil_uji_swagger.md # dibuat otomatis oleh uji_swagger.py
    └── screenshots/         # bukti tangkapan layar (lihat tabel di bawah)
```

## Cara menjalankan

```bash
python -m venv venv
source venv/Scripts/activate      # Git Bash (PowerShell: venv\Scripts\activate)
pip install -r requirements.txt
cp .env.example .env              # isi SECRET_KEY, JWT_SECRET_KEY (>= 32 karakter), DATABASE_URL, MONGO_URI
python cek_koneksi.py
python run.py                     # http://127.0.0.1:5000
```

Buka **http://127.0.0.1:5000/apidocs/** untuk Swagger UI dan **http://127.0.0.1:5000/apispec_1.json** untuk spesifikasi mentah.

## Daftar endpoint terdokumentasi

| Tag | Method dan URI | Akses |
|---|---|---|
| Autentikasi | `POST /api/v1/auth/register`, `POST /api/v1/auth/login` | Publik (5/menit) |
| Autentikasi | `GET /api/v1/auth/profile` | user, admin |
| Autentikasi | `GET, POST /api/v1/auth/admin-only`, `GET /api/v1/auth/audit-logs` | admin |
| MySQL - Produk | `GET /api/v1/db/products`, `GET /api/v1/db/products/{product_id}` | user, admin |
| MySQL - Produk | `POST /api/v1/db/products`, `PUT` dan `DELETE /api/v1/db/products/{product_id}` | admin |
| MySQL - Pagination & Transaksi | `GET /api/v1/advanced/products?page&per_page&search` | user, admin |
| MySQL - Pagination & Transaksi | `POST /api/v1/advanced/products/transaction-demo` | admin |
| MongoDB - Log Aktivitas | `GET /api/v1/logs`, `GET /api/v1/logs/{log_id}` | user, admin |
| MongoDB - Log Aktivitas | `POST /api/v1/logs`, `PUT` dan `DELETE /api/v1/logs/{log_id}` | admin |
| Produk In-Memory (Layered) | `GET /api/v1/products`, `GET /api/v1/products/{product_id}`, `POST /api/v1/products` | user/admin, POST admin |
| Demo Validasi & Error | `POST /api/v1/auth-val/register`, `GET /api/v1/auth-val/trigger-500-demo` | admin, user/admin |
| Catalog Products | `GET /api/v1/catalog/products` (publik), `POST`, `DELETE /api/v1/catalog/products/{product_id}` | publik / admin |

## Cara menguji lewat Swagger UI (Try it out)

1. Buka `/apidocs/`. Pada `POST /api/v1/auth/register` pilih contoh **admin** di dropdown *Examples*, klik **Try it out** lalu **Execute** (201).
2. Pada `POST /api/v1/auth/login` pilih contoh **admin**, **Execute**, salin nilai `access_token`.
3. Klik **Authorize**, tempel token (tanpa kata `Bearer`), klik **Authorize** lalu **Close**. Gembok pada endpoint berubah menjadi tertutup.
4. Jalankan endpoint berproteksi, misalnya `POST /api/v1/db/products` (201), `GET /api/v1/advanced/products` (200), `POST /api/v1/logs` (201).
5. Uji penolakan: **Logout** di modal Authorize lalu jalankan endpoint yang sama, hasilnya 401.

Pengujian otomatis (server aktif di terminal lain): `python uji_swagger.py` → hasil di `docs/hasil_uji_swagger.md`.
Skrip memakai 4 register dan 4 login (batas 5 per menit), jadi tunggu 1 menit sebelum mengulang.
Opsional: `pip install openapi-spec-validator` menambah 1 skenario validasi resmi OpenAPI (total 65).

## Bukti pengujian (tangkapan layar)

Simpan gambar di `docs/screenshots/` dengan nama berikut.

| No | Bukti | Berkas |
|---|---|---|
| 1 | Halaman Swagger UI: judul, versi 1.0.0, badge OAS3, daftar semua tag | ![1](docs/screenshots/01-swagger-daftar-tag.png) |
| 2 | Spesifikasi mentah `/apispec_1.json` (`"openapi": "3.0.2"`) | ![2](docs/screenshots/02-apispec-json.png) |
| 3 | Modal Authorize berisi token | ![3](docs/screenshots/03-modal-authorize.png) |
| 4 | Register admin: Execute 201 | ![4](docs/screenshots/04-register-201.png) |
| 5 | Login admin: Execute 200 dan `access_token` | ![5](docs/screenshots/05-login-200.png) |
| 6 | POST `/db/products` tanpa Authorize: 401 | ![6](docs/screenshots/06-db-post-401.png) |
| 7 | POST `/db/products` setelah Authorize: 201 | ![7](docs/screenshots/07-db-post-201.png) |
| 8 | GET `/advanced/products?search=` pagination: 200 | ![8](docs/screenshots/08-advanced-get-200.png) |
| 9 | POST `/logs` (MongoDB): 201 | ![9](docs/screenshots/09-logs-post-201.png) |
| 10 | DELETE `/db/products/{id}`: 200 | ![10](docs/screenshots/10-db-delete-200.png) |
| 11 | Token user ke endpoint admin: 403 | ![11](docs/screenshots/11-user-403.png) |
| 12 | `python uji_swagger.py` seluruhnya LULUS | ![12](docs/screenshots/12-uji-swagger.png) |

## Catatan teknis

- Mode OpenAPI 3.0 aktif lewat `'openapi': '3.0.2'` dan `'uiversion': 3` pada `app.config['SWAGGER']`. Tanpa itu Flasgger memakai Swagger 2.0 dan `requestBody` tidak dikenali.
- Rate limiter (`60 per hour` per route) dikecualikan untuk blueprint Flasgger agar Swagger UI tidak terkena 429 saat sering dimuat ulang.
- `persistAuthorization` aktif, sehingga token tetap tersimpan setelah halaman di-refresh.
- Pesan galat JWT (401) memakai format JSON seragam yang sama dengan Pertemuan 11.

## Repositori

GitHub: **[tempel link repositori di sini]**

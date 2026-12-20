# Hasil Pengujian Swagger UI / OpenAPI 3.0 (Pertemuan 13)

| Kode | Skenario | Harapan | Hasil | Status | Cuplikan |
|---|---|---|---|---|---|
| S1a | Portal Swagger UI /apidocs/ | 200 + halaman Swagger UI | 200 | LULUS | `` |
| S1b | Spesifikasi /apispec_1.json | 200, openapi 3.0.2 | 200, openapi=3.0.2 | LULUS | `` |
| S1c | Judul dan versi API | STIKOM Backend Modular REST API, 1.0.0 | STIKOM Backend Modular REST API, 1.0.0 | LULUS | `` |
| S1d | Skema BearerAuth (http, bearer, JWT) | type=http, scheme=bearer, bearerFormat=JWT | http, bearer, JWT | LULUS | `` |
| S1e | Endpoint terdokumentasi di tag 'Catalog Products' | GET, POST, DELETE | ['GET', 'POST'] + ['DELETE'] | LULUS | `` |
| S1f | Gembok pada POST dan DELETE, GET publik | security hanya di POST dan DELETE | get=False, post=True, delete=True | LULUS | `` |
| S2a | GET ?category=Monitor | 200, total 1 | 200, total=1 | LULUS | `{"data": [{"category": "Monitor", "id": 1, "name": "Monitor 4K UHD 27 Inch", "price": 4500000}]...` |
| S2b | Filter tidak peka huruf besar/kecil (?category=monitor) | 200, total 1 | 200, total=1 | LULUS | `` |
| S2c | GET tanpa filter (publik, tanpa token) | 200, minimal 2 produk | 200, total=2 | LULUS | `` |
| S3 | POST tanpa token (belum klik Authorize) | 401 | 401 | LULUS | `{"code": 401, "message": "Token otorisasi diperlukan: Missing Authorization Header", "status": ...` |
| S4a | POST dengan token admin | 201 + data baru | 201, id=3 | LULUS | `{"data": {"category": "Penyimpanan", "id": 3, "name": "SSD NVMe Gen4 1TB", "price": 1350000.0},...` |
| S4b | POST dengan token user biasa | 403 | 403 | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| S4c | POST payload tidak lengkap | 400 | 400 | LULUS | `{"message": "Field name, category, dan price wajib diisi", "status": "fail"}` |
| S4d | POST harga bukan angka | 400 (bukan 500) | 400 | LULUS | `{"message": "Field price harus berupa angka", "status": "fail"}` |
| S4e | Produk baru muncul di GET | id baru ada di daftar | ada | LULUS | `` |
| S5a | DELETE tanpa token | 401 | 401 | LULUS | `` |
| S5b | DELETE dengan token user biasa | 403 | 403 | LULUS | `` |
| S5c | DELETE dengan token admin | 200 | 200 | LULUS | `{"message": "Produk ID 3 berhasil dihapus", "status": "success"}` |
| S5d | DELETE ulang id yang sama | 404 | 404 | LULUS | `{"message": "Produk tidak ditemukan", "status": "fail"}` |
| S5e | ID produk unik setelah ada yang dihapus | tidak ada ID ganda | ids=[2, 3, 4] | LULUS | `` |
| S6a | Seluruh 23 endpoint modul Auth, MySQL, MongoDB muncul di spesifikasi | tidak ada yang hilang | lengkap | LULUS | `` |
| S6b | Setiap endpoint berada di tag modulnya | tag sesuai modul | sesuai | LULUS | `` |
| S6c | Gembok (security) hanya pada endpoint berproteksi | register dan login tanpa gembok, lainnya bergembok | sesuai | LULUS | `` |
| S6d | Setiap endpoint punya summary dan responses | lengkap | lengkap | LULUS | `` |
| S6e | Komponen bersama ($ref): skema dan respons galat | schemas >= 10, responses >= 6 | schemas=15, responses=7 | LULUS | `` |
| S7a | POST /auth/register duplikat | 409 (tercantum di dokumentasi) | 409, terdokumentasi=ya | LULUS | `{"message": "Username atau email sudah terdaftar", "status": "fail"}` |
| S7b | POST /auth/register password pendek | 422 (tercantum di dokumentasi) | 422, terdokumentasi=ya | LULUS | `{"code": 422, "errors": {"password": ["Password minimal harus 8 karakter."]}, "message": "Valid...` |
| S7c | POST /auth/login password salah | 401 (tercantum di dokumentasi) | 401, terdokumentasi=ya | LULUS | `{"code": 401, "message": "Kredensial username atau password salah", "status": "fail"}` |
| S7d | POST /auth/login tanpa password | 422 (tercantum di dokumentasi) | 422, terdokumentasi=ya | LULUS | `{"code": 422, "errors": {"password": ["Field password wajib diisi."]}, "message": "Validasi dat...` |
| S7e | GET /auth/profile token user | 200 (tercantum di dokumentasi) | 200, terdokumentasi=ya | LULUS | `{"data": {"role": "user", "user_id": "14", "username": "usr_3dd37c"}, "status": "success"}` |
| S7f | GET /auth/profile tanpa token | 401 (tercantum di dokumentasi) | 401, terdokumentasi=ya | LULUS | `{"code": 401, "message": "Token otorisasi diperlukan: Missing Authorization Header", "status": ...` |
| S7g | GET /auth/admin-only token user | 403 (tercantum di dokumentasi) | 403, terdokumentasi=ya | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| S7h | POST /auth/admin-only token admin | 200 (tercantum di dokumentasi) | 200, terdokumentasi=ya | LULUS | `{"message": "Selamat datang di Panel Kontrol Administrator", "status": "success"}` |
| S7i | GET /auth/audit-logs token admin | 200 (tercantum di dokumentasi) | 200, terdokumentasi=ya | LULUS | `{"data": [{"_id": "6b280e22913874ef3fda895f", "event": "LOGIN_FAILED", "ip": "127.0.0.1", "reas...` |
| S7j | POST /db/products token admin | 201 (tercantum di dokumentasi) | 201, terdokumentasi=ya | LULUS | `{"data": {"id": 9, "name": "Kopi Susu 3dd37c", "price": 15000.0, "stock": 20}, "message": "Prod...` |
| S7k | POST /db/products data tidak valid | 422 (tercantum di dokumentasi) | 422, terdokumentasi=ya | LULUS | `{"code": 422, "errors": {"name": ["Nama produk tidak boleh hanya berisi angka."], "price": ["Ha...` |
| S7l | GET /db/products token user | 200 (tercantum di dokumentasi) | 200, terdokumentasi=ya | LULUS | `{"data": [{"id": 4, "name": "Kopi Susu", "price": 15000.0, "stock": 0}, {"id": 7, "name": "Kopi...` |
| S7m | GET /db/products/{id} | 200 (tercantum di dokumentasi) | 200, terdokumentasi=ya | LULUS | `{"data": {"id": 9, "name": "Kopi Susu 3dd37c", "price": 15000.0, "stock": 20}, "status": "succe...` |
| S7n | GET /db/products/{id} tidak ada | 404 (tercantum di dokumentasi) | 404, terdokumentasi=ya | LULUS | `{"message": "Produk tidak ditemukan", "status": "fail"}` |
| S7o | PUT /db/products/{id} token admin | 200 (tercantum di dokumentasi) | 200, terdokumentasi=ya | LULUS | `{"data": {"id": 9, "name": "Kopi Susu 3dd37c", "price": 17500.0, "stock": 20}, "message": "Prod...` |
| S7p | PUT /db/products/{id} body kosong | 422 (tercantum di dokumentasi) | 422, terdokumentasi=ya | LULUS | `{"code": 422, "errors": {"_schema": ["Kirim minimal salah satu field: name, price, atau stock."...` |
| S7q | PUT /db/products/{id} token user | 403 (tercantum di dokumentasi) | 403, terdokumentasi=ya | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| S7r | DELETE /db/products/{id} token admin | 200 (tercantum di dokumentasi) | 200, terdokumentasi=ya | LULUS | `{"message": "Produk berhasil dihapus dari DB", "status": "success"}` |
| S7s | DELETE /db/products/{id} ulang | 404 (tercantum di dokumentasi) | 404, terdokumentasi=ya | LULUS | `{"message": "Produk tidak ditemukan", "status": "fail"}` |
| S7t | POST /advanced/products/transaction-demo | 201 (tercantum di dokumentasi) | 201, terdokumentasi=ya | LULUS | `{"data": {"category": "Minuman", "id": 13, "name": "Teh Botol 3dd37c", "price": 5000.0}, "messa...` |
| S7u | POST transaksi data tidak valid | 422 (tercantum di dokumentasi) | 422, terdokumentasi=ya | LULUS | `{"code": 422, "errors": {"category_name": ["Nama kategori harus 3 hingga 100 karakter."], "pric...` |
| S7v | GET /advanced/products?page&per_page&search | 200 (tercantum di dokumentasi) | 200, terdokumentasi=ya | LULUS | `{"data": [{"category": "Minuman", "id": 13, "name": "Teh Botol 3dd37c", "price": 5000.0}], "pag...` |
| S7w | Pagination dan pencarian bekerja | per_page=2 dihormati dan hasil memuat kata kunci | 1 item, total=1 | LULUS | `` |
| S7x | POST /logs token admin | 201 (tercantum di dokumentasi) | 201, terdokumentasi=ya | LULUS | `{"data": {"_id": "6b280e25913874ef3fda8960", "action": "UJI_SWAGGER", "metadata": {"sumber": "u...` |
| S7y | POST /logs action huruf kecil | 422 (tercantum di dokumentasi) | 422, terdokumentasi=ya | LULUS | `{"code": 422, "errors": {"action": ["Action harus huruf besar, angka, atau underscore (contoh: ...` |
| S7z | GET /logs token user | 200 (tercantum di dokumentasi) | 200, terdokumentasi=ya | LULUS | `{"data": [{"_id": "6b280e25913874ef3fda8960", "action": "UJI_SWAGGER", "metadata": {"sumber": "...` |
| S7aa | GET /logs/{id} | 200 (tercantum di dokumentasi) | 200, terdokumentasi=ya | LULUS | `{"data": {"_id": "6b280e25913874ef3fda8960", "action": "UJI_SWAGGER", "metadata": {"sumber": "u...` |
| S7ab | GET /logs/{id} format salah | 400 (tercantum di dokumentasi) | 400, terdokumentasi=ya | LULUS | `{"code": 400, "message": "Format ObjectId tidak valid (harus 24 karakter hex)", "status": "fail"}` |
| S7ac | GET /logs/{id} tidak ada | 404 (tercantum di dokumentasi) | 404, terdokumentasi=ya | LULUS | `{"message": "Dokumen log tidak ditemukan", "status": "fail"}` |
| S7ad | PUT /logs/{id} | 200 (tercantum di dokumentasi) | 200, terdokumentasi=ya | LULUS | `{"message": "Dokumen log berhasil diperbarui", "status": "success"}` |
| S7ae | DELETE /logs/{id} | 200 (tercantum di dokumentasi) | 200, terdokumentasi=ya | LULUS | `{"message": "Dokumen log berhasil dihapus", "status": "success"}` |
| S7af | DELETE /logs/{id} ulang | 404 (tercantum di dokumentasi) | 404, terdokumentasi=ya | LULUS | `{"message": "Dokumen log tidak ditemukan", "status": "fail"}` |
| S7ag | POST /logs token user | 403 (tercantum di dokumentasi) | 403, terdokumentasi=ya | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| S7ah | GET /products (in-memory) | 200 (tercantum di dokumentasi) | 200, terdokumentasi=ya | LULUS | `{"data": [{"id": 1, "name": "Laptop Pro", "price": 15000000}, {"id": 2, "name": "Mechanical Key...` |
| S7ai | GET /products/{id} tidak ada | 404 (tercantum di dokumentasi) | 404, terdokumentasi=ya | LULUS | `{"error": "Produk tidak ditemukan"}` |
| S7aj | POST /products tanpa field wajib | 400 (tercantum di dokumentasi) | 400, terdokumentasi=ya | LULUS | `{"error": "Nama dan harga wajib diisi"}` |
| S7ak | POST /auth-val/register data valid | 201 (tercantum di dokumentasi) | 201, terdokumentasi=ya | LULUS | `{"data": {"email": "budi@stikom.ac.id", "role": "user", "username": "budi_santoso"}, "message":...` |
| S7al | POST /auth-val/register data tidak valid | 422 (tercantum di dokumentasi) | 422, terdokumentasi=ya | LULUS | `{"errors": {"email": ["Field email wajib diisi."], "password": ["Missing data for required fiel...` |
| S7am | GET /auth-val/trigger-500-demo | 500 (tercantum di dokumentasi) | 500, terdokumentasi=ya | LULUS | `{"code": 500, "message": "Terjadi kesalahan internal pada server. Silakan hubungi administrator...` |

TOTAL: 64/64 skenario lulus  (server: http://127.0.0.1:5000)

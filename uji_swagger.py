"""Pengujian dokumentasi OpenAPI 3.0 / Swagger UI (Pertemuan 13) terhadap server yang SEDANG BERJALAN.

Cara pakai (server aktif di terminal lain, jalankan dari folder proyek):
    python uji_swagger.py                       # default http://127.0.0.1:5000
Skrip membuat akun admin dan user uji bernama acak, sehingga aman diulang.
Catatan: register dan login dibatasi 5 per menit; skrip memakai 4 register + 4 login, jadi tunggu 1 menit
sebelum menjalankannya lagi (atau sebelum menjalankan uji_keamanan.py).
Hasil disimpan di docs/hasil_uji_swagger.md.
"""
import json
import os
import secrets
import sys
import urllib.error
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000").rstrip("/")
SUFFIX = secrets.token_hex(3)
ADMIN, USER = f"adm_{SUFFIX}", f"usr_{SUFFIX}"
CAT = "/api/v1/catalog/products"


def kirim(method, path, body=None, token=None):
    data = None if body is None else (body.encode() if isinstance(body, str) else json.dumps(body).encode())
    req = urllib.request.Request(BASE + path, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()
    except urllib.error.URLError as e:
        print(f"\n[GAGAL] Tidak bisa terhubung ke {BASE}: {e.reason}")
        print("        Pastikan server berjalan (python run.py) di terminal lain.")
        sys.exit(1)


hasil = []


def catat(kode, nama, harapan, dapat, ok, ket=""):
    hasil.append((kode, nama, harapan, dapat, bool(ok), ket))


def ringkas(teks):
    try:
        s = json.dumps(json.loads(teks), ensure_ascii=False)
    except ValueError:
        s = teks.strip().replace("\n", " ")
    return (s[:95] + "...") if len(s) > 98 else s


# ---------- 1. Portal dan spesifikasi ----------
st, tx = kirim("GET", "/apidocs/")
catat("S1a", "Portal Swagger UI /apidocs/", "200 + halaman Swagger UI", str(st), st == 200 and "swagger-ui" in tx.lower())

st, tx = kirim("GET", "/apispec_1.json")
spec = json.loads(tx) if st == 200 else {}
catat("S1b", "Spesifikasi /apispec_1.json", "200, openapi 3.0.2", f"{st}, openapi={spec.get('openapi')}",
      st == 200 and spec.get("openapi") == "3.0.2")
catat("S1c", "Judul dan versi API", "STIKOM Backend Modular REST API, 1.0.0",
      f"{spec.get('info', {}).get('title')}, {spec.get('info', {}).get('version')}",
      spec.get("info", {}).get("version") == "1.0.0" and "STIKOM" in spec.get("info", {}).get("title", ""))
scheme = spec.get("components", {}).get("securitySchemes", {}).get("BearerAuth", {})
catat("S1d", "Skema BearerAuth (http, bearer, JWT)", "type=http, scheme=bearer, bearerFormat=JWT",
      f"{scheme.get('type')}, {scheme.get('scheme')}, {scheme.get('bearerFormat')}",
      (scheme.get("type"), scheme.get("scheme"), scheme.get("bearerFormat")) == ("http", "bearer", "JWT"))
paths = spec.get("paths", {})
ops = paths.get(CAT, {})
catat("S1e", "Endpoint terdokumentasi di tag 'Catalog Products'", "GET, POST, DELETE",
      f"{sorted(m.upper() for m in ops)} + {sorted(m.upper() for m in paths.get(CAT + '/{product_id}', {}))}",
      "get" in ops and "post" in ops and "delete" in paths.get(CAT + "/{product_id}", {}) and
      all("Catalog Products" in o.get("tags", []) for o in list(ops.values()) + list(paths.get(CAT + "/{product_id}", {}).values())))
catat("S1f", "Gembok pada POST dan DELETE, GET publik", "security hanya di POST dan DELETE",
      f"get={bool(ops.get('get', {}).get('security'))}, post={bool(ops.get('post', {}).get('security'))}, "
      f"delete={bool(paths.get(CAT + '/{product_id}', {}).get('delete', {}).get('security'))}",
      not ops.get("get", {}).get("security") and bool(ops.get("post", {}).get("security")) and
      bool(paths.get(CAT + "/{product_id}", {}).get("delete", {}).get("security")))

# ---------- 2. GET + query parameter ----------
st, tx = kirim("GET", CAT + "?category=Monitor")
j = json.loads(tx) if st == 200 else {}
catat("S2a", "GET ?category=Monitor", "200, total 1", f"{st}, total={j.get('total')}", st == 200 and j.get("total") == 1, ringkas(tx))
st, tx = kirim("GET", CAT + "?category=monitor")
catat("S2b", "Filter tidak peka huruf besar/kecil (?category=monitor)", "200, total 1", f"{st}, total={json.loads(tx).get('total') if st == 200 else '-'}",
      st == 200 and json.loads(tx).get("total") == 1)
st, tx = kirim("GET", CAT)
catat("S2c", "GET tanpa filter (publik, tanpa token)", "200, minimal 2 produk", f"{st}, total={json.loads(tx).get('total') if st == 200 else '-'}",
      st == 200 and json.loads(tx).get("total", 0) >= 2)

# ---------- 3. POST tanpa Authorize ----------
payload = {"name": "SSD NVMe Gen4 1TB", "category": "Penyimpanan", "price": 1350000}
st, tx = kirim("POST", CAT, payload)
catat("S3", "POST tanpa token (belum klik Authorize)", "401", str(st), st == 401, ringkas(tx))

# ---------- siapkan akun ----------
kirim("POST", "/api/v1/auth/register", {"username": ADMIN, "email": f"{ADMIN}@stikom.ac.id", "password": "Admin123!", "role": "admin"})
kirim("POST", "/api/v1/auth/register", {"username": USER, "email": f"{USER}@stikom.ac.id", "password": "Password123"})
sa, ta = kirim("POST", "/api/v1/auth/login", {"username": ADMIN, "password": "Admin123!"})
su, tu = kirim("POST", "/api/v1/auth/login", {"username": USER, "password": "Password123"})
if sa != 200 or su != 200:
    print("\n[GAGAL] Login akun uji gagal (kode", sa, su, "). Bila 429, tunggu 1 menit lalu ulangi.")
    sys.exit(1)
TA, TU = json.loads(ta)["access_token"], json.loads(tu)["access_token"]

# ---------- 4. POST setelah Authorize ----------
st, tx = kirim("POST", CAT, payload, TA)
j = json.loads(tx) if st == 201 else {}
new_id = (j.get("data") or {}).get("id")
catat("S4a", "POST dengan token admin", "201 + data baru", f"{st}, id={new_id}", st == 201 and new_id is not None, ringkas(tx))
st, tx = kirim("POST", CAT, payload, TU)
catat("S4b", "POST dengan token user biasa", "403", str(st), st == 403, ringkas(tx))
st, tx = kirim("POST", CAT, {"name": "Tanpa harga"}, TA)
catat("S4c", "POST payload tidak lengkap", "400", str(st), st == 400, ringkas(tx))
st, tx = kirim("POST", CAT, {"name": "X", "category": "Y", "price": "mahal"}, TA)
catat("S4d", "POST harga bukan angka", "400 (bukan 500)", str(st), st == 400, ringkas(tx))
st, tx = kirim("GET", CAT)
catat("S4e", "Produk baru muncul di GET", "id baru ada di daftar", "ada" if new_id in [i["id"] for i in json.loads(tx)["data"]] else "tidak ada",
      new_id in [i["id"] for i in json.loads(tx)["data"]])

# ---------- 5. DELETE dengan path parameter ----------
st, tx = kirim("DELETE", f"{CAT}/{new_id}")
catat("S5a", "DELETE tanpa token", "401", str(st), st == 401)
st, tx = kirim("DELETE", f"{CAT}/{new_id}", token=TU)
catat("S5b", "DELETE dengan token user biasa", "403", str(st), st == 403)
st, tx = kirim("DELETE", f"{CAT}/{new_id}", token=TA)
catat("S5c", "DELETE dengan token admin", "200", str(st), st == 200, ringkas(tx))
st, tx = kirim("DELETE", f"{CAT}/{new_id}", token=TA)
catat("S5d", "DELETE ulang id yang sama", "404", str(st), st == 404, ringkas(tx))

# ID tidak boleh ganda setelah ada yang dihapus: hapus id 1 lalu tambah dua produk
kirim("DELETE", f"{CAT}/1", token=TA)
kirim("POST", CAT, {"name": "Produk A", "category": "Uji", "price": 1000}, TA)
kirim("POST", CAT, {"name": "Produk B", "category": "Uji", "price": 2000}, TA)
st, tx = kirim("GET", CAT)
ids = [i["id"] for i in json.loads(tx)["data"]]
catat("S5e", "ID produk unik setelah ada yang dihapus", "tidak ada ID ganda", f"ids={ids}", len(ids) == len(set(ids)))

# ---------- 6. Kelengkapan dokumentasi (Tugas 2) ----------
# Daftar operasi yang WAJIB terdokumentasi: (method, path OpenAPI, tag, perlu gembok)
WAJIB = [
    ("post", "/api/v1/auth/register", "Autentikasi", False), ("post", "/api/v1/auth/login", "Autentikasi", False),
    ("get", "/api/v1/auth/profile", "Autentikasi", True), ("get", "/api/v1/auth/admin-only", "Autentikasi", True),
    ("post", "/api/v1/auth/admin-only", "Autentikasi", True), ("get", "/api/v1/auth/audit-logs", "Autentikasi", True),
    ("get", "/api/v1/db/products", "MySQL - Produk", True), ("get", "/api/v1/db/products/{product_id}", "MySQL - Produk", True),
    ("post", "/api/v1/db/products", "MySQL - Produk", True), ("put", "/api/v1/db/products/{product_id}", "MySQL - Produk", True),
    ("delete", "/api/v1/db/products/{product_id}", "MySQL - Produk", True),
    ("get", "/api/v1/advanced/products", "MySQL - Pagination & Transaksi", True),
    ("post", "/api/v1/advanced/products/transaction-demo", "MySQL - Pagination & Transaksi", True),
    ("get", "/api/v1/logs", "MongoDB - Log Aktivitas", True), ("get", "/api/v1/logs/{log_id}", "MongoDB - Log Aktivitas", True),
    ("post", "/api/v1/logs", "MongoDB - Log Aktivitas", True), ("put", "/api/v1/logs/{log_id}", "MongoDB - Log Aktivitas", True),
    ("delete", "/api/v1/logs/{log_id}", "MongoDB - Log Aktivitas", True),
    ("get", "/api/v1/products", "Produk In-Memory (Layered)", True), ("get", "/api/v1/products/{product_id}", "Produk In-Memory (Layered)", True),
    ("post", "/api/v1/products", "Produk In-Memory (Layered)", True),
    ("post", "/api/v1/auth-val/register", "Demo Validasi & Error", True), ("get", "/api/v1/auth-val/trigger-500-demo", "Demo Validasi & Error", True),
]
hilang, salah_tag, salah_gembok, tanpa_ringkas = [], [], [], []
for m, pth, tag, gembok in WAJIB:
    op = paths.get(pth, {}).get(m)
    if not op:
        hilang.append(f"{m.upper()} {pth}")
        continue
    if tag not in op.get("tags", []): salah_tag.append(f"{m.upper()} {pth}")
    if bool(op.get("security")) != gembok: salah_gembok.append(f"{m.upper()} {pth}")
    if not op.get("summary") or not op.get("responses"): tanpa_ringkas.append(f"{m.upper()} {pth}")
catat("S6a", f"Seluruh {len(WAJIB)} endpoint modul Auth, MySQL, MongoDB muncul di spesifikasi", "tidak ada yang hilang",
      "lengkap" if not hilang else "hilang: " + ", ".join(hilang), not hilang)
catat("S6b", "Setiap endpoint berada di tag modulnya", "tag sesuai modul", "sesuai" if not salah_tag else ", ".join(salah_tag), not salah_tag)
catat("S6c", "Gembok (security) hanya pada endpoint berproteksi", "register dan login tanpa gembok, lainnya bergembok",
      "sesuai" if not salah_gembok else ", ".join(salah_gembok), not salah_gembok)
catat("S6d", "Setiap endpoint punya summary dan responses", "lengkap", "lengkap" if not tanpa_ringkas else ", ".join(tanpa_ringkas), not tanpa_ringkas)
comp = spec.get("components", {})
catat("S6e", "Komponen bersama ($ref): skema dan respons galat", "schemas >= 10, responses >= 6",
      f"schemas={len(comp.get('schemas', {}))}, responses={len(comp.get('responses', {}))}",
      len(comp.get("schemas", {})) >= 10 and len(comp.get("responses", {})) >= 6)
try:
    from openapi_spec_validator import validate  # opsional: pip install openapi-spec-validator
    try:
        validate(spec)
        catat("S6f", "Validasi resmi OpenAPI 3.0 (openapi-spec-validator)", "tanpa galat", "valid", True)
    except Exception as e:  # noqa: BLE001
        catat("S6f", "Validasi resmi OpenAPI 3.0 (openapi-spec-validator)", "tanpa galat", str(e)[:80], False)
except ImportError:
    pass  # pustaka opsional tidak terpasang: skenario dilewati

# ---------- 7. Kode respons nyata sesuai dokumentasi (Tugas 2 dan 3) ----------
def dokumen_kode(method, spec_path):
    return set(paths.get(spec_path, {}).get(method.lower(), {}).get("responses", {}))


def cek(kode, nama, method, spec_path, real_path, harapan, body=None, token=None):
    st, tx = kirim(method, real_path, body, token)
    terdokumentasi = str(harapan) in dokumen_kode(method, spec_path)
    catat(kode, nama, f"{harapan} (tercantum di dokumentasi)", f"{st}, terdokumentasi={'ya' if terdokumentasi else 'TIDAK'}",
          st == harapan and terdokumentasi, ringkas(tx))
    return st, tx


DB, ADV, LOG, MEM, AUTH, VAL = "/api/v1/db/products", "/api/v1/advanced/products", "/api/v1/logs", "/api/v1/products", "/api/v1/auth", "/api/v1/auth-val"
# Autentikasi
cek("S7a", "POST /auth/register duplikat", "post", AUTH + "/register", AUTH + "/register", 409,
    {"username": ADMIN, "email": f"{ADMIN}@stikom.ac.id", "password": "Admin123!"})
cek("S7b", "POST /auth/register password pendek", "post", AUTH + "/register", AUTH + "/register", 422,
    {"username": "abcd_" + SUFFIX, "email": f"x{SUFFIX}@stikom.ac.id", "password": "123"})
cek("S7c", "POST /auth/login password salah", "post", AUTH + "/login", AUTH + "/login", 401, {"username": ADMIN, "password": "salah"})
cek("S7d", "POST /auth/login tanpa password", "post", AUTH + "/login", AUTH + "/login", 422, {"username": ADMIN})
cek("S7e", "GET /auth/profile token user", "get", AUTH + "/profile", AUTH + "/profile", 200, token=TU)
cek("S7f", "GET /auth/profile tanpa token", "get", AUTH + "/profile", AUTH + "/profile", 401)
cek("S7g", "GET /auth/admin-only token user", "get", AUTH + "/admin-only", AUTH + "/admin-only", 403, token=TU)
cek("S7h", "POST /auth/admin-only token admin", "post", AUTH + "/admin-only", AUTH + "/admin-only", 200, token=TA)
cek("S7i", "GET /auth/audit-logs token admin", "get", AUTH + "/audit-logs", AUTH + "/audit-logs", 200, token=TA)
# MySQL CRUD
st, tx = cek("S7j", "POST /db/products token admin", "post", DB, DB, 201, {"name": "Kopi Susu " + SUFFIX, "price": 15000, "stock": 20}, TA)
pid = (json.loads(tx).get("data") or {}).get("id") if st == 201 else 0
cek("S7k", "POST /db/products data tidak valid", "post", DB, DB, 422, {"name": "12345", "price": -5}, TA)
cek("S7l", "GET /db/products token user", "get", DB, DB, 200, token=TU)
cek("S7m", "GET /db/products/{id}", "get", DB + "/{product_id}", f"{DB}/{pid}", 200, token=TU)
cek("S7n", "GET /db/products/{id} tidak ada", "get", DB + "/{product_id}", f"{DB}/999999", 404, token=TU)
cek("S7o", "PUT /db/products/{id} token admin", "put", DB + "/{product_id}", f"{DB}/{pid}", 200, {"price": 17500}, TA)
cek("S7p", "PUT /db/products/{id} body kosong", "put", DB + "/{product_id}", f"{DB}/{pid}", 422, {}, TA)
cek("S7q", "PUT /db/products/{id} token user", "put", DB + "/{product_id}", f"{DB}/{pid}", 403, {"price": 1}, TU)
cek("S7r", "DELETE /db/products/{id} token admin", "delete", DB + "/{product_id}", f"{DB}/{pid}", 200, token=TA)
cek("S7s", "DELETE /db/products/{id} ulang", "delete", DB + "/{product_id}", f"{DB}/{pid}", 404, token=TA)
# Pagination, pencarian, transaksi
cek("S7t", "POST /advanced/products/transaction-demo", "post", ADV + "/transaction-demo", ADV + "/transaction-demo", 201,
    {"category_name": "Minuman", "product_name": "Teh Botol " + SUFFIX, "price": 5000}, TA)
cek("S7u", "POST transaksi data tidak valid", "post", ADV + "/transaction-demo", ADV + "/transaction-demo", 422, {"category_name": "ab"}, TA)
st, tx = cek("S7v", "GET /advanced/products?page&per_page&search", "get", ADV, ADV + "?page=1&per_page=2&search=teh", 200, token=TU)
j = json.loads(tx) if st == 200 else {}
catat("S7w", "Pagination dan pencarian bekerja", "per_page=2 dihormati dan hasil memuat kata kunci",
      f"{len(j.get('data', []))} item, total={j.get('pagination', {}).get('total_items')}",
      0 < len(j.get("data", [])) <= 2 and all("teh" in i["name"].lower() for i in j.get("data", [])))
# MongoDB
st, tx = cek("S7x", "POST /logs token admin", "post", LOG, LOG, 201, {"user_id": "ADM-01", "action": "UJI_SWAGGER", "metadata": {"sumber": "uji_swagger"}}, TA)
lid = (json.loads(tx).get("data") or {}).get("_id") if st == 201 else "0" * 24
cek("S7y", "POST /logs action huruf kecil", "post", LOG, LOG, 422, {"user_id": "ADM-01", "action": "huruf_kecil"}, TA)
cek("S7z", "GET /logs token user", "get", LOG, LOG, 200, token=TU)
cek("S7aa", "GET /logs/{id}", "get", LOG + "/{log_id}", f"{LOG}/{lid}", 200, token=TU)
cek("S7ab", "GET /logs/{id} format salah", "get", LOG + "/{log_id}", LOG + "/bukan-objectid", 400, token=TU)
cek("S7ac", "GET /logs/{id} tidak ada", "get", LOG + "/{log_id}", LOG + "/" + "0" * 24, 404, token=TU)
cek("S7ad", "PUT /logs/{id}", "put", LOG + "/{log_id}", f"{LOG}/{lid}", 200, {"action": "UJI_SWAGGER_UPDATE"}, TA)
cek("S7ae", "DELETE /logs/{id}", "delete", LOG + "/{log_id}", f"{LOG}/{lid}", 200, token=TA)
cek("S7af", "DELETE /logs/{id} ulang", "delete", LOG + "/{log_id}", f"{LOG}/{lid}", 404, token=TA)
cek("S7ag", "POST /logs token user", "post", LOG, LOG, 403, {"user_id": "U", "action": "UJI_SWAGGER"}, TU)
# In-memory dan demo validasi
cek("S7ah", "GET /products (in-memory)", "get", MEM, MEM, 200, token=TU)
cek("S7ai", "GET /products/{id} tidak ada", "get", MEM + "/{product_id}", MEM + "/999", 404, token=TU)
cek("S7aj", "POST /products tanpa field wajib", "post", MEM, MEM, 400, {"name": "Tanpa harga"}, TA)
cek("S7ak", "POST /auth-val/register data valid", "post", VAL + "/register", VAL + "/register", 201,
    {"username": "budi_santoso", "email": "budi@stikom.ac.id", "password": "Password123"}, TA)
cek("S7al", "POST /auth-val/register data tidak valid", "post", VAL + "/register", VAL + "/register", 422, {"username": "a"}, TA)
cek("S7am", "GET /auth-val/trigger-500-demo", "get", VAL + "/trigger-500-demo", VAL + "/trigger-500-demo", 500, token=TU)

# ---------- laporan ----------
baris = ["| Kode | Skenario | Harapan | Hasil | Status | Cuplikan |", "|---|---|---|---|---|---|"]
for kode, nama, harapan, dapat, ok, ket in hasil:
    baris.append(f"| {kode} | {nama} | {harapan} | {str(dapat).replace('|', '/')} | {'LULUS' if ok else 'GAGAL'} | `{str(ket).replace('|', '/')}` |")
lulus = sum(1 for h in hasil if h[4])
ringkasan = f"\nTOTAL: {lulus}/{len(hasil)} skenario lulus  (server: {BASE})"
print("\n".join(baris) + ringkasan)
os.makedirs("docs", exist_ok=True)
with open(os.path.join("docs", "hasil_uji_swagger.md"), "w", encoding="utf-8") as f:
    f.write("# Hasil Pengujian Swagger UI / OpenAPI 3.0 (Pertemuan 13)\n\n" + "\n".join(baris) + "\n" + ringkasan + "\n")
print("\nTersimpan di docs/hasil_uji_swagger.md")
sys.exit(0 if lulus == len(hasil) else 1)

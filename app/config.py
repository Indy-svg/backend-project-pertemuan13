import os
from datetime import timedelta
from dotenv import load_dotenv

# Muat variabel dari berkas .env ke environment runtime sebelum kelas Config dibaca
load_dotenv()


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=2)

    if not SECRET_KEY or not JWT_SECRET_KEY:
        raise RuntimeError(
            "FATAL SECURITY ERROR: SECRET_KEY dan JWT_SECRET_KEY wajib diatur di berkas .env!"
        )

    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MONGO_URI = os.getenv('MONGO_URI')
    MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'db_backend_logs')

    # Parsing aman daftar origin CORS (mengabaikan string kosong)
    raw_origins = os.getenv('ALLOWED_ORIGINS', '')
    ALLOWED_ORIGINS = [
        origin.strip() for origin in raw_origins.split(',') if origin.strip()
    ]

    # Konfigurasi Flasgger Swagger UI dengan Standar OpenAPI 3.0.2 (Pertemuan 13)
    SWAGGER = {
        "title": "STIKOM Backend Modular REST API",
        "uiversion": 3,
        "openapi": "3.0.2",
        "specs_route": "/apidocs/",
        "ui_params": {
            "persistAuthorization": True,   # token tidak hilang saat halaman di-refresh
            "docExpansion": "list",
            "tagsSorter": "alpha",
        },
        "info": {
            "title": "STIKOM Backend Modular REST API",
            "version": "1.0.0",
            "description": (
                "Dokumentasi interaktif OpenAPI 3.0 untuk integrasi MySQL, NoSQL MongoDB, "
                "Marshmallow, dan JWT RBAC.\n\n"
                "**Cara menguji endpoint berproteksi:** (1) panggil `POST /api/v1/auth/login`, "
                "(2) salin nilai `access_token`, (3) klik **Authorize**, tempel token, "
                "(4) jalankan **Try it out**. Semua operasi tulis (POST/PUT/DELETE) memerlukan role `admin`."
            )
        },
        "servers": [
            {"url": "http://127.0.0.1:5000", "description": "Server pengembangan lokal"}
        ],
        "components": {
            "securitySchemes": {
                "BearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT",
                    "description": "Masukkan token JWT dari endpoint /api/v1/auth/login (cukup tempel token tanpa kata Bearer)."
                }
            },
            # ---- Skema data yang dipakai bersama oleh banyak endpoint ($ref) ----
            "schemas": {
                "ErrorResponse": {
                    "type": "object",
                    "properties": {
                        "status": {"type": "string", "example": "fail"},
                        "code": {"type": "integer", "example": 400},
                        "message": {"type": "string", "example": "Pesan galat"}
                    }
                },
                "ValidationErrorResponse": {
                    "type": "object",
                    "properties": {
                        "status": {"type": "string", "example": "fail"},
                        "code": {"type": "integer", "example": 422},
                        "message": {"type": "string", "example": "Validasi data input gagal"},
                        "errors": {
                            "type": "object",
                            "additionalProperties": {"type": "array", "items": {"type": "string"}},
                            "example": {"price": ["Field price wajib diisi."]}
                        }
                    }
                },
                "User": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer", "example": 3},
                        "username": {"type": "string", "example": "mhs_stikom"},
                        "email": {"type": "string", "format": "email", "example": "mhs@stikom.ac.id"},
                        "role": {"type": "string", "enum": ["user", "admin"], "example": "user"}
                    }
                },
                "RegisterRequest": {
                    "type": "object",
                    "required": ["username", "email", "password"],
                    "properties": {
                        "username": {"type": "string", "minLength": 4, "maxLength": 30,
                                     "pattern": "^[a-zA-Z0-9_]+$", "example": "mhs_stikom"},
                        "email": {"type": "string", "format": "email", "example": "mhs@stikom.ac.id"},
                        "password": {"type": "string", "format": "password", "minLength": 8,
                                     "writeOnly": True, "example": "Password123"},
                        "age": {"type": "integer", "minimum": 17, "maximum": 100, "example": 20},
                        "role": {"type": "string", "enum": ["user", "admin"], "default": "user"}
                    }
                },
                "LoginRequest": {
                    "type": "object",
                    "required": ["username", "password"],
                    "properties": {
                        "username": {"type": "string", "example": "admin_bwi"},
                        "password": {"type": "string", "format": "password", "writeOnly": True, "example": "Admin123!"}
                    }
                },
                "Product": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer", "example": 1},
                        "name": {"type": "string", "example": "Kopi Susu"},
                        "price": {"type": "number", "example": 15000},
                        "stock": {"type": "integer", "example": 20}
                    }
                },
                "ProductCreate": {
                    "type": "object",
                    "required": ["name", "price"],
                    "properties": {
                        "name": {"type": "string", "minLength": 3, "maxLength": 100, "example": "Kopi Susu"},
                        "price": {"type": "number", "minimum": 1, "maximum": 1000000000, "example": 15000},
                        "stock": {"type": "integer", "minimum": 0, "maximum": 1000000, "default": 0, "example": 20}
                    }
                },
                "ProductUpdate": {
                    "type": "object",
                    "minProperties": 1,
                    "properties": {
                        "name": {"type": "string", "minLength": 3, "maxLength": 100},
                        "price": {"type": "number", "minimum": 1, "maximum": 1000000000},
                        "stock": {"type": "integer", "minimum": 0, "maximum": 1000000}
                    }
                },
                "ProductItem": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer", "example": 1},
                        "name": {"type": "string", "example": "Laptop Asus"},
                        "price": {"type": "number", "example": 15000000},
                        "category": {"type": "string", "example": "Elektronik"}
                    }
                },
                "Pagination": {
                    "type": "object",
                    "properties": {
                        "current_page": {"type": "integer", "example": 1},
                        "per_page": {"type": "integer", "example": 5},
                        "total_pages": {"type": "integer", "example": 2},
                        "total_items": {"type": "integer", "example": 8}
                    }
                },
                "TransactionRequest": {
                    "type": "object",
                    "required": ["category_name", "product_name", "price"],
                    "properties": {
                        "category_name": {"type": "string", "minLength": 3, "maxLength": 100, "example": "Minuman"},
                        "product_name": {"type": "string", "minLength": 3, "maxLength": 100, "example": "Teh Botol"},
                        "price": {"type": "number", "minimum": 1, "maximum": 1000000000, "example": 5000}
                    }
                },
                "LogCreate": {
                    "type": "object",
                    "required": ["user_id", "action"],
                    "properties": {
                        "user_id": {"type": "string", "maxLength": 50, "example": "ADM-01"},
                        "action": {"type": "string", "minLength": 3, "maxLength": 50,
                                   "pattern": "^[A-Z][A-Z0-9_]*$", "example": "UJI_SWAGGER"},
                        "metadata": {"type": "object", "additionalProperties": True, "example": {"sumber": "swagger-ui"}}
                    }
                },
                "LogUpdate": {
                    "type": "object",
                    "minProperties": 1,
                    "properties": {
                        "action": {"type": "string", "minLength": 3, "maxLength": 50,
                                   "pattern": "^[A-Z][A-Z0-9_]*$", "example": "UJI_SWAGGER_UPDATE"},
                        "metadata": {"type": "object", "additionalProperties": True}
                    }
                },
                "LogDocument": {
                    "type": "object",
                    "properties": {
                        "_id": {"type": "string", "example": "6b0b1068232fee97a08fbf05"},
                        "user_id": {"type": "string", "example": "ADM-01"},
                        "action": {"type": "string", "example": "UJI_SWAGGER"},
                        "metadata": {"type": "object", "additionalProperties": True},
                        "timestamp": {"type": "string", "format": "date-time"},
                        "updated_at": {"type": "string", "format": "date-time"}
                    }
                },
                "AuditLog": {
                    "type": "object",
                    "properties": {
                        "_id": {"type": "string"},
                        "timestamp": {"type": "string", "format": "date-time"},
                        "event": {"type": "string", "example": "LOGIN_SUCCESS"},
                        "success": {"type": "boolean", "example": True},
                        "username": {"type": "string", "example": "admin_bwi"},
                        "user_id": {"type": "integer", "nullable": True, "example": 4},
                        "role": {"type": "string", "nullable": True, "example": "admin"},
                        "reason": {"type": "string", "nullable": True},
                        "ip": {"type": "string", "example": "127.0.0.1"},
                        "user_agent": {"type": "string"}
                    }
                }
            },
            # ---- Respons galat yang dipakai ulang ($ref) ----
            "responses": {
                "BadRequest": {
                    "description": "JSON cacat, Content-Type salah, atau format parameter tidak valid",
                    "content": {"application/json": {
                        "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                        "example": {"status": "fail", "code": 400,
                                    "message": "Sintaksis JSON pada request body rusak atau kosong"}}}
                },
                "Unauthorized": {
                    "description": "Token JWT tidak dikirim, rusak, atau kedaluwarsa",
                    "content": {"application/json": {
                        "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                        "example": {"status": "fail", "code": 401,
                                    "message": "Token otorisasi diperlukan: Missing Authorization Header"}}}
                },
                "Forbidden": {
                    "description": "Token valid, tetapi role tidak memiliki hak akses (bukan admin)",
                    "content": {"application/json": {
                        "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                        "example": {"status": "fail", "code": 403,
                                    "message": "Akses ditolak: Memerlukan hak akses ['admin']"}}}
                },
                "NotFound": {
                    "description": "Data dengan ID tersebut tidak ditemukan",
                    "content": {"application/json": {
                        "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                        "example": {"status": "fail", "message": "Data tidak ditemukan"}}}
                },
                "ValidationFailed": {
                    "description": "JSON valid, tetapi isinya melanggar skema Marshmallow (rincian per field)",
                    "content": {"application/json": {
                        "schema": {"$ref": "#/components/schemas/ValidationErrorResponse"}}}
                },
                "TooManyRequests": {
                    "description": "Batas laju terlampaui (5 permintaan per menit per IP)",
                    "content": {"application/json": {
                        "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                        "example": {"status": "fail", "code": 429,
                                    "message": "Terlalu banyak permintaan. Silakan coba lagi nanti (5 per 1 minute)."}}}
                },
                "ServerError": {
                    "description": "Galat internal; detail hanya ada di log server",
                    "content": {"application/json": {
                        "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                        "example": {"status": "error", "code": 500,
                                    "message": "Terjadi kesalahan internal pada server. Silakan hubungi administrator."}}}
                }
            }
        }
    }

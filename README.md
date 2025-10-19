# AI Customer Service Chatbot untuk Bengkel

Chatbot AI berbasis Python + Gemini AI dengan kemampuan function calling untuk layanan customer service bengkel. Bot dapat mengecek stok & harga sparepart secara akurat, memberikan rekomendasi produk, dan membuat booking servis.

## 🚀 Fitur Utama

- **Cek Stok & Harga**: Query database SQLite untuk informasi produk real-time
- **Pencarian Produk**: Cari berdasarkan nama, SKU, atau kategori
- **Rekomendasi Produk**: Saran alternatif jika produk tidak tersedia
- **Booking Servis**: Buat janji servis dengan validasi tanggal
- **Interface Modern**: UI chat yang responsif dan user-friendly
- **Session Memory**: Bot mengingat konteks percakapan

## 🏗️ Arsitektur

```
├─ app.py                 # FastAPI server + routing /chat + function-calling
├─ tools.py               # Implementasi fungsi (query SQLite)
├─ db.py                  # Koneksi & helper DB
├─ seed_db.py             # Seed sample data products
├─ schema.sql             # Skema tabel
├─ env.example            # Template ENV (API key & config)
├─ requirements.txt
├─ static/
│   ├─ index.html         # UI Chat sederhana
│   └─ app.js             # Logic frontend (fetch ke /chat)
└─ README.md
```

## 📋 Prerequisites

- Python 3.8 atau lebih baru
- Google AI Studio API Key
- Git (opsional)

## 🛠️ Instalasi & Setup

### 1. Clone Repository

```bash
git clone <repository-url>
cd chatbotbengkelsederhana
```

### 2. Buat Virtual Environment

```bash
# Windows
python -m venv env
env\Scripts\activate

# Linux/MacOS
python -m venv env
source env/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Konfigurasi Environment

```bash
# Copy file environment template
copy env.example .env

# Edit .env dan isi dengan API key Anda
GEMINI_API_KEY=your_gemini_api_key_here
MODEL=gemini-1.5-flash
SYSTEM_TONE=semi-formal-ramah
DB_PATH=./bengkel.db
```

### 5. Setup Database

```bash
# Jalankan script untuk membuat database dan mengisi data contoh
python seed_db.py
```

### 6. Jalankan Aplikasi

```bash
# Development mode
uvicorn app:app --reload

# Production mode
uvicorn app:app --host 0.0.0.0 --port 8000
```

### 7. Akses Aplikasi

Buka browser dan kunjungi: `http://localhost:8000`

## 🗄️ Database Schema

### Tabel Products

```sql
CREATE TABLE products (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  sku TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  price INTEGER NOT NULL,
  stock INTEGER NOT NULL
);
```

### Tabel Bookings

```sql
CREATE TABLE bookings (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  customer_name TEXT NOT NULL,
  phone TEXT NOT NULL,
  vehicle TEXT NOT NULL,
  service_type TEXT NOT NULL,
  preferred_date TEXT NOT NULL,
  note TEXT,
  created_at TEXT NOT NULL
);
```

## 🤖 Function Calling

Bot menggunakan custom function calling dengan Gemini AI untuk:

1. **get_product_by_sku(sku)**: Cari produk berdasarkan SKU
2. **get_product_by_name(name)**: Cari produk berdasarkan nama
3. **search_inventory(query, category)**: Cari inventori berdasarkan kata kunci/kategori
4. **get_price(sku)**: Dapatkan harga dan stok berdasarkan SKU
5. **create_booking(customer_name, phone, vehicle, service_type, preferred_date, note)**: Buat booking servis

## 💬 Contoh Penggunaan

### Cek Stok & Harga

```
User: "Cek stok oli mesin 10W-40"
Bot: [FUNCTION:get_product_by_name(name=oli mesin 10W-40)]
     **Oli Mesin 10W-40 1L**
     SKU: OLI-10W40-1L
     Harga: Rp95,000
     Stok: 24 unit
```

### Booking Servis

```
User: "Saya mau booking ganti oli untuk Avanza 2017"
Bot: [FUNCTION:create_booking(customer_name=John, phone=08123456789, vehicle=Avanza 2017, service_type=Ganti Oli, preferred_date=2025-01-25)]
     Booking berhasil dibuat. Kami akan konfirmasi via WhatsApp.
```

### Pencarian Kategori

```
User: "Tampilkan produk kategori rem"
Bot: [FUNCTION:search_inventory(category=rem)]
     • **Kampas Rem Depan Honda Jazz** (SKU: BRK-PAD-JAZZ)
       Harga: Rp285,000 | Stok: 5 unit

     • **Minyak Rem DOT4 500ml** (SKU: BRK-FLUID-DOT4)
       Harga: Rp55,000 | Stok: 30 unit
```

## 🔧 Konfigurasi

### Environment Variables

- `GEMINI_API_KEY`: API key dari Google AI Studio
- `MODEL`: Model Gemini yang digunakan (default: gemini-1.5-flash)
- `SYSTEM_TONE`: Gaya bahasa bot (default: semi-formal-ramah)
- `DB_PATH`: Path ke database SQLite (default: ./bengkel.db)

### Customization

- Edit `SYSTEM_PROMPT` di `app.py` untuk mengubah perilaku bot
- Tambah fungsi baru di `tools.py` dan daftarkan di `FUNCTION_DEFINITIONS`
- Modifikasi UI di `static/index.html` dan `static/app.js`

## 📊 Data Contoh

Database sudah diisi dengan data contoh:

- 15 produk sparepart (oli, rem, pengapian, filter, aki, ban)
- 2 booking servis contoh
- Kategori: oli, rem, pengapian, filter, aki, ban

## 🚨 Troubleshooting

### Error: "API key not found"

- Pastikan file `.env` sudah dibuat dan berisi `GEMINI_API_KEY`
- Restart aplikasi setelah mengubah `.env`

### Error: "Database not found"

- Jalankan `python seed_db.py` untuk membuat database
- Pastikan file `schema.sql` ada di direktori root

### Error: "Module not found"

- Pastikan virtual environment aktif
- Jalankan `pip install -r requirements.txt`

### Bot tidak merespons dengan benar

- Cek format function call di `SYSTEM_PROMPT`
- Pastikan Gemini API key valid dan memiliki quota

## 🔒 Keamanan

- API key disimpan di file `.env` (jangan commit ke git)
- Input validation untuk booking servis
- SQL injection protection dengan parameterized queries
- Rate limiting bisa ditambahkan untuk production

## 📈 Pengembangan Lanjutan

- [ ] Integrasi WhatsApp API
- [ ] Dashboard admin untuk kelola produk
- [ ] Notifikasi email untuk booking
- [ ] Analytics dan reporting
- [ ] Multi-language support
- [ ] Voice input/output
- [ ] Integration dengan sistem POS

## 📝 License

MIT License - bebas digunakan untuk keperluan komersial dan non-komersial.

## 🤝 Kontribusi

Pull requests dan issues sangat diterima! Untuk perubahan besar, silakan buka issue terlebih dahulu.

## 📞 Support

Jika mengalami masalah atau butuh bantuan:

1. Cek bagian Troubleshooting
2. Buat issue di repository
3. Hubungi developer

---

**Happy Coding! 🚀**

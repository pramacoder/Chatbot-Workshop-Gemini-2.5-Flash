# AI Customer Service Chatbot untuk Bengkel

Chatbot AI berbasis Python + Gemini AI dengan kemampuan function calling untuk layanan customer service bengkel. Bot dapat mengecek stok & harga sparepart secara akurat, memberikan rekomendasi produk, dan membuat booking servis.

## 🚀 Fitur Utama

- **Cek Stok & Harga**: Query database SQLite untuk informasi produk real-time
- **Pencarian Produk**: Cari berdasarkan nama, SKU, atau kategori
- **Rekomendasi Produk**: Saran alternatif jika produk tidak tersedia
- **Booking Servis**: Buat janji servis dengan validasi tanggal
- **Interface Modern**: UI chat yang responsif dan user-friendly
- **Session Memory**: Bot mengingat konteks percakapan

## 📋 Prerequisites

- Python 3.8 atau lebih baru
- Google AI Studio API Key
- Git (opsional)


GEMINI_API_KEY=your_gemini_api_key_here
MODEL=gemini-2.5-flash
SYSTEM_TONE=semi-formal-ramah
DB_PATH=./bengkel.db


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
### Environment Variables

- `GEMINI_API_KEY`: API key dari Google AI Studio
- `MODEL`: Model Gemini yang digunakan (default: gemini-2.5-flash)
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


## 📈 Pengembangan Lanjutan

- [ ] Integrasi WhatsApp API
- [ ] Dashboard admin untuk kelola produk
- [ ] Notifikasi email untuk booking
- [ ] Analytics dan reporting
- [ ] Multi-language support
- [ ] Voice input/output
- [ ] Integration dengan sistem POS


-monk

**KEBUT SEMALAM**

#!/usr/bin/env python3
"""
Test script untuk memverifikasi setup chatbot bengkel
"""

import os
import sys
from dotenv import load_dotenv

def test_imports():
    """Test semua import yang diperlukan"""
    try:
        import fastapi
        import google.generativeai as genai
        import sqlite3
        from pydantic import BaseModel
        print("✅ Semua dependencies berhasil diimport")
        return True
    except ImportError as e:
        print(f"❌ Error import: {e}")
        return False

def test_env_config():
    """Test konfigurasi environment"""
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY tidak ditemukan di .env")
        return False
    
    if api_key == "AIzaSyDLjcbs4kGPj6Qwe85lfnh6h4YOoU-0VFU":
        print("✅ GEMINI_API_KEY ditemukan (menggunakan API key default)")
    else:
        print("✅ GEMINI_API_KEY ditemukan (menggunakan API key custom)")
    
    return True

def test_database():
    """Test koneksi database"""
    try:
        from db import get_conn, init_db
        
        # Test init database
        init_db()
        print("✅ Database schema berhasil dibuat")
        
        # Test koneksi
        with get_conn() as conn:
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            if 'products' in tables and 'bookings' in tables:
                print("✅ Tabel products dan bookings berhasil dibuat")
            else:
                print("❌ Tabel tidak ditemukan")
                return False
        
        return True
    except Exception as e:
        print(f"❌ Error database: {e}")
        return False

def test_tools():
    """Test fungsi tools"""
    try:
        from tools import get_product_by_sku, search_inventory
        
        # Test search (harus ada data dari seed)
        results = search_inventory("oli")
        if results:
            print(f"✅ Tools berfungsi - ditemukan {len(results)} produk oli")
        else:
            print("⚠️  Tools berfungsi tapi belum ada data (jalankan seed_db.py)")
        
        return True
    except Exception as e:
        print(f"❌ Error tools: {e}")
        return False

def test_gemini_connection():
    """Test koneksi ke Gemini AI"""
    try:
        import google.generativeai as genai
        from dotenv import load_dotenv
        
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        
        if not api_key:
            print("❌ GEMINI_API_KEY tidak ditemukan")
            return False
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Test simple generation
        response = model.generate_content("Hello, test connection")
        if response.text:
            print("✅ Koneksi ke Gemini AI berhasil")
            return True
        else:
            print("❌ Gemini AI tidak merespons")
            return False
            
    except Exception as e:
        print(f"❌ Error Gemini AI: {e}")
        return False

def main():
    """Jalankan semua test"""
    print("🧪 Testing Setup Chatbot Bengkel...")
    print("=" * 50)
    
    tests = [
        ("Import Dependencies", test_imports),
        ("Environment Config", test_env_config),
        ("Database Setup", test_database),
        ("Tools Functions", test_tools),
        ("Gemini AI Connection", test_gemini_connection),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} gagal")
    
    print("\n" + "=" * 50)
    print(f"📊 Hasil: {passed}/{total} test berhasil")
    
    if passed == total:
        print("🎉 Semua test berhasil! Aplikasi siap dijalankan.")
        print("\n📝 Langkah selanjutnya:")
        print("1. Jalankan: python seed_db.py (jika belum)")
        print("2. Jalankan: uvicorn app:app --reload")
        print("3. Buka: http://localhost:8000")
    else:
        print("⚠️  Beberapa test gagal. Periksa error di atas.")
        sys.exit(1)

if __name__ == "__main__":
    main()

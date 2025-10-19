import sqlite3
import os
import datetime
from db import init_db, get_conn

DB_PATH = os.getenv("DB_PATH", "./bengkel.db")

def seed_database():
    """Initialize database and seed with sample data"""
    # Initialize database with schema
    init_db()
    
    # Sample products
    products = [
        ("OLI-10W40-1L", "Oli Mesin 10W-40 1L", "oli", 95000, 24),
        ("OLI-5W30-4L", "Oli Mesin Sintetik 5W-30 4L", "oli", 425000, 8),
        ("BRK-PAD-JAZZ", "Kampas Rem Depan Honda Jazz", "rem", 285000, 5),
        ("BRK-FLUID-DOT4", "Minyak Rem DOT4 500ml", "rem", 55000, 30),
        ("SPK-IRIDIUM-NGK", "Busi Iridium NGK", "pengapian", 175000, 12),
        ("FLT-OLI-AVANZA", "Filter Oli Avanza/Xenia", "filter", 45000, 20),
        ("BAT-MF-45B24L", "Aki MF 45B24L 12V", "aki", 950000, 3),
        ("TIRE-185-65R15", "Ban 185/65 R15", "ban", 725000, 10),
        ("OLI-15W40-4L", "Oli Mesin 15W-40 4L", "oli", 180000, 15),
        ("BRK-PAD-CIVIC", "Kampas Rem Depan Honda Civic", "rem", 320000, 7),
        ("SPK-COPPER-NGK", "Busi Copper NGK", "pengapian", 45000, 25),
        ("FLT-OLI-CIVIC", "Filter Oli Honda Civic", "filter", 55000, 18),
        ("BAT-MF-55D23L", "Aki MF 55D23L 12V", "aki", 1200000, 2),
        ("TIRE-195-60R15", "Ban 195/60 R15", "ban", 650000, 8),
        ("AC-FILTER-CIVIC", "Filter AC Honda Civic", "filter", 85000, 12),
    ]

    with get_conn() as conn:
        cur = conn.cursor()
        cur.executemany(
            "INSERT OR IGNORE INTO products(sku,name,category,price,stock) VALUES(?,?,?,?,?)",
            products
        )
        conn.commit()

        # Optional sample booking
        cur.execute("""
        INSERT OR IGNORE INTO bookings(customer_name, phone, vehicle, service_type, preferred_date, note, created_at)
        VALUES(?,?,?,?,?,?,?)
        """, ("Budi Santoso", "08123456789", "Avanza 2017", "Ganti Oli", "2025-01-21", "Mohon slot pagi", datetime.datetime.utcnow().isoformat()))
        
        cur.execute("""
        INSERT OR IGNORE INTO bookings(customer_name, phone, vehicle, service_type, preferred_date, note, created_at)
        VALUES(?,?,?,?,?,?,?)
        """, ("Sari Indah", "08198765432", "Honda Jazz 2019", "Ganti Kampas Rem", "2025-01-22", "Perlu cek kondisi rem", datetime.datetime.utcnow().isoformat()))
        
        conn.commit()

    print(f"Database seeded successfully. Database location: {DB_PATH}")
    print(f"Added {len(products)} products and 2 sample bookings.")

if __name__ == "__main__":
    seed_database()

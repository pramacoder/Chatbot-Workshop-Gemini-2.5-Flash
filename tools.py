from db import get_conn
import datetime

def get_product_by_sku(sku: str):
    """Get product details by SKU"""
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM products WHERE sku = ?", (sku,)).fetchone()
        return dict(row) if row else None

def get_product_by_name(name: str):
    """Search products by name (partial match)"""
    like = f"%{name}%"
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM products WHERE name LIKE ? ORDER BY stock DESC, price ASC LIMIT 10",
            (like,)
        ).fetchall()
        return [dict(r) for r in rows]

def search_inventory(query: str = "", category: str = ""):
    """Search inventory by query and/or category"""
    sql = "SELECT * FROM products WHERE 1=1"
    args = []
    if query:
        sql += " AND (name LIKE ? OR sku LIKE ?)"
        pat = f"%{query}%"
        args += [pat, pat]
    if category:
        sql += " AND category = ?"
        args.append(category)
    sql += " ORDER BY category, name LIMIT 20"
    with get_conn() as conn:
        rows = conn.execute(sql, tuple(args)).fetchall()
        return [dict(r) for r in rows]

def get_price(sku: str):
    """Get price and stock by SKU"""
    item = get_product_by_sku(sku)
    if not item: 
        return None
    return {
        "sku": sku, 
        "name": item["name"], 
        "price": item["price"], 
        "stock": item["stock"]
    }

def create_booking(customer_name: str, phone: str, vehicle: str, service_type: str, preferred_date: str, note: str = ""):
    """Create a service booking"""
    # Validate date format (YYYY-MM-DD)
    try:
        datetime.date.fromisoformat(preferred_date)
    except Exception:
        return {"ok": False, "error": "Format tanggal tidak valid (gunakan YYYY-MM-DD)."}
    
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO bookings(customer_name, phone, vehicle, service_type, preferred_date, note, created_at)
            VALUES(?,?,?,?,?,?, datetime('now'))
        """, (customer_name, phone, vehicle, service_type, preferred_date, note))
        conn.commit()
    
    return {"ok": True, "message": "Booking berhasil dibuat. Kami akan konfirmasi via WhatsApp."}

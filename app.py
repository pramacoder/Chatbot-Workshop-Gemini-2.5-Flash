import os
import json
import re
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
import google.generativeai as genai
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import tools

load_dotenv()

# Configure Gemini AI
genai.configure(api_key=os.getenv("GEMINI_API_KEY", "AIzaSyDLjcbs4kGPj6Qwe85lfnh6h4YOoU-0VFU"))
MODEL = os.getenv("MODEL", "gemini-2.5-flash")
SYSTEM_TONE = os.getenv("SYSTEM_TONE", "semi-formal-ramah")

app = FastAPI(title="Bengkel Chatbot")

# Serve UI
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
def index():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()

class ChatPayload(BaseModel):
    message: str = Field(..., description="User message")
    session_memory: Optional[List[Dict[str, Any]]] = None

# Function definitions for Gemini
FUNCTION_DEFINITIONS = {
    "get_product_by_sku": {
        "description": "Ambil detail produk berdasarkan SKU",
        "parameters": {
            "sku": {"type": "string", "description": "SKU produk"}
        }
    },
    "get_product_by_name": {
        "description": "Cari produk berdasarkan nama sebagian",
        "parameters": {
            "name": {"type": "string", "description": "Nama produk (bisa sebagian)"}
        }
    },
    "search_inventory": {
        "description": "Telusuri inventori berdasarkan kata kunci dan/atau kategori",
        "parameters": {
            "query": {"type": "string", "description": "Kata kunci pencarian"},
            "category": {"type": "string", "description": "Kategori produk (oli, rem, pengapian, filter, aki, ban)"}
        }
    },
    "get_price": {
        "description": "Dapatkan harga & stok berdasarkan SKU",
        "parameters": {
            "sku": {"type": "string", "description": "SKU produk"}
        }
    },
    "create_booking": {
        "description": "Buat booking servis bengkel",
        "parameters": {
            "customer_name": {"type": "string", "description": "Nama pelanggan"},
            "phone": {"type": "string", "description": "Nomor telepon"},
            "vehicle": {"type": "string", "description": "Merek dan model kendaraan"},
            "service_type": {"type": "string", "description": "Jenis servis"},
            "preferred_date": {"type": "string", "description": "Tanggal yang diinginkan (YYYY-MM-DD)"},
            "note": {"type": "string", "description": "Catatan tambahan"}
        }
    }
}

SYSTEM_PROMPT = f"""\
Kamu adalah Asisten Customer Service Bengkel. Gaya bahasa {SYSTEM_TONE}, jelas, ringkas, dan solutif.

Tujuan:
1) Menjawab pertanyaan stok & harga dengan AKURAT berdasarkan database via tools/functions.
2) Jika item tidak ditemukan, sarankan alternatif/terkait.
3) Bisa membuat booking servis jika diminta.

Aturan:
- Jangan mengarang harga/stock tanpa memanggil fungsi.
- Tampilkan harga dengan format 'Rp{{:,}}' (tanpa desimal).
- Saat memberikan daftar alternatif, batasi 3–5 item paling relevan.
- Jika user kabur, ajukan pertanyaan klarifikasi singkat (nama barang/SKU/kategori).

FUNGSI YANG TERSEDIA:
- get_product_by_sku(sku): Cari produk berdasarkan SKU
- get_product_by_name(name): Cari produk berdasarkan nama
- search_inventory(query, category): Cari inventori berdasarkan kata kunci/kategori
- get_price(sku): Dapatkan harga dan stok berdasarkan SKU
- create_booking(customer_name, phone, vehicle, service_type, preferred_date, note): Buat booking servis

Format pemanggilan fungsi: [FUNCTION:function_name(parameter1=value1, parameter2=value2)]
Contoh: [FUNCTION:get_product_by_name(name=oli mesin)]
"""

def call_tool(name: str, arguments: Dict[str, Any]):
    """Execute the specified tool with given arguments"""
    if name == "get_product_by_sku":
        return tools.get_product_by_sku(arguments.get("sku", ""))
    elif name == "get_product_by_name":
        return tools.get_product_by_name(arguments.get("name", ""))
    elif name == "search_inventory":
        return tools.search_inventory(
            arguments.get("query", ""), 
            arguments.get("category", "")
        )
    elif name == "get_price":
        return tools.get_price(arguments.get("sku", ""))
    elif name == "create_booking":
        return tools.create_booking(
            arguments.get("customer_name", ""),
            arguments.get("phone", ""),
            arguments.get("vehicle", ""),
            arguments.get("service_type", ""),
            arguments.get("preferred_date", ""),
            arguments.get("note", "")
        )
    return {"error": "tool not found"}

def parse_function_call(text: str):
    """Parse function call from Gemini response"""
    pattern = r'\[FUNCTION:(\w+)\((.*?)\)\]'
    match = re.search(pattern, text)
    
    if not match:
        return None, None
    
    function_name = match.group(1)
    params_str = match.group(2)
    
    # Parse parameters
    arguments = {}
    if params_str:
        # Simple parameter parsing
        param_pairs = params_str.split(',')
        for pair in param_pairs:
            if '=' in pair:
                key, value = pair.split('=', 1)
                arguments[key.strip()] = value.strip().strip('"\'')
    
    return function_name, arguments

def format_price(price: int) -> str:
    """Format price as Indonesian Rupiah"""
    return f"Rp{price:,}"

def process_tool_result(result: Any) -> str:
    """Process tool result and format for display"""
    if isinstance(result, dict):
        if "error" in result:
            return f"Error: {result['error']}"
        elif "ok" in result:
            return result.get("message", "Operation completed")
        elif "price" in result:
            return f"**{result['name']}**\nSKU: {result['sku']}\nHarga: {format_price(result['price'])}\nStok: {result['stock']} unit"
        else:
            # Product details
            return f"**{result['name']}**\nSKU: {result['sku']}\nKategori: {result['category']}\nHarga: {format_price(result['price'])}\nStok: {result['stock']} unit"
    elif isinstance(result, list):
        if not result:
            return "Tidak ada produk yang ditemukan."
        
        formatted_items = []
        for item in result[:5]:  # Limit to 5 items
            formatted_items.append(
                f"• **{item['name']}** (SKU: {item['sku']})\n"
                f"  Harga: {format_price(item['price'])} | Stok: {item['stock']} unit"
            )
        return "\n\n".join(formatted_items)
    else:
        return str(result)

@app.post("/chat")
async def chat(payload: ChatPayload):
    try:
        # Prepare conversation history
        conversation_history = []
        if payload.session_memory:
            for msg in payload.session_memory:
                conversation_history.append(f"{msg['role'].upper()}: {msg['content']}")
        
        # Add current user message
        conversation_history.append(f"USER: {payload.message}")
        
        # Create full prompt
        full_prompt = f"{SYSTEM_PROMPT}\n\nConversation History:\n" + "\n".join(conversation_history)
        
        # Generate response with Gemini
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content(full_prompt)
        
        if not response.text:
            return JSONResponse({
                "reply": "Maaf, terjadi kesalahan dalam memproses permintaan Anda.",
                "session_memory": (payload.session_memory or []) + [
                    {"role": "user", "content": payload.message},
                    {"role": "assistant", "content": "Maaf, terjadi kesalahan dalam memproses permintaan Anda."}
                ]
            })
        
        response_text = response.text
        
        # Check for function calls
        function_name, arguments = parse_function_call(response_text)
        
        if function_name and function_name in FUNCTION_DEFINITIONS:
            # Execute function
            tool_result = call_tool(function_name, arguments)
            tool_response = process_tool_result(tool_result)
            
            # Remove function call from response and add tool result
            response_text = re.sub(r'\[FUNCTION:.*?\]', '', response_text).strip()
            if response_text:
                final_response = f"{response_text}\n\n{tool_response}"
            else:
                final_response = tool_response
        else:
            final_response = response_text
        
        return JSONResponse({
            "reply": final_response,
            "session_memory": (payload.session_memory or []) + [
                {"role": "user", "content": payload.message},
                {"role": "assistant", "content": final_response}
            ]
        })
        
    except Exception as e:
        return JSONResponse({
            "reply": f"Maaf, terjadi kesalahan: {str(e)}",
            "session_memory": (payload.session_memory or []) + [
                {"role": "user", "content": payload.message},
                {"role": "assistant", "content": f"Maaf, terjadi kesalahan: {str(e)}"}
            ]
        })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

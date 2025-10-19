const chatEl = document.getElementById("chat");
const form = document.getElementById("form");
const input = document.getElementById("input");

let session_memory = [];

function addMsg(role, text, isTyping = false) {
    const wrap = document.createElement("div");
    wrap.className = role === "user" ? "text-right" : "text-left";
    
    const bubble = document.createElement("div");
    bubble.className = (role === "user")
        ? "inline-block bg-blue-600 text-white px-4 py-3 rounded-xl max-w-xs"
        : "inline-block bg-gray-100 text-gray-800 px-4 py-3 rounded-xl max-w-xs";
    
    if (isTyping) {
        bubble.className += " typing-indicator";
        bubble.innerHTML = `
            <div class="flex items-center space-x-2">
                <div class="w-2 h-2 bg-gray-600 rounded-full"></div>
                <span class="font-medium">AI Assistant</span>
            </div>
            <p class="mt-2">Mengetik...</p>
        `;
    } else {
        // Format text with basic markdown-like formatting
        const formattedText = formatMessage(text);
        bubble.innerHTML = formattedText;
    }
    
    wrap.appendChild(bubble);
    chatEl.appendChild(wrap);
    chatEl.scrollTop = chatEl.scrollHeight;
}

function formatMessage(text) {
    // Simple formatting for better readability
    return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>') // Bold
        .replace(/\*(.*?)\*/g, '<em>$1</em>') // Italic
        .replace(/\n/g, '<br>') // Line breaks
        .replace(/• /g, '• '); // Bullet points
}

function sendQuickMessage(message) {
    input.value = message;
    form.dispatchEvent(new Event('submit'));
}

form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text) return;
    
    // Add user message
    addMsg("user", text);
    input.value = "";
    
    // Add typing indicator
    addMsg("assistant", "", true);
    
    try {
        const res = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ 
                message: text, 
                session_memory 
            })
        });
        
        if (!res.ok) {
            throw new Error(`HTTP error! status: ${res.status}`);
        }
        
        const data = await res.json();
        
        // Remove typing indicator
        chatEl.removeChild(chatEl.lastChild);
        
        // Add actual response
        addMsg("assistant", data.reply);
        
        // Update session memory
        session_memory = data.session_memory || [];
        
    } catch (error) {
        console.error('Error:', error);
        
        // Remove typing indicator
        chatEl.removeChild(chatEl.lastChild);
        
        // Add error message
        addMsg("assistant", `Maaf, terjadi kesalahan: ${error.message}`);
        
        // Update session memory with error
        session_memory = (session_memory || []).concat([
            {"role": "user", "content": text},
            {"role": "assistant", "content": `Maaf, terjadi kesalahan: ${error.message}`}
        ]);
    }
});

// Auto-focus input
input.focus();

// Handle Enter key
input.addEventListener("keypress", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        form.dispatchEvent(new Event('submit'));
    }
});

// Auto-resize input
input.addEventListener("input", () => {
    input.style.height = "auto";
    input.style.height = input.scrollHeight + "px";
});

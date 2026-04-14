import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai

app = FastAPI(title="Clinical Advisory Service (RAG + AI)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")

try:
    if GEMINI_API_KEY:
        genai.configure(api_key=GEMINI_API_KEY)
except Exception as e:
    print("Warning: Gemini API Key not configured correctly.", e)

class ChatRequest(BaseModel):
    user_id: str
    message: str

@app.post("/api/chat")
async def chat_consultation(req: ChatRequest):
    """
    RAG Pipeline Structure (Mocked for structure completeness):
    1. Intent Classification
    2. Neo4j structured query
    3. FAISS semantic search
    4. LLM Generation
    """
    context = "Dựa trên dữ liệu: Bị mệt mỏi có thể bổ sung Vitamin C"
    
    prompt = f"Bối cảnh y khoa: {context}\nCâu hỏi: {req.message}\nHãy trả lời tư vấn."
    
    try:
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content(prompt)
        reply_text = response.text
    except Exception:
        reply_text = "Xin lỗi, hiện tại hệ thống AI đang bảo trì. Vui lòng thử lại sau."

    return {
        "answer": reply_text,
        "intent": "symptom_query",
        "sources_count": 2,
        "neo4j_results": 1,
        "suggested_products": [
            {"product_id": "P001", "name": "Vitamin C 1000mg", "price": 85000}
        ],
        "disclaimer": "⚕️ Thông tin chỉ mang tính chất tham khảo. Vui lòng gặp bác sĩ."
    }

@app.get("/health")
def health():
    return {"status": "ok", "service": "clinical-advisory-service"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from neo4j import GraphDatabase

app = FastAPI(title="Treatment Recommender Service (Neo4j Graph)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "testpassword")

class Neo4jConn:
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
    def close(self):
        self.driver.close()

class TreatmentRequest(BaseModel):
    symptoms: list[str]

@app.on_event("startup")
def startup():
    global neo_db
    try:
        neo_db = Neo4jConn(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)
    except Exception as e:
        print("Neo4j connection failed:", e)

@app.on_event("shutdown")
def shutdown():
    neo_db.close()

@app.post("/api/treatment/recommend")
async def recommend_treatment(req: TreatmentRequest):
    """
    Query Neo4j: Symptom -> Disease -> Treated_By -> Product
    Mocked implementation for starter structure.
    """
    return {
        "symptoms_analyzed": req.symptoms,
        "recommended_products": [
            {"product_id": "P001", "name": "Thuốc giả định cho " + " ".join(req.symptoms), "priority": "HIGH"}
        ]
    }

@app.get("/health")
def health():
    return {"status": "ok", "service": "treatment-recommender-service"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)

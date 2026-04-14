import os
from fastapi import FastAPI, Request, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
import httpx

app = FastAPI(title="Healthcare API Gateway (Interface Boundary)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service Routing Maps
ROUTES = {
    "auth": os.environ.get("AUTH_SERVICE_URL", "http://auth-service:8012/api/auth"),
    "patients": os.environ.get("PATIENT_SERVICE_URL", "http://patient-service:8001/api/patients"),
    "pharmacy": os.environ.get("PHARMACY_SERVICE_URL", "http://pharmacy-service:8002/api"),
    "catalog": os.environ.get("CATALOG_SERVICE_URL", "http://medical-catalog-service:8003/api/catalog"),
    "cart": os.environ.get("PRESCRIPTION_SERVICE_URL", "http://prescription-service:8004/api/cart"),
    "orders": os.environ.get("DISPENSING_SERVICE_URL", "http://dispensing-service:8005/api/orders"),
    "reviews": os.environ.get("REVIEW_SERVICE_URL", "http://medical-review-service:8006/api/reviews"),
    "ai/chat": os.environ.get("CLINICAL_ADVISORY_URL", "http://clinical-advisory-service:8013/api/chat"),
    "ai/recommend": os.environ.get("RECOMMENDER_AI_URL", "http://recommender-ai-service:8009/api/recommend"),
    "ai/treatment": os.environ.get("TREATMENT_RECOMMENDER_URL", "http://treatment-recommender-service:8011/api/treatment"),
}

client = httpx.AsyncClient()

@app.on_event("shutdown")
async def shutdown_event():
    await client.aclose()


@app.api_route("/{service_name}/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def gateway(service_name: str, path: str, request: Request):
    """
    Reverse proxy to microservices. 
    Enforces the external boundary before hitting specific Domain contexts.
    """
    if service_name not in ROUTES:
        raise HTTPException(status_code=404, detail="Service not found")

    target_url = f"{ROUTES[service_name]}/{path}"
    if service_name == "pharmacy":
         # Fix up pharmacy routing paths which don't map 1:1 nicely
        if path.startswith("products") or path.startswith("inventory"):
            target_url = f"{ROUTES[service_name]}/{path}"

    body = await request.body()
    headers = dict(request.headers)
    headers.pop("host", None) # Important for HTTPX

    try:
        req = client.build_request(
            method=request.method,
            url=target_url,
            headers=headers,
            content=body,
            params=request.query_params
        )
        response = await client.send(req)
        return Response(content=response.content, status_code=response.status_code, headers=dict(response.headers))
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail=f"Service unavailable: {str(exc)}")


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "api-gateway"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)

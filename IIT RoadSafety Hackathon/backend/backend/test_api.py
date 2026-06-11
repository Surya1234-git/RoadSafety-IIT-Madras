from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "AcciAid API is running!"}

@app.get("/api/coordinator/status")
def status():
    return {"status": "active", "test": "working"}

if __name__ == "__main__":
    import uvicorn
    print("🚀 Test server running on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=9000)
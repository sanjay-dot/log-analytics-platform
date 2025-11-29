from fastapi import FastAPI
from src.api.routes import router

app = FastAPI(
    title="LogSight API",
    description="API for CloudWatch Log Analytics",
    version="1.0.0"
)

app.include_router(router)

@app.get("/")
def root():
    return {"message": "LogSight API is running"}

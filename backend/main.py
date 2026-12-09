import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import (
    analytics, predictions, products, customers, alerts_live, stream
)

app = FastAPI(
    title="E-Commerce Data Analytics & Predictive Engine API",
    description="Production REST API powered by Olist historical data and pattern-driven synthetic streaming.",
    version="3.0.0"
)

# CORS setup for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount core routers
app.include_router(analytics.router)
app.include_router(predictions.router)
app.include_router(products.router)
app.include_router(customers.router)
app.include_router(alerts_live.router)
app.include_router(stream.router)

@app.get("/")
def root():
    return {
        "platform": "E-Commerce Data Analytics & Predictive Engine (Olist + Live Stream)",
        "status": "healthy",
        "docs_url": "/docs",
        "version": "3.0.0"
    }

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)

from fastapi import FastAPI
from backend.api.comparison import router as comparison_router
from backend.api.restaurants import router as restaurant_router

app = FastAPI(title = "Restro Find API")
app.include_router(comparison_router)
app.include_router(restaurant_router)

@app.get("/")
def root():
    return {"message": "Welcome to Restro Find API!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
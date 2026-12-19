from backend.api.swiggy import router as swiggy_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.comparison import router as comparison_router
from backend.api.restaurants import router as restaurant_router
from backend.api.ai import router as ai_router


app = FastAPI(title="RestroFind API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://restro-find.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(comparison_router)
app.include_router(restaurant_router)
app.include_router(ai_router)
app.include_router(swiggy_router)

@app.get("/")
def root():
    return {"message": "Welcome to RestroFind API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}

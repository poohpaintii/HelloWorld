from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import config
from database.db import init_db
from routers import wardrobe, tryon

app = FastAPI(title="MY AI DRESS ROOM API")
app.add_middleware(CORSMiddleware, allow_origins=[config.FRONTEND_ORIGIN],
                   allow_methods=["*"], allow_headers=["*"], expose_headers=["X-Look-Id"])
init_db()
app.include_router(wardrobe.router)
app.include_router(tryon.router)


@app.get("/api/health")
def health():
    return {"ok": True, "tryon_provider": config.TRYON_PROVIDER}

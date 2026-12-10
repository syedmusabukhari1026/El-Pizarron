# Phase 2: Served behind VM1 Nginx reverse proxy via Gunicorn + UvicornWorker
import os
import socket
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from app.database import Base, SessionLocal, engine
from app.routers import auth, network, tactics
from app.schemas import APIResponse

load_dotenv()


@asynccontextmanager
async def lifespan(application: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="El-Pizarron Tactical API", version="1.0.0", lifespan=lifespan)

raw_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
allowed_origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]

app.add_middleware(CORSMiddleware, allow_origins=allowed_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"success": False, "message": "Invalid request payload", "data": exc.errors()})


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"success": False, "message": str(exc.detail), "data": None})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"success": False, "message": "Internal server error", "data": None})


app.include_router(auth.router)
app.include_router(tactics.router)
app.include_router(network.router)


@app.get("/api/v1/health", response_model=APIResponse, tags=["Health"])
def health_check():
    server_ip = os.getenv("SERVER_IP", "127.0.0.1").strip()
    host_name = socket.gethostname()
    db_reachable = False
    db = SessionLocal()
    try:
        db.execute(text("SELECT 1"))
        db_reachable = True
    except Exception:
        db_reachable = False
    finally:
        db.close()
    return APIResponse(success=True, message="Health check completed", data={"hostname": host_name, "ip": server_ip, "database": db_reachable})

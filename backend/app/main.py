import os
from contextlib import asynccontextmanager
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine
from app.models import Tactic, User
from app.routers import auth, network, tactics

root_dir = Path(__file__).resolve().parents[2]
load_dotenv(root_dir / ".env")

server_ip = os.getenv("SERVER_IP", "127.0.0.1").strip()


@asynccontextmanager
async def lifespan(application: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="El Pizarron Tactical API",
    version="1.0.0",
    lifespan=lifespan,
)

base_hosts = ["http://localhost", "http://127.0.0.1"]
if server_ip and server_ip not in ("localhost", "127.0.0.1"):
    base_hosts.append(f"http://{server_ip}")

frontend_ports = ["3000", "5173", "8080"]
allowed_origins = []
for host_index in range(len(base_hosts)):
    current_host = base_hosts[host_index]
    allowed_origins.append(current_host)
    for port_index in range(len(frontend_ports)):
        allowed_origins.append(f"{current_host}:{frontend_ports[port_index]}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

router_modules = [auth, tactics, network]
for module_index in range(len(router_modules)):
    current_module = router_modules[module_index]
    if hasattr(current_module, "router"):
        app.include_router(current_module.router)


@app.get("/")
def read_root():
    return {
        "application": "El Pizarron Backend",
        "status": "running",
        "server_ip": server_ip,
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "database": "connected",
        "server_ip": server_ip,
    }
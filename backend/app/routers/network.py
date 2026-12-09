import json
import os
import socket
import time
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from app.models import User
from app.schemas import APIResponse
from app.security import get_current_user

router = APIRouter(prefix="/api/v1", tags=["Network"])

HTTP_PORT = int(os.getenv("PORT", "8000"))
TCP_PORT = int(os.getenv("TCP_PORT", "9000"))
SERVER_IP = os.getenv("SERVER_IP", "127.0.0.1").strip()


class BroadcastRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=500)
    event_type: str = Field(default="TACTIC", pattern="^(TACTIC|BROADCAST)$")


def send_tcp_commands(commands: list[str], timeout_seconds: float = 2.5) -> list[str]:
    responses = []
    client_socket = socket.create_connection(("127.0.0.1", TCP_PORT), timeout=timeout_seconds)
    try:
        reader = client_socket.makefile("r", encoding="utf-8")
        if not reader.readline():
            raise OSError("Empty banner from TCP server")
        for index in range(len(commands)):
            client_socket.sendall((commands[index].strip() + "\n").encode("utf-8"))
            reply_line = reader.readline()
            responses.append(reply_line.strip() if reply_line else "")
    finally:
        client_socket.close()
    return responses


@router.get("/whoami", response_model=APIResponse)
def whoami(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    x_real_ip = request.headers.get("x-real-ip")
    x_forwarded_for = request.headers.get("x-forwarded-for")
    locality = "local" if client_ip in ("127.0.0.1", "::1", SERVER_IP) else "remote"
    print(f"[WHOAMI] client_ip={client_ip} | X-Real-IP={x_real_ip} | X-Forwarded-For={x_forwarded_for}")
    return APIResponse(
        success=True,
        message=f"Connection classified as {locality}",
        data={
            "client_ip": client_ip,
            "x_real_ip": x_real_ip,
            "x_forwarded_for": x_forwarded_for,
            "server_ip": SERVER_IP,
            "locality": locality,
        },
    )


@router.get("/network/ping", response_model=APIResponse)
def ping_tactical_server():
    start_time = time.perf_counter()
    try:
        replies = send_tcp_commands(["PING", "QUIT"])
        rtt_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return APIResponse(success=True, message="TCP server reachable", data={"tcp_server": "online", "reply": replies[0], "rtt_ms": rtt_ms})
    except OSError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=f"TCP server offline: {exc}")


@router.get("/network/status", response_model=APIResponse)
def get_network_status():
    try:
        replies = send_tcp_commands(["STATS", "LIST", "QUIT"])
        stats_data = json.loads(replies[0][6:].strip()) if replies[0].startswith("STATS ") else {}
        return APIResponse(success=True, message="Network telemetry retrieved", data={"http_port": HTTP_PORT, "server_ip": SERVER_IP, "tcp_port": TCP_PORT, "telemetry": stats_data})
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=f"TCP server offline: {exc}")


@router.post("/network/broadcast", response_model=APIResponse)
def relay_tactical_broadcast(payload: BroadcastRequest, current_user: User = Depends(get_current_user)):
    sanitized = payload.message.replace("\r", " ").replace("\n", " ").strip()
    coach_tag = current_user.email.split("@")[0]
    try:
        replies = send_tcp_commands([f"JOIN {coach_tag}", f"{payload.event_type} {sanitized}", "QUIT"])
        return APIResponse(success=True, message="Tactical event relayed over TCP", data={"sender": coach_tag, "server_response": replies[1]})
    except OSError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=f"TCP server offline: {exc}")

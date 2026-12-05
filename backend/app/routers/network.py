import json
import os
import socket
import time
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from app.models import User
from app.security import get_current_user

router = APIRouter(prefix="/network", tags=["Network"])

HTTP_PORT = int(os.getenv("PORT", "8000"))
TCP_PORT = int(os.getenv("TCP_PORT", "9000"))


class BroadcastRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=500)
    event_type: str = Field(default="TACTIC", max_length=20)


def get_tcp_connect_host() -> str:
    configured_host = os.getenv("TCP_HOST", "127.0.0.1").strip()
    if not configured_host or configured_host == "0.0.0.0":
        return "127.0.0.1"
    return configured_host


def detect_local_ip() -> str:
    probe_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe_socket.connect(("8.8.8.8", 80))
        return probe_socket.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        probe_socket.close()


def send_tcp_commands(commands: list[str], timeout_seconds: float = 2.5) -> list[str]:
    target_host = get_tcp_connect_host()
    responses = []
    client_socket = socket.create_connection((target_host, TCP_PORT), timeout=timeout_seconds)
    try:
        reader = client_socket.makefile("r", encoding="utf-8")
        banner = reader.readline()
        if not banner:
            raise OSError("Empty welcome banner from TCP tactical server")

        for index in range(len(commands)):
            command_line = commands[index].strip()
            client_socket.sendall((command_line + "\n").encode("utf-8"))
            reply_line = reader.readline()
            responses.append(reply_line.strip() if reply_line else "")
    finally:
        try:
            client_socket.close()
        except OSError:
            pass
    return responses


@router.get("/ping")
def ping_tactical_server():
    start_time = time.perf_counter()
    try:
        replies = send_tcp_commands(["PING", "QUIT"])
        rtt_ms = round((time.perf_counter() - start_time) * 1000, 2)
        is_pong = len(replies) > 0 and replies[0] == "PONG"
        return {
            "tcp_server": "online" if is_pong else "degraded",
            "reply": replies[0] if len(replies) > 0 else "",
            "rtt_ms": rtt_ms,
            "tcp_port": TCP_PORT,
        }
    except OSError as exc:
        return {
            "tcp_server": "offline",
            "error": str(exc),
            "tcp_port": TCP_PORT,
        }


@router.get("/status")
def get_network_status():
    local_ip = detect_local_ip()
    try:
        replies = send_tcp_commands(["STATS", "LIST", "QUIT"])
        stats_data = {}
        if len(replies) > 0 and replies[0].startswith("STATS "):
            raw_json = replies[0][6:].strip()
            stats_data = json.loads(raw_json)

        coaches = []
        if len(replies) > 1 and replies[1].startswith("COACHES"):
            raw_coaches = replies[1][7:].strip()
            if raw_coaches:
                parts = raw_coaches.split(",")
                for index in range(len(parts)):
                    name = parts[index].strip()
                    if name and not name.startswith("Coach-"):
                        coaches.append(name)

        return {
            "http_server": "online",
            "http_port": HTTP_PORT,
            "local_ip": local_ip,
            "tcp_server": "online",
            "tcp_port": TCP_PORT,
            "telemetry": stats_data,
            "connected_coaches": coaches,
        }
    except (OSError, json.JSONDecodeError) as exc:
        return {
            "http_server": "online",
            "http_port": HTTP_PORT,
            "local_ip": local_ip,
            "tcp_server": "offline",
            "tcp_port": TCP_PORT,
            "error": str(exc),
        }


@router.post("/broadcast")
def relay_tactical_broadcast(
    payload: BroadcastRequest,
    current_user: User = Depends(get_current_user),
):
    command_prefix = payload.event_type.strip().upper()
    if command_prefix not in ("TACTIC", "BROADCAST"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="event_type must be either TACTIC or BROADCAST",
        )

    sanitized_message = payload.message.replace("\r", " ").replace("\n", " ").strip()
    coach_tag = current_user.email.split("@")[0]

    try:
        replies = send_tcp_commands(
            [
                f"JOIN {coach_tag}",
                f"{command_prefix} {sanitized_message}",
                "QUIT",
            ]
        )
        relay_reply = replies[1] if len(replies) > 1 else ""
        return {
            "status": "relayed",
            "sender": coach_tag,
            "event_type": command_prefix,
            "server_response": relay_reply,
        }
    except OSError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"TCP tactical server unavailable: {exc}",
        )
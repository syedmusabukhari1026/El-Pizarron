import argparse
import json
import os
import socket
import threading
import time
from dotenv import load_dotenv

load_dotenv()

SERVER_START_TIME = time.time()
clients_lock = threading.Lock()
connected_clients = {}
total_connections = 0
messages_relayed = 0


def detect_server_ip() -> str:
    env_ip = os.getenv("SERVER_IP", "").strip()
    if env_ip:
        return env_ip
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("8.8.8.8", 80))
        return probe.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        probe.close()


SERVER_OWN_IP = detect_server_ip()


def classify_client_ip(client_ip: str) -> str:
    if client_ip in ("127.0.0.1", "::1", SERVER_OWN_IP):
        return "LOCAL"
    return "REMOTE"


def broadcast_message(text: str, sender_socket: socket.socket | None = None) -> int:
    global messages_relayed
    sent_count = 0
    payload = (text.strip() + "\n").encode("utf-8")
    with clients_lock:
        targets = list(connected_clients.keys())
    for index in range(len(targets)):
        target_socket = targets[index]
        if sender_socket is not None and target_socket == sender_socket:
            continue
        try:
            target_socket.sendall(payload)
            sent_count += 1
        except OSError:
            pass
    with clients_lock:
        messages_relayed += sent_count
    return sent_count


def handle_client(client_socket: socket.socket, client_address: tuple[str, int], bind_host: str, bind_port: int) -> None:
    global total_connections
    client_ip = client_address[0]
    client_port = client_address[1]
    locality = classify_client_ip(client_ip)
    coach_name = f"Coach-{client_port}"

    with clients_lock:
        connected_clients[client_socket] = coach_name
        total_connections += 1

    print(f"[CONNECTED] Client {client_ip}:{client_port} -> {locality} (as {coach_name})")

    try:
        welcome_text = f"CONNECTED {locality} | Client IP seen: {client_ip}:{client_port}\n"
        client_socket.sendall(welcome_text.encode("utf-8"))
        reader = client_socket.makefile("r", encoding="utf-8")

        while True:
            raw_line = reader.readline()
            if not raw_line:
                break
            line = raw_line.strip()
            if not line:
                continue

            parts = line.split(" ", 1)
            command = parts[0].upper()
            argument = parts[1].strip() if len(parts) > 1 else ""

            if command == "PING":
                client_socket.sendall(b"PONG\n")
            elif command == "JOIN" and argument:
                with clients_lock:
                    connected_clients[client_socket] = argument
                coach_name = argument
                client_socket.sendall(f"OK Joined as {coach_name} ({locality})\n".encode("utf-8"))
            elif command == "TACTIC" and argument:
                relayed = broadcast_message(f"TACTIC_UPDATE [{coach_name}] {argument}", sender_socket=client_socket)
                client_socket.sendall(f"OK Tactic relayed to {relayed} clients\n".encode("utf-8"))
            elif command == "BROADCAST" and argument:
                relayed = broadcast_message(f"MSG [{coach_name}] {argument}", sender_socket=client_socket)
                client_socket.sendall(f"OK Broadcast sent to {relayed} clients\n".encode("utf-8"))
            elif command == "LIST":
                with clients_lock:
                    names = list(connected_clients.values())
                client_socket.sendall(("COACHES " + ", ".join(names) + "\n").encode("utf-8"))
            elif command == "STATS":
                with clients_lock:
                    stats_payload = {
                        "status": "online",
                        "host": bind_host,
                        "port": bind_port,
                        "server_ip": SERVER_OWN_IP,
                        "active_clients": len(connected_clients),
                        "total_connections": total_connections,
                        "messages_relayed": messages_relayed,
                        "uptime_seconds": int(time.time() - SERVER_START_TIME),
                    }
                client_socket.sendall(("STATS " + json.dumps(stats_payload) + "\n").encode("utf-8"))
            elif command == "QUIT":
                client_socket.sendall(b"BYE\n")
                break
            else:
                print(f"[MESSAGE] From {client_ip}:{client_port} ({locality}): {line}")
                reply = f"{locality} | Client IP seen: {client_ip} | Reply: {line}\n"
                client_socket.sendall(reply.encode("utf-8"))
    except OSError:
        pass
    finally:
        with clients_lock:
            connected_clients.pop(client_socket, None)
        try:
            client_socket.close()
        except OSError:
            pass
        print(f"[DISCONNECTED] {coach_name} ({client_ip}:{client_port})")


def main() -> None:
    parser = argparse.ArgumentParser(description="El-Pizarron TCP Tactical Server")
    parser.add_argument("--host", default=os.getenv("TCP_HOST", "0.0.0.0"))
    parser.add_argument("--port", type=int, default=int(os.getenv("TCP_PORT", "9000")))
    args = parser.parse_args()

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((args.host, args.port))
    server_socket.listen(10)
    print(f"[STARTED] TCP Server listening on {args.host}:{args.port} (Server LAN IP: {SERVER_OWN_IP})")

    try:
        while True:
            client_socket, client_address = server_socket.accept()
            worker = threading.Thread(target=handle_client, args=(client_socket, client_address, args.host, args.port), daemon=True)
            worker.start()
    except KeyboardInterrupt:
        print("\n[STOPPED] Shutting down TCP server.")
    finally:
        server_socket.close()


if __name__ == "__main__":
    main()

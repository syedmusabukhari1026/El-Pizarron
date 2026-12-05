import json
import os
import socket
import threading
import time

SERVER_HOST = os.getenv("TCP_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("TCP_PORT", "9000"))

clients_lock = threading.Lock()
active_clients = []
server_metrics = {
    "start_time": time.time(),
    "total_connections": 0,
    "messages_relayed": 0,
}


def send_line(client_socket: socket.socket, text: str) -> bool:
    try:
        payload = (text + "\n").encode("utf-8")
        client_socket.sendall(payload)
        return True
    except OSError:
        return False


def broadcast_line(sender_socket: socket.socket, text: str) -> int:
    delivered_count = 0
    with clients_lock:
        snapshot = list(active_clients)

    for index in range(len(snapshot)):
        client_entry = snapshot[index]
        target_socket = client_entry["socket"]
        if target_socket != sender_socket:
            if send_line(target_socket, text):
                delivered_count += 1

    with clients_lock:
        server_metrics["messages_relayed"] += delivered_count

    return delivered_count


def remove_client(client_socket: socket.socket) -> dict | None:
    removed_entry = None
    with clients_lock:
        for index in range(len(active_clients)):
            if active_clients[index]["socket"] == client_socket:
                removed_entry = active_clients.pop(index)
                break
    return removed_entry


def build_stats_json() -> str:
    with clients_lock:
        connected_count = len(active_clients)
        total_connections = server_metrics["total_connections"]
        messages_relayed = server_metrics["messages_relayed"]
        uptime_seconds = int(time.time() - server_metrics["start_time"])

    stats_payload = {
        "status": "online",
        "host": SERVER_HOST,
        "port": SERVER_PORT,
        "active_clients": connected_count,
        "total_connections": total_connections,
        "messages_relayed": messages_relayed,
        "uptime_seconds": uptime_seconds,
    }
    return json.dumps(stats_payload)


def get_connected_coaches() -> str:
    coach_names = []
    with clients_lock:
        for index in range(len(active_clients)):
            coach_names.append(active_clients[index]["coach_name"])
    return ", ".join(coach_names)


def process_command(client_entry: dict, raw_line: str) -> bool:
    client_socket = client_entry["socket"]
    parts = raw_line.strip().split(" ", 1)
    command = parts[0].upper()
    argument = ""
    if len(parts) > 1:
        argument = parts[1].strip()

    if command == "PING":
        send_line(client_socket, "PONG")
        return True

    if command == "JOIN":
        if not argument:
            send_line(client_socket, "ERROR Coach name is required")
            return True
        with clients_lock:
            client_entry["coach_name"] = argument
        send_line(client_socket, f"OK Joined as {argument}")
        broadcast_line(client_socket, f"INFO {argument} joined the tactical room")
        return True

    if command == "TACTIC":
        if not argument:
            send_line(client_socket, "ERROR Tactic payload is required")
            return True
        coach_name = client_entry["coach_name"]
        delivered = broadcast_line(client_socket, f"TACTIC_UPDATE [{coach_name}] {argument}")
        send_line(client_socket, f"OK Tactic relayed to {delivered} clients")
        return True

    if command == "BROADCAST":
        if not argument:
            send_line(client_socket, "ERROR Broadcast message is required")
            return True
        coach_name = client_entry["coach_name"]
        delivered = broadcast_line(client_socket, f"MSG [{coach_name}] {argument}")
        send_line(client_socket, f"OK Broadcast sent to {delivered} clients")
        return True

    if command == "LIST":
        coaches_text = get_connected_coaches()
        send_line(client_socket, f"COACHES {coaches_text}")
        return True

    if command == "STATS":
        stats_text = build_stats_json()
        send_line(client_socket, f"STATS {stats_text}")
        return True

    if command == "QUIT":
        send_line(client_socket, "BYE")
        return False

    send_line(client_socket, f"ERROR Unknown command: {command}")
    return True


def handle_client(client_socket: socket.socket, client_address: tuple) -> None:
    default_name = f"Coach-{client_address[1]}"
    client_entry = {
        "socket": client_socket,
        "address": client_address,
        "coach_name": default_name,
    }

    with clients_lock:
        active_clients.append(client_entry)
        server_metrics["total_connections"] += 1

    print(f"[CONNECTED] {client_address[0]}:{client_address[1]} as {default_name}")
    send_line(
        client_socket,
        "WELCOME El-Pizarron Tactical Server | Commands: PING, JOIN <name>, TACTIC <data>, BROADCAST <msg>, LIST, STATS, QUIT",
    )

    receive_buffer = ""
    try:
        while True:
            chunk = client_socket.recv(4096)
            if not chunk:
                break

            receive_buffer += chunk.decode("utf-8", errors="replace")
            while "\n" in receive_buffer:
                line, receive_buffer = receive_buffer.split("\n", 1)
                cleaned_line = line.strip()
                if cleaned_line:
                    keep_alive = process_command(client_entry, cleaned_line)
                    if not keep_alive:
                        return
    except OSError:
        pass
    finally:
        removed = remove_client(client_socket)
        try:
            client_socket.close()
        except OSError:
            pass
        if removed:
            left_name = removed["coach_name"]
            print(f"[DISCONNECTED] {left_name} ({client_address[0]}:{client_address[1]})")
            broadcast_line(client_socket, f"INFO {left_name} left the tactical room")


def start_server() -> None:
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((SERVER_HOST, SERVER_PORT))
    server_socket.listen(16)
    print(f"[STARTED] El-Pizarron TCP Tactical Server listening on {SERVER_HOST}:{SERVER_PORT}")

    try:
        while True:
            client_socket, client_address = server_socket.accept()
            client_thread = threading.Thread(
                target=handle_client,
                args=(client_socket, client_address),
                daemon=True,
            )
            client_thread.start()
    except KeyboardInterrupt:
        print("\n[SHUTDOWN] Stopping TCP Tactical Server...")
    finally:
        with clients_lock:
            for index in range(len(active_clients)):
                try:
                    active_clients[index]["socket"].close()
                except OSError:
                    pass
            active_clients.clear()
        server_socket.close()


if __name__ == "__main__":
    start_server()
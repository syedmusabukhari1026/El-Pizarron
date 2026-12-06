import argparse
import os
import socket
import sys
import threading
import time


class TacticalClient:
    def __init__(self, host: str, port: int, coach_name: str | None = None):
        self.host = host
        self.port = port
        self.coach_name = coach_name
        self.client_socket: socket.socket | None = None
        self.running = False
        self.pending_ping_start: float | None = None
        self.state_lock = threading.Lock()

    def connect(self) -> None:
        self.client_socket = socket.create_connection((self.host, self.port), timeout=5.0)
        self.client_socket.settimeout(None)
        self.running = True
        listener_thread = threading.Thread(target=self.receive_loop, daemon=True)
        listener_thread.start()
        if self.coach_name:
            self.send_command(f"JOIN {self.coach_name}")

    def send_command(self, command_text: str) -> None:
        cleaned_command = command_text.strip()
        if not cleaned_command or not self.client_socket or not self.running:
            return
        if cleaned_command.upper() == "PING":
            with self.state_lock:
                self.pending_ping_start = time.perf_counter()
        try:
            self.client_socket.sendall((cleaned_command + "\n").encode("utf-8"))
        except OSError as exc:
            print(f"[ERROR] Failed to send command: {exc}")
            self.running = False

    def receive_loop(self) -> None:
        if not self.client_socket:
            return
        try:
            reader = self.client_socket.makefile("r", encoding="utf-8")
            while self.running:
                incoming_line = reader.readline()
                if not incoming_line:
                    self.running = False
                    break
                message = incoming_line.strip()
                if not message:
                    continue
                if message == "PONG":
                    with self.state_lock:
                        start_time = self.pending_ping_start
                        self.pending_ping_start = None
                    if start_time is not None:
                        rtt_ms = round((time.perf_counter() - start_time) * 1000, 2)
                        print(f"[SERVER] PONG (RTT: {rtt_ms} ms)")
                    else:
                        print("[SERVER] PONG")
                else:
                    print(f"[SERVER] {message}")
        except OSError:
            self.running = False

    def close(self) -> None:
        if self.running and self.client_socket:
            try:
                self.client_socket.sendall(b"QUIT\n")
            except OSError:
                pass
        self.running = False
        if self.client_socket:
            try:
                self.client_socket.close()
            except OSError:
                pass
            self.client_socket = None


def main() -> None:
    default_host = os.getenv("TCP_HOST", "127.0.0.1")
    if default_host == "0.0.0.0":
        default_host = "127.0.0.1"
    default_port = int(os.getenv("TCP_PORT", "9000"))

    parser = argparse.ArgumentParser(description="El-Pizarron TCP Tactical Client")
    parser.add_argument("--host", default=default_host)
    parser.add_argument("--port", type=int, default=default_port)
    parser.add_argument("--name", default=None)
    parser.add_argument("--message", default=None)
    parser.add_argument("--hold", type=float, default=0.0)
    args = parser.parse_args()

    if args.message is not None:
        try:
            sock = socket.create_connection((args.host, args.port), timeout=5.0)
            reader = sock.makefile("r", encoding="utf-8")
            print(f"[BANNER] {reader.readline().strip()}")
            sock.sendall((args.message.strip() + "\n").encode("utf-8"))
            print(f"[REPLY]  {reader.readline().strip()}")
            if args.hold > 0:
                time.sleep(args.hold)
            sock.sendall(b"QUIT\n")
            sock.close()
        except OSError as exc:
            print(f"[ERROR] Connection to {args.host}:{args.port} failed -> {exc}")
            sys.exit(1)
        return

    client = TacticalClient(host=args.host, port=args.port, coach_name=args.name)
    try:
        client.connect()
        time.sleep(0.15)
        while client.running:
            choice = input("\n1.JOIN 2.TACTIC 3.BROADCAST 4.PING 5.LIST 6.STATS 7.RAW 8.QUIT > ").strip()
            if choice == "1":
                client.send_command("JOIN " + input("Coach name: ").strip())
            elif choice == "2":
                client.send_command("TACTIC " + input("Tactical instruction: ").strip())
            elif choice == "3":
                client.send_command("BROADCAST " + input("Room message: ").strip())
            elif choice == "4":
                client.send_command("PING")
            elif choice == "5":
                client.send_command("LIST")
            elif choice == "6":
                client.send_command("STATS")
            elif choice == "7":
                client.send_command(input("Raw command: ").strip())
            elif choice == "8":
                break
    except (OSError, EOFError, KeyboardInterrupt):
        pass
    finally:
        client.close()


if __name__ == "__main__":
    main()

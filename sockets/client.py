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
            print(f"\n[ERROR] Failed to send command: {exc}")
            self.running = False

    def receive_loop(self) -> None:
        if not self.client_socket:
            return

        try:
            reader = self.client_socket.makefile("r", encoding="utf-8")
            while self.running:
                incoming_line = reader.readline()
                if not incoming_line:
                    if self.running:
                        print("\n[DISCONNECTED] Server closed the connection.")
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
                        print(f"\n[SERVER] PONG (RTT: {rtt_ms} ms)")
                    else:
                        print("\n[SERVER] PONG")
                else:
                    print(f"\n[SERVER] {message}")
        except OSError:
            if self.running:
                print("\n[DISCONNECTED] Connection lost.")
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


def print_menu() -> None:
    print("\n--- El-Pizarron Tactical Client ---")
    print("1. Join / Set Coach Name (JOIN)")
    print("2. Broadcast Tactic (TACTIC)")
    print("3. Send Room Message (BROADCAST)")
    print("4. Check Server Latency (PING)")
    print("5. List Active Coaches (LIST)")
    print("6. View Server Telemetry (STATS)")
    print("7. Send Raw Protocol Command")
    print("8. Quit (QUIT)")


def run_interactive_cli(client: TacticalClient) -> None:
    print_menu()
    while client.running:
        try:
            choice = input("\nSelect option (1-8): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting tactical client...")
            break

        if not client.running:
            break

        if choice == "1":
            name_input = input("Enter coach name: ").strip()
            if name_input:
                client.send_command(f"JOIN {name_input}")
        elif choice == "2":
            tactic_input = input("Enter tactical instruction: ").strip()
            if tactic_input:
                client.send_command(f"TACTIC {tactic_input}")
        elif choice == "3":
            broadcast_input = input("Enter room message: ").strip()
            if broadcast_input:
                client.send_command(f"BROADCAST {broadcast_input}")
        elif choice == "4":
            client.send_command("PING")
        elif choice == "5":
            client.send_command("LIST")
        elif choice == "6":
            client.send_command("STATS")
        elif choice == "7":
            raw_input = input("Enter raw command: ").strip()
            if raw_input:
                client.send_command(raw_input)
        elif choice == "8":
            break
        else:
            print("Invalid option. Enter a number from 1 to 8.")
            print_menu()


def parse_args() -> argparse.Namespace:
    default_host = os.getenv("TCP_HOST", "127.0.0.1")
    if default_host == "0.0.0.0":
        default_host = "127.0.0.1"
    default_port = int(os.getenv("TCP_PORT", "9000"))

    parser = argparse.ArgumentParser(description="El-Pizarron TCP Tactical Client")
    parser.add_argument("--host", default=default_host, help="TCP server host")
    parser.add_argument("--port", type=int, default=default_port, help="TCP server port")
    parser.add_argument("--name", default=None, help="Initial coach name")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    client = TacticalClient(host=args.host, port=args.port, coach_name=args.name)
    try:
        client.connect()
        time.sleep(0.15)
        run_interactive_cli(client)
    except OSError as exc:
        print(f"[ERROR] Could not connect to {args.host}:{args.port} -> {exc}")
        sys.exit(1)
    finally:
        client.close()


if __name__ == "__main__":
    main()
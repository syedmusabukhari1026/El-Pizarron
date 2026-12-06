# El-Pizarron — Tactical Board & Real-Time Socket Server

El-Pizarron is a full-stack tactical management platform combining a **FastAPI + PostgreSQL** REST backend with a **multithreaded TCP tactical socket server** for low-latency matchday coordination.

## Architecture & Features

- **JWT Cookie Authentication (`/auth`)**: User registration, login, logout, and session lookup backed by Bcrypt password hashing and `HttpOnly` JWT cookies (plus `Bearer` header support).
- **Encrypted Tactical Boards (`/tactics`)**: Full CRUD management for match formations and notes, with `secret_lineup` payloads encrypted at rest using symmetric **Fernet** cryptography.
- **Multithreaded TCP Tactical Server (`sockets/server.py`)**: Concurrent socket server on port `9000` supporting room presence, tactical updates, broadcasts, latency pings, and live JSON telemetry.
- **Interactive TCP Client (`sockets/client.py`)**: Multi-threaded CLI client with background message streaming and RTT measurement.
- **HTTP-to-TCP Network Bridge (`/network`)**: REST endpoints (`/network/ping`, `/network/status`, `/network/broadcast`) that probe socket latency, inspect active coaches, and relay authenticated tactical alerts over TCP.

## Project Structure

~~~text
El-Pizarron/
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   ├── auth.py        # Registration, login, logout, and session endpoints
│   │   │   ├── network.py     # TCP socket health, telemetry, and HTTP-to-TCP relay
│   │   │   └── tactics.py     # Protected tactical board CRUD with Fernet encryption
│   │   ├── database.py        # SQLAlchemy engine, SessionLocal, and Base setup
│   │   ├── main.py            # FastAPI entrypoint, CORS middleware, and router mounts
│   │   ├── models.py          # User and Tactic ORM models
│   │   ├── schemas.py         # Pydantic v2 request/response validation schemas
│   │   └── security.py        # Bcrypt, JWT, and Fernet helper utilities
│   └── requirements.txt
├── sockets/
│   ├── client.py              # Interactive multithreaded TCP tactical client
│   └── server.py              # Multithreaded TCP tactical server (port 9000)
├── .env.example
├── .gitignore
└── README.md
~~~

## Setup & Installation

1. **Configure Environment Variables**:
   ~~~bash
   cp .env.example .env
   ~~~
   Update `DATABASE_URL`, `JWT_SECRET_KEY`, and generate a valid `FERNET_KEY`:
   ~~~bash
   python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ~~~

2. **Create Virtual Environment & Install Dependencies**:
   ~~~bash
   cd backend
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ~~~

3. **Ensure PostgreSQL Is Running**:
   ~~~bash
   sudo service postgresql start
   ~~~

## Running the Services

1. **Start the TCP Tactical Server (Terminal 1)**:
   ~~~bash
   python3 sockets/server.py
   ~~~

2. **Start the FastAPI Backend (Terminal 2)**:
   ~~~bash
   cd backend
   source .venv/bin/activate
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ~~~
   Interactive API docs are available at `http://127.0.0.1:8000/docs`.

3. **Launch an Interactive Tactical Client (Terminal 3)**:
   ~~~bash
   python3 sockets/client.py --host 127.0.0.1 --port 9000 --name Xavi
   ~~~

## TCP Socket Protocol Commands

| Command | Description |
| :--- | :--- |
| `PING` | Returns `PONG` for round-trip latency checks |
| `JOIN <coach_name>` | Registers or updates the coach's display name in the tactical room |
| `TACTIC <instruction>` | Broadcasts a `TACTIC_UPDATE` instruction to all other connected coaches |
| `BROADCAST <message>` | Sends a general room message to all connected peers |
| `LIST` | Lists currently connected coach names |
| `STATS` | Returns live server telemetry (`active_clients`, `total_connections`, `messages_relayed`, `uptime_seconds`) |
| `QUIT` | Gracefully closes the client session |

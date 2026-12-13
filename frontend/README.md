# El-Pizarron Frontend (El Clásico Rivalry Edition — Vue 3 + Vite)

## Local Development (Laptop)
1. Start FastAPI on `127.0.0.1:8000`.
2. Run `npm install && npm run dev` inside `frontend/`.
3. Open `http://localhost:5173` (Vite proxies `/api` to `http://127.0.0.1:8000`).

## Production Build (VM1)
1. Run `npm run build` inside `frontend/` to generate `frontend/dist/`.
2. Copy `frontend/dist/*` to `/var/www/app/` on VM1 (`bsai25004-web`).

## Phase 2 Verification Checklist
- Confirm `frontend/dist/index.html` and `frontend/dist/assets/` compile cleanly with zero warnings.
- Verify all API calls use relative `/api/v1/...` paths with `credentials: 'include'`.

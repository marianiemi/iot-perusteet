# Backend (Node + Express + SQLite + WebSocket)

## Käynnistys
```bash
npm install
npm start
```
Aukeaa osoitteeseen http://localhost:3000

## Ympäristömuuttujat
Kopioi `.env.example` → `.env` ja muokkaa tarvittaessa.

## API
- `GET /health` → `{ status: "ok" }`
- `GET /api/v1/measurements?limit=100`
- `POST /api/v1/measurements` → tallentaa mittauksen
- WebSocket: `ws://<host>:<port>` (lähettää uuden mittauksen reaaliajassa)

Frontend tarjoillaan staattisesti `../frontend`-kansiosta.

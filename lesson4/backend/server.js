import 'dotenv/config'
import express from 'express'
import cors from 'cors'
import path from 'path'
import { fileURLToPath } from 'url'
import sqlite3 from 'sqlite3'
import { WebSocketServer } from 'ws'
import fs from 'fs'

const __filename = fileURLToPath(import.meta.url)
const __dirname = path.dirname(__filename)

// --- Config
const PORT = parseInt(process.env.PORT || '3000', 10)
const DB_PATH = process.env.DB_PATH || './data/iot.sqlite3'
const WS_ENABLED = String(process.env.WS_ENABLED || 'true') === 'true'
const CORS_ORIGIN = process.env.CORS_ORIGIN || '*'

// --- App
const app = express()
app.use(express.json())
app.use(cors({ origin: CORS_ORIGIN }))

// Ensure data dir
const dataDir = path.resolve(path.dirname(DB_PATH))
if (!fs.existsSync(dataDir)) fs.mkdirSync(dataDir, { recursive: true })

// --- SQLite
sqlite3.verbose()
const db = new sqlite3.Database(DB_PATH, (err) => {
  if (err) console.error('DB open error:', err)
  else console.log('SQLite ok ->', DB_PATH)
})

db.serialize(() => {
  db.run(`CREATE TABLE IF NOT EXISTS measurements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id TEXT NOT NULL,
    temperatureC REAL,
    humidity REAL,
    ts TEXT NOT NULL DEFAULT (datetime('now'))
  )`)
  db.run(`CREATE INDEX IF NOT EXISTS idx_measurements_ts ON measurements(ts)`)
})

// --- API
app.get('/health', (_req, res) => {
  res.json({ status: 'ok', time: new Date().toISOString() })
})

app.get('/api/v1/measurements', (req, res) => {
  const limit = Math.min(parseInt(req.query.limit || '100', 10), 1000)
  db.all(`SELECT id, device_id, temperatureC, humidity, ts
          FROM measurements ORDER BY id DESC LIMIT ?`, [limit], (err, rows) => {
    if (err) return res.status(500).json({ error: err.message })
    res.json(rows.reverse()) // ascending by time for charts
  })
})

app.post('/api/v1/measurements', (req, res) => {
  const { device_id, temperatureC, humidity, ts } = req.body || {}
  if (!device_id) return res.status(400).json({ error: 'device_id required' })
  const timeStr = ts && typeof ts === 'string' ? ts : new Date().toISOString()

  db.run(
    `INSERT INTO measurements (device_id, temperatureC, humidity, ts)
     VALUES (?, ?, ?, ?)`,
    [String(device_id), Number(temperatureC), Number(humidity), timeStr],
    function (err) {
      if (err) return res.status(500).json({ error: err.message })
      const row = {
        id: this.lastID,
        device_id: String(device_id),
        temperatureC: Number(temperatureC),
        humidity: Number(humidity),
        ts: timeStr
      }
      // Broadcast via WebSocket
      if (wss) {
        const payload = JSON.stringify({ type: 'measurement', data: row })
        wss.clients.forEach((client) => {
          try { client.send(payload) } catch (e) {}
        })
      }
      res.status(201).json(row)
    }
  )
})

// Serve frontend
const FRONTEND_DIR = path.resolve(__dirname, '../frontend')
app.use(express.static(FRONTEND_DIR))

const server = app.listen(PORT, () => {
  console.log(`HTTP listening on http://localhost:${PORT}`)
})

// --- WebSocket
let wss = null
if (WS_ENABLED) {
  wss = new WebSocketServer({ server })
  wss.on('connection', (socket) => {
    console.log('WS client connected')
    socket.on('close', () => console.log('WS client disconnected'))
  })
}

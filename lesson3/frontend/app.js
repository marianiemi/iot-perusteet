const API = {
  list: '/api/v1/measurements?limit=300'
}

const els = {
  latest: document.getElementById('latest'),
  devices: document.getElementById('devices'),
  chart: document.getElementById('chart')
}

let chart

async function fetchMeasurements() {
  const res = await fetch(API.list)
  const data = await res.json()
  return data
}

function renderDevices(rows) {
  const devices = [...new Set(rows.map(r => r.device_id))]
  els.devices.innerHTML = devices.map(d => `<li>${d}</li>`).join('') || '<li>—</li>'
}

function renderLatest(row) {
  if (!row) { els.latest.textContent = '—'; return }
  els.latest.innerHTML = [
    `<strong>Laite:</strong> ${row.device_id}`,
    `<strong>Aika:</strong> ${new Date(row.ts).toLocaleString()}`,
    `<strong>Lämpötila:</strong> ${row.temperatureC?.toFixed?.(1) ?? '—'} °C`,
    `<strong>Kosteus:</strong> ${row.humidity?.toFixed?.(1) ?? '—'} %`
  ].join('<br>')
}

function ensureChart(ctx, labels, temp, hum) {
  if (!chart) {
    chart = new Chart(ctx, {
      type: 'line',
      data: {
        labels,
        datasets: [
          { label: 'Lämpötila (°C)', data: temp },
          { label: 'Kosteus (%)', data: hum }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: { x: { ticks: { maxRotation: 0, autoSkip: true } } }
      }
    })
  } else {
    chart.data.labels = labels
    chart.data.datasets[0].data = temp
    chart.data.datasets[1].data = hum
    chart.update()
  }
}

function formatSeries(rows) {
  const labels = rows.map(r => new Date(r.ts).toLocaleTimeString())
  const temp = rows.map(r => r.temperatureC)
  const hum = rows.map(r => r.humidity)
  return { labels, temp, hum }
}

async function bootstrap() {
  const rows = await fetchMeasurements()
  renderDevices(rows)
  renderLatest(rows[rows.length - 1])
  const { labels, temp, hum } = formatSeries(rows)
  ensureChart(els.chart.getContext('2d'), labels, temp, hum)

  // WebSocket live updates
  try {
    const wsProto = location.protocol === 'https:' ? 'wss' : 'ws'
    const ws = new WebSocket(`${wsProto}://${location.host}`)
    ws.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data)
        if (msg?.type === 'measurement') {
          addLivePoint(msg.data)
        }
      } catch { /* ignore */ }
    }
  } catch (e) {
    console.warn('WS not available', e)
  }
}

function addLivePoint(row) {
  renderLatest(row)
  // Update devices if new device appears
  const currentList = Array.from(els.devices.querySelectorAll('li')).map(li => li.textContent.trim())
  if (!currentList.includes(row.device_id)) {
    currentList.push(row.device_id)
    els.devices.innerHTML = currentList.map(d => `<li>${d}</li>`).join('')
  }
  // Push to chart
  const label = new Date(row.ts).toLocaleTimeString()
  chart.data.labels.push(label)
  chart.data.datasets[0].data.push(row.temperatureC)
  chart.data.datasets[1].data.push(row.humidity)
  // Keep max 300 points
  if (chart.data.labels.length > 300) {
    chart.data.labels.shift()
    chart.data.datasets[0].data.shift()
    chart.data.datasets[1].data.shift()
  }
  chart.update()
}

bootstrap()

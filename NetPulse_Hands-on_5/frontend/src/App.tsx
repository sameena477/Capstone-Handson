import { useEffect, useMemo, useState } from 'react'
import './App.css'

interface Device {
  device_id: string
  name: string
  device_type: 'router' | 'switch' | 'server'
  ip_address: string
  status: 'online' | 'offline'
}

function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const loadDevices = async () => {
      try {
        const response = await fetch('/api/devices')
        if (!response.ok) throw new Error(`Device API returned ${response.status}`)
        const data: Device[] = await response.json()
        setDevices(data)
      } catch (caught) {
        setError(caught instanceof Error ? caught.message : 'Unable to load devices')
      } finally {
        setLoading(false)
      }
    }

    void loadDevices()
  }, [])

  const counts = useMemo(() => ({
    total: devices.length,
    online: devices.filter((device) => device.status === 'online').length,
    offline: devices.filter((device) => device.status === 'offline').length,
  }), [devices])

  return (
    <main className="dashboard">
      <header className="topbar">
        <div>
          <p className="eyebrow">Network Operations</p>
          <h1>NetPulse</h1>
        </div>
        <div className="live-indicator"><span /> Live inventory</div>
      </header>

      <section className="summary-grid" aria-label="Device summary">
        <article className="summary-card"><p>Total Devices</p><strong>{counts.total}</strong></article>
        <article className="summary-card online"><p>Online Devices</p><strong>{counts.online}</strong></article>
        <article className="summary-card offline"><p>Offline Devices</p><strong>{counts.offline}</strong></article>
      </section>

      <section className="inventory" aria-labelledby="inventory-heading">
        <div className="inventory-header">
          <div><p className="eyebrow">Fleet</p><h2 id="inventory-heading">Device Inventory</h2></div>
          {!loading && !error && <span>{devices.length} devices</span>}
        </div>

        {loading && <p className="state-message">Loading devices…</p>}
        {!loading && error && <p className="state-message error" role="alert">{error}</p>}
        {!loading && !error && devices.length === 0 && <p className="state-message">No devices found.</p>}

        {!loading && !error && devices.length > 0 && (
          <div className="table-wrap">
            <table>
              <thead><tr><th>ID</th><th>Name</th><th>Type</th><th>IP Address</th><th>Status</th></tr></thead>
              <tbody>{devices.map((device) => (
                <tr key={device.device_id}>
                  <td className="device-id">{device.device_id}</td>
                  <td>{device.name}</td>
                  <td>{device.device_type}</td>
                  <td>{device.ip_address}</td>
                  <td><span className={`status ${device.status}`}>{device.status}</span></td>
                </tr>
              ))}</tbody>
            </table>
          </div>
        )}
      </section>
    </main>
  )
}

export default App

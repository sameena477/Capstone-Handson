import { useEffect, useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import './App.css'

interface Analytics {
  devices: { total: number; online: number; offline: number }
  counts_by_device_type: Record<string, { online: number; offline: number }>
  alerts: {
    total: number
    repeated_device_count: number
    repeated_devices: Array<{ device_id: string; name: string | null; alert_count: number }>
    latest_alerts: Array<{ device_id: string; message: string; timestamp: string }>
  }
}

interface Device {
  device_id: string
  name: string
  device_type: 'router' | 'switch' | 'server'
  ip_address: string
  status: 'online' | 'offline'
}

function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [fullInventory, setFullInventory] = useState<Device[]>([])
  const [analytics, setAnalytics] = useState<Analytics | null>(null)
  const [analyticsError, setAnalyticsError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [deviceType, setDeviceType] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [formMessage, setFormMessage] = useState<string | null>(null)
  const [formError, setFormError] = useState<string | null>(null)

  useEffect(() => {
    const loadDevices = async () => {
      try {
        const response = await fetch('/api/devices')
        if (!response.ok) throw new Error(`Device API returned ${response.status}`)
        const data: Device[] = await response.json()
        setDevices(data)
        setFullInventory(data)
      } catch (caught) {
        setError(caught instanceof Error ? caught.message : 'Unable to load devices')
      } finally {
        setLoading(false)
      }
    }

    void loadDevices()
    const loadAnalytics = async () => {
      try {
        const response = await fetch('/api/analytics/devices')
        if (!response.ok) throw new Error(`Analytics API returned ${response.status}`)
        setAnalytics(await response.json())
      } catch (caught) {
        setAnalyticsError(caught instanceof Error ? caught.message : 'Unable to load analytics')
      }
    }
    void loadAnalytics()
  }, [])

  const reloadFilteredDevices = async () => {
    setLoading(true)
    setError(null)
    const params = new URLSearchParams()
    if (search.trim()) params.set('search', search.trim())
    if (status) params.set('status', status)
    if (deviceType) params.set('device_type', deviceType)

    try {
      const response = await fetch(`/api/devices${params.size ? `?${params}` : ''}`)
      if (!response.ok) throw new Error(`Device API returned ${response.status}`)
      setDevices(await response.json())
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to load devices')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void reloadFilteredDevices()
  }, [search, status, deviceType])

  const counts = useMemo(() => ({
    total: fullInventory.length,
    online: fullInventory.filter((device) => device.status === 'online').length,
    offline: fullInventory.filter((device) => device.status === 'offline').length,
  }), [fullInventory])

  return (
    <main className="dashboard">
      <header className="topbar">
        <div>
          <p className="eyebrow">Network Operations</p>
          <h1>NetPulse</h1>
        </div>
        <div className="header-actions">
          <div className="live-indicator"><span /> Live inventory</div>
          <button className="add-button" type="button" onClick={() => setShowForm(true)}>+ Add Device</button>
        </div>
      </header>

      <section className="summary-grid" aria-label="Device summary">
        <article className="summary-card"><p>Total Devices</p><strong>{counts.total}</strong></article>
        <article className="summary-card online"><p>Online Devices</p><strong>{counts.online}</strong></article>
        <article className="summary-card offline"><p>Offline Devices</p><strong>{counts.offline}</strong></article>
      </section>

      {analyticsError && <p className="state-message error" role="alert">{analyticsError}</p>}
      {analytics && (
        <section className="analytics-grid" aria-label="NetPulse analytics">
          <article className="analytics-panel">
            <div className="analytics-heading"><p className="eyebrow">Distribution</p><h2>Device Analytics</h2></div>
            {['router', 'switch', 'server'].map((type) => {
              const values = analytics.counts_by_device_type[type] ?? { online: 0, offline: 0 }
              const total = values.online + values.offline
              const onlineWidth = total ? (values.online / total) * 100 : 0
              return (
                <div className="bar-row" key={type}>
                  <div className="bar-label"><span>{type}</span><strong>{total}</strong></div>
                  <div className="stacked-bar">
                    <span className="bar-online" style={{ width: `${onlineWidth}%` }} />
                    <span className="bar-offline" style={{ width: `${100 - onlineWidth}%` }} />
                  </div>
                  <div className="bar-values"><span>{values.online} online</span><span>{values.offline} offline</span></div>
                </div>
              )
            })}
          </article>

          <article className="analytics-panel">
            <div className="analytics-heading"><p className="eyebrow">Alert Health</p><h2>Alert Analytics</h2></div>
            <div className="alert-metrics">
              <div><p>Total Alerts</p><strong>{analytics.alerts.total}</strong></div>
              <div><p>Repeated Devices</p><strong>{analytics.alerts.repeated_device_count}</strong></div>
            </div>
            <h3>Repeated Alerts</h3>
            {analytics.alerts.repeated_devices.length === 0 ? <p className="empty-copy">No repeated-alert devices.</p> : (
              <table className="mini-table"><thead><tr><th>Device</th><th>Alerts</th></tr></thead><tbody>{analytics.alerts.repeated_devices.map((row) => <tr key={row.device_id}><td>{row.name ?? row.device_id}</td><td>{row.alert_count}</td></tr>)}</tbody></table>
            )}
            <h3>Latest Alerts</h3>
            {analytics.alerts.latest_alerts.length === 0 ? <p className="empty-copy">No alerts recorded.</p> : analytics.alerts.latest_alerts.map((alert) => <div className="latest-alert" key={`${alert.device_id}-${alert.timestamp}`}><strong>{alert.device_id}</strong><span>{alert.message}</span><time>{new Date(alert.timestamp).toLocaleString()}</time></div>)}
          </article>
        </section>
      )}

      <section className="inventory" aria-labelledby="inventory-heading">
        <div className="inventory-header">
          <div><p className="eyebrow">Fleet</p><h2 id="inventory-heading">Device Inventory</h2></div>
          {!loading && !error && <span>{devices.length} devices</span>}
        </div>

        <div className="filter-bar" aria-label="Device filters">
          <label>Search<input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Name or IP address" /></label>
          <label>Status<select value={status} onChange={(event) => setStatus(event.target.value)}><option value="">All</option><option value="online">Online</option><option value="offline">Offline</option></select></label>
          <label>Device Type<select value={deviceType} onChange={(event) => setDeviceType(event.target.value)}><option value="">All</option><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option></select></label>
          <button type="button" className="clear-button" onClick={() => { setSearch(''); setStatus(''); setDeviceType('') }}>Clear Filters</button>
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

      {showForm && (
        <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) setShowForm(false) }}>
          <section className="device-modal" role="dialog" aria-modal="true" aria-labelledby="add-device-heading">
            <div className="modal-header"><div><p className="eyebrow">Fleet</p><h2 id="add-device-heading">Add Device</h2></div><button type="button" className="icon-button" aria-label="Close form" onClick={() => setShowForm(false)}>×</button></div>
            {formMessage && <p className="form-message success" role="status">{formMessage}</p>}
            {formError && <p className="form-message error" role="alert">{formError}</p>}
            <form onSubmit={async (event: FormEvent<HTMLFormElement>) => {
              event.preventDefault()
              const formElement = event.currentTarget
              setSubmitting(true); setFormError(null); setFormMessage(null)
              const form = new FormData(formElement)
              const payload = {
                device_id: String(form.get('device_id') || '').trim(),
                name: String(form.get('name') || '').trim(),
                device_type: String(form.get('device_type') || ''),
                ip_address: String(form.get('ip_address') || '').trim(),
                status: String(form.get('status') || 'online'),
              }
              try {
                const response = await fetch('/api/devices', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
                const body = await response.json()
                if (!response.ok) throw new Error(body.detail || 'Unable to register device')
                setFormMessage(`${payload.device_id} registered successfully`)
                formElement.reset()
                await reloadFilteredDevices()
                const fullResponse = await fetch('/api/devices')
                if (fullResponse.ok) {
                  const fullData: Device[] = await fullResponse.json()
                  setFullInventory(fullData)
                  setDevices(fullData)
                  setSearch('')
                  setStatus('')
                  setDeviceType('')
                }
                const analyticsResponse = await fetch('/api/analytics/devices')
                if (analyticsResponse.ok) setAnalytics(await analyticsResponse.json())
                window.setTimeout(() => setShowForm(false), 450)
              } catch (caught) {
                setFormError(caught instanceof Error ? caught.message : 'Unable to register device')
              } finally {
                setSubmitting(false)
              }
            }}>
              <label>Device ID<input name="device_id" required placeholder="RTR-106" /></label>
              <label>Device Name<input name="name" required placeholder="Chennai-Edge-Router" /></label>
              <label>Device Type<select name="device_type" required><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option></select></label>
              <label>IP Address<input name="ip_address" required placeholder="192.168.80.10" /></label>
              <label>Status<select name="status" required><option value="online">Online</option><option value="offline">Offline</option></select></label>
              <button className="submit-button" type="submit" disabled={submitting}>{submitting ? 'Registering…' : 'Register Device'}</button>
            </form>
          </section>
        </div>
      )}
    </main>
  )
}

export default App

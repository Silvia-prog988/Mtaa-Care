
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'
import L from 'leaflet'
import './App.css'

// Fix Leaflet marker icons in Vite
delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
})

function getCsrfToken() {
  return document.cookie
    .split('; ')
    .find(row => row.startsWith('csrftoken='))
    ?.split('=')[1] || ''
}

function AdminDashboard() {
  const navigate = useNavigate()

  const [activeSection, setActiveSection] = useState('dashboard')
  const [dashboard, setDashboard] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const [search, setSearch] = useState('')
  const [county, setCounty] = useState('')
  const [category, setCategory] = useState('')
  const [priority, setPriority] = useState('')
  const [assignments, setAssignments] = useState({})

  const [teamForm, setTeamForm] = useState({
    username: '',
    full_name: '',
    email: '',
    phone_number: '',
    password: '',
  })

  const [teamMessage, setTeamMessage] = useState('')
  const [teamError, setTeamError] = useState('')
  const [savingTeam, setSavingTeam] = useState(false)

  const loadDashboard = async () => {
    try {
      const params = new URLSearchParams()

      if (search) params.set('search', search)
      if (county) params.set('county', county)
      if (category) params.set('category', category)
      if (priority) params.set('priority', priority)

      const response = await fetch(
        `/api/admin/dashboard/?${params.toString()}`,
        { credentials: 'include' }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Unable to load dashboard.')
      }

      setDashboard({
        ...data,
        teams: Array.isArray(data.teams) ? data.teams : [],
      })

      setError('')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDashboard()
  }, [search, county, category, priority])

  const handleAssignment = async (reportId) => {
    const teamId = assignments[reportId]

    if (!teamId) {
      alert('Please select a response team.')
      return
    }

    try {
      const response = await fetch(
        `/api/admin/assign-report/${reportId}/`,
        {
          method: 'POST',
          credentials: 'include',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken(),
          },
          body: JSON.stringify({ team_id: teamId }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Unable to assign report.')
      }

      await loadDashboard()

      setAssignments(previous => {
        const updated = { ...previous }
        delete updated[reportId]
        return updated
      })

      alert('Report assigned successfully.')
    } catch (err) {
      alert(err.message)
    }
  }

  const handleTeamChange = (e) => {
    setTeamForm({
      ...teamForm,
      [e.target.name]: e.target.value,
    })
  }

  const createTeam = async (e) => {
    e.preventDefault()
    setTeamMessage('')
    setTeamError('')
    setSavingTeam(true)

    try {
      const response = await fetch('/api/admin/teams/create/', {
        method: 'POST',
        credentials: 'include',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCsrfToken(),
        },
        body: JSON.stringify(teamForm),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Unable to create team account.')
      }

      setTeamMessage(data.message || 'Team account created successfully.')

      setTeamForm({
        username: '',
        full_name: '',
        email: '',
        phone_number: '',
        password: '',
      })

      await loadDashboard()
    } catch (err) {
      setTeamError(err.message)
    } finally {
      setSavingTeam(false)
    }
  }

  const deactivateTeam = async (teamId) => {
    if (!window.confirm('Deactivate this team account?')) return

    try {
      const response = await fetch(
        `/api/admin/teams/${teamId}/deactivate/`,
        {
          method: 'PATCH',
          credentials: 'include',
          headers: {
            'X-CSRFToken': getCsrfToken(),
          },
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Unable to deactivate account.')
      }

      await loadDashboard()
    } catch (err) {
      alert(err.message)
    }
  }

  const logout = async () => {
    try {
      await fetch('/logout/', {
        method: 'POST',
        credentials: 'include',
        headers: {
          'X-CSRFToken': getCsrfToken(),
        },
      })
    } finally {
      navigate('/admin/login')
    }
  }

  const formatDate = (date) => {
    if (!date) return '—'

    return new Date(date).toLocaleDateString('en-KE', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
    })
  }

  if (loading) {
    return <div className="admin-loading">Loading Admin Dashboard...</div>
  }

  if (error) {
    return (
      <div className="admin-error">
        <p>{error}</p>
        <button onClick={() => {
          setLoading(true)
          loadDashboard()
        }}>
          Try Again
        </button>
      </div>
    )
  }

  if (!dashboard) return null

  const stats = dashboard.statistics
  const teams = dashboard.teams || []

  const navigationItems = [
    { id: 'dashboard', label: 'Dashboard', icon: '▦' },
    { id: 'reports', label: 'Community Reports', icon: '▤' },
    { id: 'teams', label: 'Team Management', icon: '♙' },
    { id: 'map', label: 'Reports Map', icon: '⌖' },
  ]

  return (
    <div className="admin-layout">

      <aside className="admin-sidebar">
        <h2>Mtaa<span>Care</span></h2>

        <p className="admin-sidebar-label">MAIN MENU</p>

        <nav>
          {navigationItems.map(item => (
            <button
              type="button"
              key={item.id}
              className={activeSection === item.id ? 'active' : ''}
              onClick={() => setActiveSection(item.id)}
            >
              <span className="admin-nav-icon">{item.icon}</span>
              {item.label}
            </button>
          ))}
        </nav>

        <button className="admin-logout" onClick={logout}>
          <span className="admin-nav-icon">↪</span>
          Logout
        </button>
      </aside>

      <main className="admin-main">

        <header className="admin-topbar">
          <div>
            <h2>
              {navigationItems.find(item => item.id === activeSection)?.label}
            </h2>
            <p>Administrator workspace</p>
          </div>

          <div className="admin-user">
            <span className="admin-user-avatar">
              {dashboard.administrator?.charAt(0)?.toUpperCase() || 'A'}
            </span>
            <span>{dashboard.administrator}</span>
          </div>
        </header>

        {/* DASHBOARD OVERVIEW */}
        {activeSection === 'dashboard' && (
          <section className="admin-section">

            <h1>Welcome, {dashboard.administrator}</h1>

            <p className="admin-intro">
              Monitor community reports and response activities.
            </p>

            <div className="admin-stats">
              {[
                ['Total Reports', stats.total_reports],
                ['Submitted', stats.submitted_reports],
                ['Under Review', stats.reviewing_reports],
                ['Assigned', stats.assigned_reports],
                ['In Progress', stats.in_progress_reports],
                ['Resolved', stats.resolved_reports],
                ['Urgent', stats.urgent_reports],
              ].map(([label, value]) => (
                <div className="admin-stat-card" key={label}>
                  <h3>{label}</h3>
                  <strong>{value}</strong>
                </div>
              ))}
            </div>

            <div className="admin-overview-panel">
              <h2>Community Monitoring</h2>
              <p>
                Use the sidebar to review reports, manage response teams
                and view reported community issues on the map.
              </p>

              <button onClick={() => setActiveSection('reports')}>
                View Community Reports
              </button>
            </div>

          </section>
        )}

        {/* COMMUNITY REPORTS */}
        {activeSection === 'reports' && (
          <section className="admin-section">

            <div className="admin-section-heading">
              <div>
                <h1>Community Reports</h1>
                <p>Review, monitor and assign reported community issues.</p>
              </div>

              <span className="admin-report-count">
                {dashboard.reports.length} reports
              </span>
            </div>

            <div className="admin-filters">
              <input
                type="search"
                placeholder="Search reports, residents or locations..."
                value={search}
                onChange={e => setSearch(e.target.value)}
              />

              <select value={county} onChange={e => setCounty(e.target.value)}>
                <option value="">All Counties</option>
                {dashboard.counties.map(item => (
                  <option key={item} value={item}>{item}</option>
                ))}
              </select>

              <select value={category} onChange={e => setCategory(e.target.value)}>
                <option value="">All Categories</option>
                {[
                  ['ROAD', 'Road Damage'],
                  ['WATER', 'Water Supply'],
                  ['WASTE', 'Garbage and Waste'],
                  ['DRAINAGE', 'Blocked Drainage'],
                  ['POWER', 'Power Outage'],
                  ['OTHER', 'Other'],
                ].map(([value, label]) => (
                  <option key={value} value={value}>{label}</option>
                ))}
              </select>

              <select value={priority} onChange={e => setPriority(e.target.value)}>
                <option value="">All Priorities</option>
                {['LOW', 'MEDIUM', 'HIGH', 'URGENT'].map(item => (
                  <option key={item} value={item}>{item}</option>
                ))}
              </select>
            </div>

            <div className="admin-table-card">
              <div className="admin-table-heading">
                <div>
                  <h3>All Community Reports</h3>
                  <p>Review report details and manage team assignments.</p>
                </div>
              </div>

              <div className="admin-table-wrapper">
                <table className="admin-table">
                  <thead>
                    <tr>
                      <th>#</th>
                      <th>Report Details</th>
                      <th>Resident</th>
                      <th>Location</th>
                      <th>Status</th>
                      <th>Priority</th>
                      <th>Assigned Team</th>
                      <th>Assign</th>
                      <th>Date Reported</th>
                    </tr>
                  </thead>

                  <tbody>
                    {dashboard.reports.length === 0 ? (
                      <tr>
                        <td colSpan="9" className="admin-empty">
                          No reports found.
                        </td>
                      </tr>
                    ) : (
                      dashboard.reports.map((report, index) => (
                        <tr key={report.id}>
                          <td className="admin-row-number">
                            {index + 1}
                          </td>

                          <td className="admin-report-title">
                            <strong>{report.title}</strong>
                            <small>{report.category_display}</small>
                          </td>

                          <td>{report.resident}</td>

                          <td>{report.county || '—'}</td>

                          <td>
                            <span className={`admin-status status-${report.status.toLowerCase()}`}>
                              {report.status_display}
                            </span>
                          </td>

                          <td>
                            <span className={`admin-priority priority-${report.priority.toLowerCase()}`}>
                              {report.priority_display}
                            </span>
                          </td>

                          <td className="admin-assigned-team">
                            {report.assigned_to || 'Not assigned'}
                          </td>

                          <td>
                            <div className="admin-assign-control">
                              <select
                                value={
                                  assignments[report.id] ??
                                  report.assigned_to_id ??
                                  ''
                                }
                                onChange={e => setAssignments({
                                  ...assignments,
                                  [report.id]: e.target.value,
                                })}
                              >
                                <option value="">Select team</option>

                                {teams.map(team => (
                                  <option key={team.id} value={team.id}>
                                    {team.username} - {team.full_name}
                                  </option>
                                ))}
                              </select>

                              <button
                                type="button"
                                onClick={() => handleAssignment(report.id)}
                              >
                                Assign
                              </button>
                            </div>
                          </td>

                          <td className="admin-date">
                            {formatDate(report.created_at)}
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>

          </section>
        )}

        {/* TEAM MANAGEMENT */}
        {activeSection === 'teams' && (
          <section className="admin-section">

            <h1>Team Management</h1>
            <p className="admin-intro">
              Create and manage response team accounts.
            </p>

            <div className="admin-team-grid">

              <form className="admin-team-form" onSubmit={createTeam}>
                <h3>Create Response Team Account</h3>

                {teamMessage && <p className="admin-success">{teamMessage}</p>}
                {teamError && <p className="admin-form-error">{teamError}</p>}

                <label>Full Name</label>
                <input
                  name="full_name"
                  value={teamForm.full_name}
                  onChange={handleTeamChange}
                  required
                />

                <label>Username</label>
                <input
                  name="username"
                  value={teamForm.username}
                  onChange={handleTeamChange}
                  required
                />

                <label>Email</label>
                <input
                  type="email"
                  name="email"
                  value={teamForm.email}
                  onChange={handleTeamChange}
                />

                <label>Phone Number</label>
                <input
                  name="phone_number"
                  value={teamForm.phone_number}
                  onChange={handleTeamChange}
                />

                <label>Temporary Password</label>
                <input
                  type="password"
                  name="password"
                  value={teamForm.password}
                  onChange={handleTeamChange}
                  required
                  minLength="8"
                />

                <button type="submit" disabled={savingTeam}>
                  {savingTeam ? 'Creating...' : 'Create Team Account'}
                </button>
              </form>

              <div className="admin-team-list">
                <h3>Active Response Teams</h3>

                {teams.length === 0 ? (
                  <p>No active response teams yet.</p>
                ) : (
                  teams.map(team => (
                    <div className="admin-team-item" key={team.id}>
                      <div>
                        <strong>{team.full_name}</strong>
                        <small>{team.username}</small>
                      </div>

                      <button
                        type="button"
                        onClick={() => deactivateTeam(team.id)}
                      >
                        Deactivate
                      </button>
                    </div>
                  ))
                )}
              </div>

            </div>
          </section>
        )}

        {/* REPORTS MAP */}
        {activeSection === 'map' && (
          <section className="admin-section">

            <h1>Reports Map</h1>
            <p className="admin-intro">
              View community reports with available location coordinates.
            </p>

            <div className="admin-map-card">
              <div className="admin-table-heading">
                <div>
                  <h3>Community Issue Locations</h3>
                  <p>
                    {dashboard.map_reports.length} reports with GPS coordinates
                  </p>
                </div>
              </div>

              <div className="admin-map">
                <MapContainer
                  center={[0.5, 37.9]}
                  zoom={6}
                  scrollWheelZoom={true}
                  style={{ height: '480px', width: '100%' }}
                >
                  <TileLayer
                    attribution='&copy; OpenStreetMap contributors'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                  />

                  {dashboard.map_reports.map((report, index) => (
                    <Marker
                      key={`${report.title}-${index}`}
                      position={[
                        Number(report.latitude),
                        Number(report.longitude),
                      ]}
                    >
                      <Popup>
                        <strong>{report.title}</strong>
                        <br />
                        {report.category}
                        <br />
                        Status: {report.status}
                        <br />
                        Priority: {report.priority}
                      </Popup>
                    </Marker>
                  ))}
                </MapContainer>
              </div>
            </div>

            <p className="admin-map-note">
              Reports without saved GPS coordinates cannot appear on the map.
            </p>

          </section>
        )}

      </main>
    </div>
  )
}

export default AdminDashboard

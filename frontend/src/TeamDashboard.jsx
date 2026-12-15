
import { useEffect, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import './App.css'

const statuses = [
  ['SUBMITTED', 'Submitted'],
  ['REVIEWING', 'Under Review'],
  ['ASSIGNED', 'Assigned'],
  ['IN_PROGRESS', 'In Progress'],
  ['RESOLVED', 'Resolved'],
  ['REJECTED', 'Rejected'],
]

const priorities = [
  ['LOW', 'Low'],
  ['MEDIUM', 'Medium'],
  ['HIGH', 'High'],
  ['URGENT', 'Urgent'],
]

function TeamDashboard() {
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [user, setUser] = useState(null)
  const [searchParams, setSearchParams] = useSearchParams()
  const navigate = useNavigate()

  const selectedStatus = searchParams.get('status') || ''
  const selectedPriority = searchParams.get('priority') || ''

  useEffect(() => {
    async function loadReports() {
      try {
        const response = await fetch('/api/reports/team/my-reports/', {
          credentials: 'include',
        })

        if (response.status === 401 || response.status === 403) {
          navigate('/team-login')
          return
        }

        if (!response.ok) throw new Error('Unable to load assigned reports.')

        const data = await response.json()
        setReports(data)

        setUser({
          full_name: 'Response Team',
        })
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }

    loadReports()
  }, [navigate])

  async function handleLogout() {
    try {
      await fetch('/logout/', {
        method: 'POST',
        credentials: 'include',
        headers: {
          'X-CSRFToken': getCookie('csrftoken'),
        },
      })
    } finally {
      navigate('/team-login')
    }
  }

  function getCookie(name) {
    const cookie = document.cookie.split(';')
      .find(item => item.trim().startsWith(`${name}=`))
    return cookie ? decodeURIComponent(cookie.split('=')[1]) : ''
  }

  function filterReports(type, value) {
    const params = new URLSearchParams(searchParams)
    if (params.get(type) === value) {
      params.delete(type)
    } else {
      params.set(type, value)
    }
    setSearchParams(params)
  }

  const filteredReports = reports.filter(report =>
    (!selectedStatus || report.status === selectedStatus) &&
    (!selectedPriority || report.priority === selectedPriority)
  )

  const statusCount = status =>
    reports.filter(report => report.status === status).length

  const priorityCount = priority =>
    reports.filter(report => report.priority === priority).length

  if (loading) return <div className="dashboard-loading">Loading team dashboard...</div>

  return (
    <div className="team-dashboard">
      <aside className="team-sidebar">
        <div className="team-logo">
          <Link to="/">Mtaa<span>Care</span></Link>
        </div>

        <h3>Dashboard</h3>
        <button
          className={`team-nav ${!selectedStatus && !selectedPriority ? 'active' : ''}`}
          onClick={() => setSearchParams({})}
        >
          All Assigned Reports <span>{reports.length}</span>
        </button>

        <h3>Report Status</h3>
        {statuses.map(([value, label]) => (
          <button
            key={value}
            className={`team-nav ${selectedStatus === value ? 'active' : ''}`}
            onClick={() => filterReports('status', value)}
          >
            {label} <span>{statusCount(value)}</span>
          </button>
        ))}

        <h3>Priority Rank</h3>
        {priorities.map(([value, label]) => (
          <button
            key={value}
            className={`team-nav ${selectedPriority === value ? 'active' : ''}`}
            onClick={() => filterReports('priority', value)}
          >
            {label} <span>{priorityCount(value)}</span>
          </button>
        ))}
      </aside>

      <main className="team-main">
        <header className="team-topbar">
          <h1>Response Team Dashboard</h1>
          <button onClick={handleLogout} className="team-logout">
            Logout
          </button>
        </header>

        <section className="team-welcome">
          <h2>Welcome, {user?.full_name}</h2>
          <p>Here are the community reports assigned to your team.</p>
        </section>

        {error && <p className="resident-error">{error}</p>}

        <section className="team-summary">
          <div className="team-summary-card">
            <p>Assigned Reports</p>
            <h2>{reports.length}</h2>
          </div>
          <div className="team-summary-card">
            <p>Team Workspace</p>
            <h2>Active</h2>
          </div>
        </section>

        <section>
          <h2>My Assigned Reports</h2>

          {filteredReports.length === 0 ? (
            <div className="team-empty">
              <h3>No reports found.</h3>
              <p>Assigned community reports will appear here.</p>
            </div>
          ) : filteredReports.map(report => (
            <article className="team-report-card" key={report.report_id}>
              <div className="team-report-header">
                <h3>{report.title}</h3>
                <Link
                  to={`/team-report/${report.id || report.pk || report.report_id}`}
                  className="team-update-button"
                  state={{ report }}
                >
                  Update Report
                </Link>
              </div>

              <p><strong>Category:</strong> {report.category}</p>
              <p><strong>Description:</strong> {report.description}</p>
              <p><strong>Location:</strong> {report.county}, {report.ward}, {report.estate}</p>
              <p><strong>Status:</strong> {report.status}</p>
              <p><strong>Priority:</strong> {report.priority}</p>

              <div className="team-ai-details">
                <h4>AI Assessment</h4>
                <p><strong>AI Category:</strong> {report.ai_category || 'Not available'}</p>
                <p><strong>AI Urgency:</strong> {report.ai_urgency || 'Not available'}</p>
                <p><strong>Explanation:</strong> {report.ai_analysis || 'Not available'}</p>
              </div>

              <p><strong>Created:</strong> {new Date(report.created_at).toLocaleString()}</p>
              <p><strong>Last Updated:</strong> {new Date(report.updated_at).toLocaleString()}</p>
            </article>
          ))}
        </section>
      </main>
    </div>
  )
}

export default TeamDashboard


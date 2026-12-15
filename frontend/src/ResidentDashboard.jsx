
import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import './App.css'

function ResidentDashboard() {
  const [reports, setReports] = useState([])
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const navigate = useNavigate()

  useEffect(() => {
    async function loadDashboard() {
      try {
        const response = await fetch('/api/reports/my-reports/', {
          credentials: 'include',
        })

        if (response.status === 401 || response.status === 403) {
          navigate('/resident-login')
          return
        }

        if (!response.ok) {
          throw new Error('Unable to load your reports.')
        }

        const data = await response.json()
        setReports(data)

        const userResponse = await fetch('/api/resident/profile/', {
          credentials: 'include',
        })

        if (userResponse.ok) {
          const userData = await userResponse.json()
          setUser(userData)
        }
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }

    loadDashboard()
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

      navigate('/resident-login')
    } catch {
      setError('Unable to log out. Please try again.')
    }
  }

  function getCookie(name) {
    const cookies = document.cookie.split(';')
    const cookie = cookies.find(item => item.trim().startsWith(`${name}=`))
    return cookie ? decodeURIComponent(cookie.split('=')[1]) : ''
  }

  const totalReports = reports.length
  const submitted = reports.filter(report => report.status === 'SUBMITTED').length
  const inProgress = reports.filter(report => report.status === 'IN_PROGRESS').length
  const resolved = reports.filter(report => report.status === 'RESOLVED').length

  if (loading) {
    return <div className="dashboard-loading">Loading your dashboard...</div>
  }

  return (
    <div className="resident-dashboard">
      <aside className="resident-sidebar">
        <div className="resident-logo">
          <Link to="/">Mtaa<span>Care</span></Link>
        </div>

        <h3>MENU</h3>

        <a href="#dashboard" className="resident-nav active">Dashboard</a>
        <a href="#my-reports" className="resident-nav">My Reports</a>
        <Link to="/resident-submit" className="resident-nav">Submit a Report</Link>
      </aside>

      <main className="resident-main" id="dashboard">
        <header className="resident-topbar">
          <h1>Resident Dashboard</h1>
          <button className="resident-logout" onClick={handleLogout}>
            Logout
          </button>
        </header>

        <section className="resident-welcome">
          <div>
            <h2>Welcome, {user?.full_name || 'Resident'}!</h2>
            <p className="resident-mtaa-id">
              Your MtaaCare ID: {user?.mtaa_id || 'Loading...'}
            </p>
            <p>Track the community issues you have reported.</p>
          </div>

          <Link to="/resident-submit" className="resident-primary-button">
            + Submit a New Report
          </Link>
        </section>

        {error && <p className="resident-error">{error}</p>}

        <section className="resident-summary">
          <div className="resident-summary-card">
            <p>Total Reports</p>
            <h3>{totalReports}</h3>
          </div>

          <div className="resident-summary-card">
            <p>Submitted</p>
            <h3>{submitted}</h3>
          </div>

          <div className="resident-summary-card">
            <p>In Progress</p>
            <h3>{inProgress}</h3>
          </div>

          <div className="resident-summary-card">
            <p>Resolved</p>
            <h3>{resolved}</h3>
          </div>
        </section>

        <section className="resident-reports" id="my-reports">
          <div className="resident-section-heading">
            <h2>My Reports</h2>
          </div>

          {reports.length === 0 ? (
            <div className="resident-empty">
              You have not submitted any reports yet.
            </div>
          ) : (
            reports.map(report => (
              <article className="resident-report-card" key={report.report_id}>
                <h3>{report.title}</h3>

                <p><strong>Category:</strong> {report.category}</p>
                <p>
                  <strong>Location:</strong> {report.county}, {report.ward}, {report.estate}
                </p>
                <p>
                  <strong>Status:</strong>{' '}
                  <span className="resident-status">{report.status}</span>
                </p>
                <p><strong>Priority:</strong> {report.priority}</p>

                <div className="resident-ai-assessment">
                  <h4>AI Assessment</h4>
                  <p><strong>AI Category:</strong> {report.ai_category || 'Not available'}</p>
                  <p><strong>AI Urgency:</strong> {report.ai_urgency || 'Not available'}</p>
                  <p><strong>Explanation:</strong> {report.ai_analysis || 'Not available'}</p>
                </div>

                <p>
                  <strong>Date submitted:</strong>{' '}
                  {new Date(report.created_at).toLocaleString()}
                </p>

                <hr />

                <h4>Progress Updates</h4>

                {report.updates?.length ? (
                  report.updates.map(update => (
                    <div className="resident-update" key={update.id}>
                      {!update.is_read && <strong>NEW UPDATE</strong>}
                      <p><strong>Status:</strong> {update.new_status}</p>
                      <p><strong>Update:</strong> {update.comment || 'No comment provided.'}</p>
                      <p><strong>Updated by:</strong> {update.updated_by_name}</p>
                      <p>
                        <strong>Date:</strong>{' '}
                        {new Date(update.created_at).toLocaleString()}
                      </p>
                    </div>
                  ))
                ) : (
                  <p>No progress updates yet. Check back later.</p>
                )}
              </article>
            ))
          )}
        </section>
      </main>
    </div>
  )
}

export default ResidentDashboard



import { useState } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom'
import './App.css'

const statusOptions = [
  ['REVIEWING', 'Under Review'],
  ['IN_PROGRESS', 'In Progress'],
  ['RESOLVED', 'Resolved'],
  ['REJECTED', 'Rejected'],
]

function TeamReportUpdate() {
  const { id } = useParams()
  const { state } = useLocation()
  const report = state?.report
  const navigate = useNavigate()

  const [status, setStatus] = useState(report?.status || 'IN_PROGRESS')
  const [comment, setComment] = useState('')
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  async function handleUpdate(event) {
    event.preventDefault()
    setError('')
    setSaving(true)

    try {
      const response = await fetch(`/api/reports/${id}/status/`, {
        method: 'PATCH',
        credentials: 'include',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCookie('csrftoken'),
        },
        body: JSON.stringify({ status, comment }),
      })

      const data = await response.json()

      if (!response.ok) {
        setError(data.detail || 'Unable to update report.')
        return
      }

      navigate('/team-dashboard')
    } catch {
      setError('Unable to connect to the server.')
    } finally {
      setSaving(false)
    }
  }

  function getCookie(name) {
    const cookie = document.cookie.split(';')
      .find(item => item.trim().startsWith(`${name}=`))
    return cookie ? decodeURIComponent(cookie.split('=')[1]) : ''
  }

  return (
    <div className="team-update-page">
      <nav className="navbar">
        <Link to="/team-dashboard" className="brand">
          Mtaa<span>Care</span>
        </Link>
        <Link to="/team-dashboard" className="secondary-btn">
          Back to Dashboard
        </Link>
      </nav>

      <main className="team-update-container">
        <p className="eyebrow">RESPONSE TEAM WORKSPACE</p>
        <h1>Update Community Report</h1>

        {report && (
          <div className="team-update-report">
            <h2>{report.title}</h2>
            <p><strong>Category:</strong> {report.category}</p>
            <p><strong>Location:</strong> {report.county}, {report.ward}, {report.estate}</p>
            <p><strong>Current status:</strong> {report.status}</p>
          </div>
        )}

        <form className="team-update-form" onSubmit={handleUpdate}>
          <label htmlFor="report-status">New Status</label>
          <select
            id="report-status"
            value={status}
            onChange={event => setStatus(event.target.value)}
            required
          >
            {statusOptions.map(([value, label]) => (
              <option key={value} value={value}>{label}</option>
            ))}
          </select>

          <label htmlFor="report-comment">Progress Comment</label>
          <textarea
            id="report-comment"
            rows="5"
            value={comment}
            onChange={event => setComment(event.target.value)}
            placeholder="Describe the action taken or progress made..."
          />

          {error && <p className="form-error">{error}</p>}

          <button type="submit" className="primary-btn" disabled={saving}>
            {saving ? 'Saving...' : 'Save Update'}
          </button>
        </form>
      </main>
    </div>
  )
}

export default TeamReportUpdate

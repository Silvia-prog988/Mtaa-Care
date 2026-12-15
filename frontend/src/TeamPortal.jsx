
import { Link } from 'react-router-dom'
import './App.css'

function TeamPortal() {
  return (
    <div className="access-page">
      <nav className="navbar">
        <Link to="/" className="brand">
          Mtaa<span>Care</span>
        </Link>
      </nav>

      <main className="access-container">
        <div className="access-heading">
          <p className="eyebrow">MTAA CARE WORKSPACE</p>
          <h1>Response Team Portal</h1>
          <p>Manage assigned community reports and support their resolution.</p>
        </div>

        <div className="access-card">
          <h2>Response Team Access</h2>
          <p>Sign in to view and manage reports assigned to your team.</p>

          <Link to="/team-login" className="primary-btn">
            Team Login
          </Link>
        </div>
      </main>
    </div>
  )
}

export default TeamPortal

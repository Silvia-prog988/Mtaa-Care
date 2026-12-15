import { Link } from 'react-router-dom'
import './App.css'

const LOGIN_URL = '/resident-login'
const REGISTER_URL = '/resident-register'

function ResidentAccess() {
  return (
    <div className="access-page">

      <nav className="navbar">
       <Link to="/" className="brand">
           Mtaa<span>Care</span>
       </Link>

       <Link to="/" className="secondary-btn">
         Back to Home
       </Link>
        
      </nav>

      <main className="access-container">

        <div className="access-heading">
          <p className="eyebrow">RESIDENT PORTAL</p>

          <h1>Welcome to MtaaCare</h1>

          <p>
            Your community matters. Sign in to manage your reports
            or create an account to get started.
          </p>
        </div>

        <div className="access-options">

          <div className="access-card">
            <div className="access-icon">👋</div>

            <h2>Welcome Back!</h2>

            <p>
              Already have a MtaaCare account? Sign in to report
              issues and follow the progress of your submissions.
            </p>

            <Link to={LOGIN_URL} className="primary-btn">
                Resident Login
            </Link>
          </div>

          <div className="access-card">
            <div className="access-icon">🏘️</div>

            <h2>Join MtaaCare</h2>

            <p>
              New to MtaaCare? Create your resident account and
              become part of the movement for better communities.
            </p>

            <Link to={REGISTER_URL} className="primary-btn">
              Create Account
           </Link>
        
          </div>

        </div>

      </main>

      <footer>
        <strong>MtaaCare</strong> — Report • Resolve • Thrive
        <p>Community reporting for better neighbourhoods.</p>
      </footer>

    </div>
  )
}

export default ResidentAccess

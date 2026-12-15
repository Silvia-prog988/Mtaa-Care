
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import './App.css'

function TeamLogin() {
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  async function handleLogin(event) {
    event.preventDefault()
    setError('')
    setLoading(true)

    const formData = new FormData(event.currentTarget)

    try {
      const response = await fetch('/api/team/login/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({
          identifier: formData.get('identifier'),
          password: formData.get('password'),
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        setError(data.error || 'Login failed.')
        return
      }

      navigate('/team-dashboard')
    } catch {
      setError('Unable to connect to the server.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="access-page">
      <nav className="navbar">
        <Link to="/" className="brand">
          Mtaa<span>Care</span>
        </Link>
        <Link to="/team-portal" className="secondary-btn">Back</Link>
      </nav>

      <main className="access-container">
        <div className="access-heading">
          <p className="eyebrow">RESPONSE TEAM PORTAL</p>
          <h1>Team Login</h1>
          <p>Sign in to manage your assigned community reports.</p>
        </div>

        <div className="access-card login-card">
          <form onSubmit={handleLogin}>
            <label htmlFor="team-identifier">Email or Phone Number</label>
            <input
              id="team-identifier"
              name="identifier"
              type="text"
              placeholder="Enter your email or phone"
              required
            />

            <label htmlFor="team-password">Password</label>
            <input
              id="team-password"
              name="password"
              type={showPassword ? 'text' : 'password'}
              placeholder="Enter your password"
              required
            />

            <label className="show-password-checkbox">
              <input
                type="checkbox"
                checked={showPassword}
                onChange={(e) => setShowPassword(e.target.checked)}
              />
              Show password
            </label>

            {error && <p className="form-error">{error}</p>}

            <button
              type="submit"
              className="primary-btn"
              disabled={loading}
            >
              {loading ? 'Signing In...' : 'Sign In'}
            </button>
          </form>
        </div>
      </main>
    </div>
  )
}

export default TeamLogin

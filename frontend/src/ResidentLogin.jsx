
import { useState } from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import './App.css'

function ResidentLogin() {
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const navigate = useNavigate()
  const location = useLocation()

  const registrationSuccess = location.state?.registrationSuccess
  const mtaaId = location.state?.mtaaId

  async function handleLogin(event) {
    event.preventDefault()
    setError('')
    setLoading(true)

    const formData = new FormData(event.currentTarget)

    const loginData = {
      identifier: formData.get('identifier'),
      password: formData.get('password'),
    }

    try {
      const response = await fetch('/api/resident/login/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify(loginData),
      })

      const data = await response.json()

      if (!response.ok) {
        setError(data.error || 'Login failed. Please try again.')
        return
      }

      navigate('/resident-dashboard', { replace: true })
    } catch (err) {
      setError('Unable to connect to the server. Please try again.')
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

        <Link to="/resident-access" className="secondary-btn">
          Back
        </Link>
      </nav>

      <main className="access-container">
        <div className="access-heading">
          <p className="eyebrow">RESIDENT PORTAL</p>
          <h1>Welcome Back</h1>
          <p>Sign in to access your MtaaCare account.</p>
        </div>

        <div className="access-card login-card">

          {registrationSuccess && (
            <p className="success-message">
              Account created successfully! Your Mtaa ID is: <strong>{mtaaId}</strong>
              Please sign in.
            </p>
          )}

          <form onSubmit={handleLogin}>
            <label htmlFor="username">Email or Phone Number</label>
            <input
              type="text"
              id="username"
              name="identifier"
              placeholder="Enter your email or phone number"
              required
            />

            <label htmlFor="password">Password</label>
            <input
              type={showPassword ? 'text' : 'password'}
              id="password"
              name="password"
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

            {error && (
              <p className="form-error" role="alert">
                {error}
              </p>
            )}

            <button
              type="submit"
              className="primary-btn"
              disabled={loading}
            >
              {loading ? 'Signing In...' : 'Sign In'}
            </button>
          </form>

          <p>
            Don't have an account?{' '}
            <Link to="/resident-register">Create Account</Link>
          </p>
        </div>
      </main>
    </div>
  )
}

export default ResidentLogin

import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import './App.css'

function ResidentRegister() {
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const navigate = useNavigate()

  async function handleRegister(event) {
    event.preventDefault()
    setError('')
    setLoading(true)

    const formData = new FormData(event.currentTarget)

    const userData = {
      full_name: formData.get('full_name'),
      phone_number: formData.get('phone_number'),
      email: formData.get('email'),
      password1: formData.get('password1'),
      password2: formData.get('password2'),
    }

    try {
      const response = await fetch('/api/resident/register/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(userData),
      })

      const data = await response.json()

      if (!response.ok) {
        if (data.errors) {
          const messages = Object.values(data.errors).flat()
          setError(messages.join(' '))
        } else {
          setError(data.detail || 'Registration failed. Please try again.')
        }
        return
      }

      navigate('/resident-login', {
        state: {
          registrationSuccess: true,
          mtaaId: data.mtaa_id,
        },
      })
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
          <p className="eyebrow">JOIN MTAA CARE</p>
          <h1>Create Your Account</h1>
          <p>Join your community and make your voice heard.</p>
        </div>

        <div className="access-card login-card">
          <form onSubmit={handleRegister}>
            <label htmlFor="full-name">Full Name</label>
            <input
              type="text"
              id="full-name"
              name="full_name"
              placeholder="Enter your full name"
              required
            />

            <label htmlFor="phone">Phone Number</label>
            <input
              type="tel"
              id="phone"
              name="phone_number"
              placeholder="e.g. 0712345678"
              required
            />

            <label htmlFor="email">Email Address (Optional)</label>
            <input
              type="email"
              id="email"
              name="email"
              placeholder="Enter your email address"
            />

            <label htmlFor="register-password">Password</label>
            <input
              type={showPassword ? 'text' : 'password'}
              id="register-password"
              name="password1"
              placeholder="Create a password"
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

            <label htmlFor="confirm-password">Confirm Password</label>
            <input
              type={showConfirmPassword ? 'text' : 'password'}
              id="confirm-password"
              name="password2"
              placeholder="Confirm your password"
              required
            />

            <label className="show-password-checkbox">
              <input
                type="checkbox"
                checked={showConfirmPassword}
                onChange={(e) => setShowConfirmPassword(e.target.checked)}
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
              {loading ? 'Creating Account...' : 'Create Account'}
            </button>
          </form>

          <p>
            Already have an account?{' '}
            <Link to="/resident-login">Sign In</Link>
          </p>
        </div>
      </main>
    </div>
  )
}

export default ResidentRegister

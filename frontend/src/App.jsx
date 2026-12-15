import { Link, Routes, Route } from 'react-router-dom'
import ResidentAccess from './ResidentAccess'
import ResidentLogin from './ResidentLogin'
import ResidentRegister from './ResidentRegister'
import ResidentDashboard from './ResidentDashboard'
import TeamLogin from './TeamLogin'
import TeamDashboard from './TeamDashboard'
import TeamReportUpdate from './TeamReportUpdate'
import TeamPortal from './TeamPortal'
import AdminDashboard from './AdminDashboard'
import AdminLogin from './AdminLogin'
import ResidentSubmit from './ResidentSubmit'
import './App.css'
const RESIDENT_LOGIN = 'http://127.0.0.1:8000/resident/login/'

function LandingPage() {
  return (
    <div className="app">

      {/* Navigation */}
      <nav className="navbar">
        <a href="#home" className="brand">
          Mtaa<span>Care</span>
        </a>

        <div className="nav-links">
          <a href="#home">Home</a>
          <a href="#about">About Us</a>
          <a href="#how-it-works">How It Works</a>

         <Link to="/resident-access" className="login-btn">
             Resident Login
         </Link>
        
        </div>
      </nav>

      <main>

        {/* Hero Section */}
        <section className="hero-section" id="home">

          <div className="hero-content">
            <p className="eyebrow">
              COMMUNITY REPORTING PLATFORM
            </p>

            <h1>
              Building Better Communities, <span>Together.</span>
            </h1>

            <p className="hero-description">
              MtaaCare empowers residents to report community challenges,
              follow their progress and connect with the teams working
              towards solutions.
            </p>

            <div className="hero-actions">
              <Link to="/resident-access" className="primary-btn">
                  Report an Issue
              </Link>

              <a href="#about" className="secondary-btn">
                Learn More
              </a>
            </div>
          </div>

          <div className="hero-card">
            <div className="card-icon">🏘️</div>

            <h2>Your Community Matters</h2>

            <p>
              From damaged roads to water shortages, your reports
              help bring community challenges to attention.
            </p>

            <div className="card-footer">
              Report • Resolve • Thrive
            </div>
          </div>

        </section>

        {/* About Section */}
        <section className="about-section" id="about">
          <p className="eyebrow">ABOUT MTAA CARE</p>

          <h2>Making Community Reporting Easier</h2>

          <p>
            MtaaCare is a web-based platform that connects residents,
            administrators and response teams. It supports the reporting,
            assessment, assignment and tracking of local community issues.
          </p>

          <a href="#how-it-works" className="secondary-btn">
            Discover How It Works
          </a>
        </section>

        {/* How It Works */}
        <section className="works-section" id="how-it-works">
          <p className="eyebrow">THE PROCESS</p>

          <h2>How MtaaCare Works</h2>

          <div className="steps">

            <article>
              <span>01</span>
              <h3>Report</h3>
              <p>
                Residents submit community issues with descriptions and locations.
              </p>
            </article>

            <article>
              <span>02</span>
              <h3>Assess</h3>
              <p>
                AI-assisted classification suggests the issue category and urgency.
              </p>
            </article>

            <article>
              <span>03</span>
              <h3>Assign</h3>
              <p>
                Administrators review reports and assign response teams.
              </p>
            </article>

            <article>
              <span>04</span>
              <h3>Track</h3>
              <p>
                Teams update progress while residents follow their reports.
              </p>
            </article>

          </div>
        </section>

        {/* Call to Action */}
        <section className="callout">
          <h2>Your Voice Can Make a Difference.</h2>

          <p>
            Help make your community better by reporting an issue today.
          </p>

          <Link to="/resident-access" className="primary-btn">
             Get Started
          </Link>
        </section>

      </main>

      {/* Footer */}
      <footer>
        <strong>MtaaCare</strong> — Report • Resolve • Thrive
        <p>Community reporting for better neighbourhoods.</p>

        <a href="#home">Back to Top ↑</a>
      </footer>

    </div>
  )
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/resident-access" element={<ResidentAccess />} />
      <Route path="/resident-login" element={<ResidentLogin />} />
      <Route path="/resident-register" element={<ResidentRegister />} />
      <Route path="/resident-dashboard" element={<ResidentDashboard />} />
      <Route path="/resident-submit" element={<ResidentSubmit />}/>
      <Route path="/team-login" element={<TeamLogin />} />
      <Route path="/team-dashboard" element={<TeamDashboard />} />
      <Route path="/team-report/:id" element={<TeamReportUpdate />} />
      <Route path="/team-portal" element={<TeamPortal />} />
      <Route path="/admin/dashboard" element={<AdminDashboard />} />
      <Route path="/admin/login" element={<AdminLogin />} />
    </Routes>
  )
}

export default App



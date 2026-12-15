
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'

function ResidentSubmit() {
    const navigate = useNavigate()

    const [counties, setCounties] = useState([])
    const [constituencies, setConstituencies] = useState([])
    const [wards, setWards] = useState([])

    const [loading, setLoading] = useState(true)
    const [submitting, setSubmitting] = useState(false)
    const [category, setCategory] = useState('')
    const [error, setError] = useState('')
    const [success, setSuccess] = useState('')

    useEffect(() => {
        const loadCounties = async () => {
            try {
                const response = await fetch(
                    '/api/resident/reports/submit/',
                    {
                        method: 'GET',
                        credentials: 'include',
                        headers: {
                            'Accept': 'application/json',
                        },
                    }
                )

                const data = await response.json().catch(() => ({}))

                if (response.status === 401 || response.status === 403) {
                    navigate('/resident-login')
                    return
                }

                if (!response.ok) {
                    throw new Error(
                        data.error || `Could not load counties. Server returned ${response.status}.`
                    )
                }

                setCounties(data.counties || [])
            } catch (err) {
                setError(err.message || 'Unable to load location data.')
            } finally {
                setLoading(false)
            }
        }

        loadCounties()
    }, [navigate])

    const handleCountyChange = async (event) => {
        const countyId = event.target.value

        setConstituencies([])
        setWards([])
        setError('')

        if (!countyId) return

        try {
            const response = await fetch(
                `/locations/constituencies/?county_id=${countyId}`,
                { credentials: 'include' }
            )

            if (!response.ok) {
                throw new Error(`Could not load constituencies. Server returned ${response.status}.`)
            }

            const data = await response.json()
            setConstituencies(data)
        } catch (err) {
            setError(err.message)
        }
    }

    const handleConstituencyChange = async (event) => {
        const constituencyId = event.target.value

        setWards([])
        setError('')

        if (!constituencyId) return

        try {
            const response = await fetch(
                `/locations/wards/?constituency_id=${constituencyId}`,
                { credentials: 'include' }
            )

            if (!response.ok) {
                throw new Error(`Could not load wards. Server returned ${response.status}.`)
            }

            const data = await response.json()
            setWards(data)
        } catch (err) {
            setError(err.message)
        }
    }

    const getCsrfToken = () => {
        const cookie = document.cookie
            .split('; ')
            .find(row => row.startsWith('csrftoken='))

        return cookie
            ? decodeURIComponent(cookie.substring('csrftoken='.length))
            : ''
    }

    const handleSubmit = async (event) => {
        event.preventDefault()

        setError('')
        setSuccess('')
        setSubmitting(true)

        const formElement = event.currentTarget

        try {
            const csrfToken = getCsrfToken()

            if (!csrfToken) {
                throw new Error(
                    'CSRF token is missing. Please sign out, sign in again, and retry.'
                )
            }

            const formData = new FormData(formElement)

            const response = await fetch(
                '/api/resident/reports/submit/',
                {
                    method: 'POST',
                    credentials: 'include',
                    headers: {
                        'X-CSRFToken': csrfToken,
                        'Accept': 'application/json',
                    },
                    body: formData,
                }
            )

            const responseText = await response.text()

            let data = {}

            try {
                data = responseText ? JSON.parse(responseText) : {}
            } catch {
                data = {}
            }

            if (!response.ok) {
                if (data.errors) {
                    const messages = Object.entries(data.errors)
                        .map(([field, errors]) =>
                            `${field}: ${errors.map(item => item.message).join(', ')}`
                        )
                        .join('\n')

                    throw new Error(messages)
                }

                throw new Error(
                    data.error ||
                    `Server returned ${response.status}. ${responseText.slice(0, 400)}`
                )
            }

            setSuccess(data.message || 'Report submitted successfully!')

            formElement.reset()
            setCategory('')
            setConstituencies([])
            setWards([])

            setTimeout(() => {
                navigate('/resident-dashboard')
            }, 1500)

        } catch (err) {
            setError(err.message || 'Something went wrong.')
        } finally {
            setSubmitting(false)
        }
    }

    if (loading) {
        return <div className="resident-submit-page">Loading report form...</div>
    }

    return (
        <div className="resident-submit-page">
            <div className="resident-submit-container">

                <button
                    type="button"
                    onClick={() => navigate('/resident-dashboard')}
                >
                    ← Back to Dashboard
                </button>

                <h1>Submit a Community Report</h1>
                <p>
                    Report a problem in your community so the responsible team can address it.
                </p>

                {error && (
                    <div className="error-message" style={{ whiteSpace: 'pre-line' }}>
                        {error}
                    </div>
                )}

                {success && (
                    <div className="success-message">
                        {success}
                    </div>
                )}

                <form onSubmit={handleSubmit} encType="multipart/form-data">

                    <label>Report Category *</label>
                    <select
                        name="category"
                        value={category}
                        onChange={(e) => setCategory(e.target.value)}
                        required
                    >
                        <option value="">Choose a category</option>
                        <option value="ROAD">Roads</option>
                        <option value="WATER">Water</option>
                        <option value="WASTE">Waste Management</option>
                        <option value="DRAINAGE">Drainage</option>
                        <option value="POWER">Electricity</option>
                        <option value="OTHER">Other</option>
                    </select>

                    {category === 'OTHER' && (
                        <>
                            <label>Describe the Other Issue *</label>
                            <input
                                type="text"
                                name="other_issue"
                                required
                                placeholder="Describe the problem"
                            />
                        </>
                    )}

                    <label>Report Title *</label>
                    <input
                        type="text"
                        name="title"
                        required
                        placeholder="Example: Broken street light"
                    />

                    <label>Description *</label>
                    <textarea
                        name="description"
                        required
                        rows="5"
                        placeholder="Explain the problem and where it is happening..."
                    />

                    <label>Upload an Image (Optional)</label>
                    <input
                        type="file"
                        name="image"
                        accept="image/*"
                    />

                    <h3>Location Details</h3>

                    <label>County *</label>
                    <select
                        name="county_location"
                        required
                        onChange={handleCountyChange}
                        defaultValue=""
                    >
                        <option value="">Choose County</option>
                        {counties.map(county => (
                            <option key={county.id} value={county.id}>
                                {county.name}
                            </option>
                        ))}
                    </select>

                    <label>Constituency *</label>
                    <select
                        name="constituency_location"
                        required
                        onChange={handleConstituencyChange}
                        defaultValue=""
                    >
                        <option value="">Choose Constituency</option>
                        {constituencies.map(item => (
                            <option key={item.id} value={item.id}>
                                {item.name}
                            </option>
                        ))}
                    </select>

                    <label>Ward *</label>
                    <select
                        name="ward_location"
                        required
                        defaultValue=""
                    >
                        <option value="">Choose Ward</option>
                        {wards.map(item => (
                            <option key={item.id} value={item.id}>
                                {item.name}
                            </option>
                        ))}
                    </select>

                    <label>Estate / Area (Optional)</label>
                    <input
                        type="text"
                        name="estate"
                        placeholder="Enter estate or area"
                    />

                    <button type="submit" disabled={submitting}>
                        {submitting ? 'Submitting...' : 'Submit Report'}
                    </button>

                </form>
            </div>
        </div>
    )
}

export default ResidentSubmit

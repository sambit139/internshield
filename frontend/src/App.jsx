
import { useState } from 'react'
import {
  ShieldCheck,
  ShieldAlert,
  Search,
  ArrowRight,
  LockKeyhole,
  ScanSearch,
  FileText,
  Zap,
  CheckCircle2,
  Code2,
  ChevronRight,
  Sparkles,
} from 'lucide-react'
import './App.css'
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

function App() {
  const [offerText, setOfferText] = useState('')
  const [result, setResult] = useState(null)
const [loading, setLoading] = useState(false)
const [error, setError] = useState('')

async function handleAnalyze() {
  setLoading(true)
  setError('')
  setResult(null)

  try {
    const response = await fetch(`${API_BASE_URL}/analyze`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        offer_text: offerText,
      }),
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.detail || 'Analysis failed')
    }

    setResult(data)
  } catch (err) {
    setError(err.message || 'Unable to connect to the backend')
  } finally {
    setLoading(false)
  }
}
function handleReset() {
  setOfferText('')
  setResult(null)
  setError('')
  setLoading(false)
}

  return (
    <div className="app">
      <nav className="navbar">
        <a className="brand" href="#">
          <div className="brand-icon">
            <ShieldCheck size={23} />
          </div>
          <span>Intern<span className="brand-highlight">Shield</span></span>
        </a>

        <div className="nav-links">
          <a href="#analyzer">Analyzer</a>
          <a href="#how-it-works">How it works</a>
          <a href="#about">About</a>
        </div>

        <a
          className="github-link"
          href="https://github.com/sambit139/internshield"
          target="_blank"
          rel="noreferrer"
        >
          <Code2 size={17} />
          <span>GitHub</span>
        </a>
      </nav>

      <main>
        <section className="hero-section">
          <div className="status-pill">
            <span className="status-dot" />
            AI-POWERED OFFER ANALYSIS
          </div>

          <h1>
            Your next opportunity.
            <br />
            <span>Without the risk.</span>
          </h1>

          <p className="hero-description">
            Analyze internship and job offers for potential scams.
            Make informed decisions before you say yes.
          </p>

          <div className="trust-points">
            <span><LockKeyhole size={15} /> Privacy focused</span>
            <span><Zap size={15} /> AI-powered detection</span>
            <span><ShieldCheck size={15} /> Security first</span>
          </div>
        </section>

        <section className="analyzer-section" id="analyzer">
          <div className="section-heading">
            <div>
              <div className="eyebrow">THE ANALYZER</div>
              <h2>Check an offer</h2>
              <p>Paste the internship or job offer you want to verify.</p>
            </div>
            <div className="heading-icon">
              <ScanSearch size={25} />
            </div>
          </div>

          <div className="analyzer-card">
            <div className="input-label">
              <label htmlFor="offer">OFFER DETAILS</label>
              <span>Paste text below</span>
            </div>

            <textarea
              id="offer"
              value={offerText}
              onChange={(e) => setOfferText(e.target.value)}
              placeholder="Paste the complete internship or job offer here...

Include details such as:
• Company name and job description
• Salary or stipend information
• Application and selection process
• Any payment or document requests"
              maxLength={20000}
            />

            <div className="input-footer">
              <span>{offerText.length.toLocaleString()} / 20,000 characters</span>
              <span><LockKeyhole size={13} /> Your text is processed for analysis</span>
            </div>

<button
  className="analyze-button"
  type="button"
  disabled={offerText.trim().length < 10 || loading}
  onClick={handleAnalyze}
>
  {loading ? (
    <>Analyzing offer...</>
  ) : (
    <>
      <Search size={18} />
      Analyze offer
      <ArrowRight size={18} />
    </>
  )}
</button>

            <p className="input-disclaimer">
              <ShieldAlert size={14} />
              Analysis is advisory. Always independently verify an employer.
            </p>
          </div>
        </section>

{error && (
  <div className="error-message">
    <ShieldAlert size={18} />
    <span>{error}</span>
  </div>
)}

{result && (
  <section className="results-section">
<div className="results-heading">
  <div>
    <div className="eyebrow">ANALYSIS COMPLETE</div>
    <h2>Analysis results</h2>
    <p>Here is what InternShield found in this offer.</p>
  </div>

  <button
    className="reset-button"
    type="button"
    onClick={handleReset}
  >
    <Search size={16} />
    Analyze another offer
  </button>
</div>

    <div className={`risk-card ${result.risk_category}`}>
      <div>
        <span className="result-label">OVERALL RISK ASSESSMENT</span>
        <h3>
          {result.risk_category.replaceAll('_', ' ').toUpperCase()}
        </h3>
        <p>{result.explanation}</p>
      </div>
      <ShieldAlert size={35} />
    </div>


<div className="metrics-grid">
  <div className="metric-card">
    <span>ML fraud probability</span>
    <strong>
      {result.ml_fraud_probability_percent != null
        ? `${result.ml_fraud_probability_percent.toFixed(2)}%`
        : 'Unavailable'}
    </strong>
    <small>Estimated by the machine learning model</small>
  </div>

  <div className="metric-card">
    <span>ML classification threshold</span>
    <strong>
      {result.ml_threshold_percent != null
        ? `${result.ml_threshold_percent.toFixed(2)}%`
        : 'Unavailable'}
    </strong>
    <small>Cutoff used for the ML classification</small>
  </div>

  <div className="metric-card">
    <span>ML model decision</span>
    <strong className={result.ml_flagged ? 'decision-fraud' : 'decision-safe'}>
      {result.ml_flagged ? 'Flagged' : 'Not flagged'}
    </strong>
    <small>
      {result.ml_flagged
        ? 'Probability met or exceeded the threshold'
        : 'Probability was below the threshold'}
    </small>
  </div>
</div>


    <div className="result-details">
      <h3>Detection indicators</h3>
      {result.indicators.length > 0 ? (
        <ul>
          {result.indicators.map((indicator, index) => (
            <li key={index}>
              <ShieldAlert size={16} />
              {indicator}
            </li>
          ))}
        </ul>
      ) : (
        <p>No predefined warning indicators were detected.</p>
      )}
    </div>

    <div className="result-details">
      <h3>Recommended next steps</h3>
      <ul>
        {result.next_steps.map((step, index) => (
          <li key={index}>
            <CheckCircle2 size={16} />
            {step}
          </li>
        ))}
      </ul>
    </div>

    <p className="result-disclaimer">{result.disclaimer}</p>
  </section>
)}


        <section className="features-section" id="how-it-works">
          <div className="features-heading">
            <div className="eyebrow">BUILT FOR YOUR SAFETY</div>
            <h2>More confidence. Fewer risks.</h2>
            <p>Multiple signals help identify potentially fraudulent offers.</p>
          </div>

          <div className="feature-grid">
            <article className="feature-card">
              <div className="feature-icon blue">
                <Sparkles size={21} />
              </div>
              <h3>Machine learning</h3>
              <p>Text classification identifies patterns associated with fraudulent job postings.</p>
            </article>

            <article className="feature-card">
              <div className="feature-icon purple">
                <ScanSearch size={21} />
              </div>
              <h3>Risk indicators</h3>
              <p>Rule-based checks look for suspicious payment, credential, and urgency requests.</p>
            </article>

            <article className="feature-card">
              <div className="feature-icon green">
                <ShieldCheck size={21} />
              </div>
              <h3>Actionable guidance</h3>
              <p>Understand detected warning signs and the steps to take before proceeding.</p>
            </article>
          </div>
        </section>

        <section className="bottom-banner" id="about">
          <div className="banner-icon"><FileText size={22} /></div>
          <div>
            <h3>Stay informed. Stay protected.</h3>
            <p>Verify opportunities before sharing personal information or making payments.</p>
          </div>
          <ChevronRight className="banner-arrow" size={21} />
        </section>
      </main>

      <footer>
        <a className="footer-brand" href="#">
          <ShieldCheck size={18} /> InternShield
        </a>
        <span>Built to help job seekers identify suspicious opportunities.</span>
        <span className="footer-version">VERSION 1.0</span>
      </footer>
    </div>
  )
}

export default App

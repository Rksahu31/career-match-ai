import { useEffect, useState } from 'react'
import { BookOpen, Briefcase, ChartNoAxesCombined, FileText, LogIn, Save, Sparkles } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

const categories = ['', 'Data Analytics', 'Machine Learning', 'Backend Development', 'Frontend Development', 'DevOps']

async function api(path, method = 'GET', payload, token) {
  const response = await fetch('/api' + path, {
    method, headers: { ...(payload ? { 'Content-Type': 'application/json' } : {}), ...(token ? { Authorization: 'Bearer ' + token } : {}) },
    body: payload ? JSON.stringify(payload) : undefined,
  })
  const body = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(body.detail || 'Request failed')
  return body
}

function FormattedAnswer({ text }) {
  const clean = text.replace(/\s*#{2,4}\s+/g, '\n\n').replace(/\s+\* (?=\*\*|[A-Z])/g, '\n• ')
    .replace(/\s+(\d+\.\s+)(?=\*\*|[A-Z])/g, '\n$1')
  return <div className="answerText">{clean.split(/\n+/).filter(Boolean).map((line, index) =>
    <p key={index}>{line.split(/(\*\*[^*]+\*\*)/g).map((part, partIndex) =>
      part.startsWith('**') && part.endsWith('**')
        ? <strong key={partIndex}>{part.slice(2, -2)}</strong> : part)}</p>)}</div>
}

export default function App() {
  const [resume, setResume] = useState('')
  const [category, setCategory] = useState('')
  const [location, setLocation] = useState('')
  const [results, setResults] = useState(null)
  const [selected, setSelected] = useState(null)
  const [confirmed, setConfirmed] = useState(null)
  const [plan, setPlan] = useState([])
  const [planBuilt, setPlanBuilt] = useState(false)
  const [planExplanation, setPlanExplanation] = useState('')
  const [hours, setHours] = useState(5)
  const [question, setQuestion] = useState('What should I learn next?')
  const [advice, setAdvice] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [roadmapBusy, setRoadmapBusy] = useState(false)
  const [explainBusy, setExplainBusy] = useState(false)
  const [planHours, setPlanHours] = useState(5)
  const [assistantBusy, setAssistantBusy] = useState(false)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [token, setToken] = useState('')
  const [saved, setSaved] = useState([])
  const [progress, setProgress] = useState({})
  const [customDescription, setCustomDescription] = useState('')
  const [customTitle, setCustomTitle] = useState('Custom internship')
  const [customMatch, setCustomMatch] = useState(null)
  const [history, setHistory] = useState([])
  const [status, setStatus] = useState('')
  const [landing, setLanding] = useState(null)
  const [news, setNews] = useState([])
  const [resumes, setResumes] = useState([])

  useEffect(() => {
    api('/public/landing').then(data => { setLanding(data); setNews(data.news.items) }).catch(() => setLanding({ opportunities: [], news: { items: [] } }))
    api('/public/news').then(data => setNews(data.items)).catch(() => {})
  }, [])

  async function run() {
    if (!token) { setError('Sign in to analyze a resume.'); return }
    if (!resume.trim()) { setError('Paste or upload a resume first.'); return }
    setBusy(true); setError('')
    try {
      const result = await api('/recommendations', 'POST', {
        resume_text: resume, confirmed_skills: confirmed, category: category || null,
        location: location || null, top_k: 10, retrieval_mode: 'auto',
      }, token)
      setResults(result); setSelected(result.matches[0] || null); setPlan([]); setPlanBuilt(false); setPlanExplanation('')
    } catch (e) { setError(e.message) } finally { setBusy(false) }
  }

  async function upload(file) {
    if (!file) return
    if (!token) { setError('Sign in before uploading a resume.'); return }
    const type = file.name.toLowerCase().endsWith('.pdf') ? 'application/pdf' : file.name.toLowerCase().endsWith('.docx') ? 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' : 'text/plain'
    try {
      const response = await fetch('/api/resume/extract?filename=' + encodeURIComponent(file.name), { method: 'POST', headers: { 'Content-Type': type, Authorization: 'Bearer ' + token }, body: file })
      const body = await response.json()
      if (!response.ok) throw new Error(body.detail || 'Could not read file')
      setResume(body.text); setConfirmed(null); setError(''); setStatus('Resume uploaded and saved to your account.')
      setResumes(await api('/resumes', 'GET', undefined, token))
    } catch (e) { setError(e.message) }
  }

  async function auth(mode) {
    try {
      if (mode === 'register') await api('/auth/register', 'POST', { email, password })
      const session = await api('/auth/login', 'POST', { email, password })
      setToken(session.token); setError('')
      const [savedJobs, currentProgress, profile, previous, uploaded] = await Promise.all([
        api('/saved-jobs', 'GET', undefined, session.token),
        api('/progress', 'GET', undefined, session.token),
        api('/profile', 'GET', undefined, session.token),
        api('/history', 'GET', undefined, session.token),
        api('/resumes', 'GET', undefined, session.token),
      ])
      setSaved(savedJobs.map(job => job.id)); setProgress(currentProgress); setHistory(previous); setResumes(uploaded)
      setResume(profile.resume_text || '')
      setCategory(profile.preferred_category || '')
      setLocation(profile.location || '')
      setHours(profile.study_hours || 5)
      setConfirmed(profile.confirmed_skills?.length ? profile.confirmed_skills : null)
    } catch (e) { setError(e.message) }
  }

  async function saveSelected() {
    if (!token || !selected) return
    try {
      const id = selected.job.id
      const isSaved = saved.includes(id)
      await api('/saved-jobs/' + encodeURIComponent(id), isSaved ? 'DELETE' : 'PUT', undefined, token)
      setSaved(isSaved ? saved.filter(item => item !== id) : [...saved, id])
    } catch (e) { setError(e.message) }
  }

  async function buildRoadmap() {
    if (!selected) return
    setRoadmapBusy(true)
    setPlanExplanation('')
    try {
      const studyHours = Number(hours)
      const result = await api('/roadmap', 'POST', { resume_text: resume, job_id: selected.job.id, job: selected.job, confirmed_skills: confirmed, hours_per_week: studyHours, generate_explanation: false }, token)
      setPlan(result.weeks); setPlanBuilt(true); setError('')
      setPlanHours(studyHours)
    } catch (e) { setError('Roadmap: ' + e.message) }
    finally { setRoadmapBusy(false) }
  }

  async function explainRoadmap() {
    if (!selected || !planBuilt) return
    setExplainBusy(true)
    try {
      const result = await api('/roadmap', 'POST', { resume_text: resume, job_id: selected.job.id, job: selected.job, confirmed_skills: confirmed, hours_per_week: planHours, generate_explanation: true }, token)
      setPlanExplanation(result.generated_explanation || 'AI explanation is currently unavailable. Your weekly steps remain available below.')
      setError('')
    } catch (e) { setError('AI explanation: ' + e.message) }
    finally { setExplainBusy(false) }
  }

  async function ask() {
    if (!question.trim()) { setError('Enter a career question first.'); return }
    setAssistantBusy(true); setError('')
    try { setAdvice(await api('/assistant', 'POST', { question, resume_text: resume }, token)) }
    catch (e) { setError('Career assistant: ' + e.message) }
    finally { setAssistantBusy(false) }
  }

  async function compareCustom() {
    if (!resume.trim() || !customDescription.trim()) { setError('Add a resume and job description first.'); return }
    try {
      const result = await api('/compare', 'POST', { resume_text: resume, job_description: customDescription, title: customTitle }, token)
      setCustomMatch(result.match); setError('')
    } catch (e) { setError(e.message) }
  }

  async function saveProfile() {
    if (!token) return
    try {
      const updated = await api('/profile', 'PUT', { preferred_category: category || null, location: location || null,
        study_hours: Number(hours), resume_text: resume, confirmed_skills: confirmed || results?.profile.skills || [] }, token)
      if (updated.resume_text !== resume) throw new Error('Profile could not be saved. Please try again.')
      setStatus('Profile saved.')
    } catch (e) { setError(e.message) }
  }

  async function savePastedResume() {
    if (!resume.trim()) { setError('Paste resume text first.'); return }
    try {
      await api('/resumes', 'POST', { filename: 'Pasted resume', resume_text: resume }, token)
      setResumes(await api('/resumes', 'GET', undefined, token))
      setStatus('Resume saved to your account.'); setError('')
    } catch (e) { setError(e.message) }
  }

  async function removeResume(id) {
    try { await api('/resumes/' + id, 'DELETE', undefined, token); setResumes(resumes.filter(item => item.id !== id)) }
    catch (e) { setError(e.message) }
  }

  async function deleteAccount() {
    if (!window.confirm('Delete your account, saved resumes, and learning progress? This cannot be undone.')) return
    try {
      await api('/account', 'DELETE', undefined, token)
      setToken(''); setResults(null); setResume(''); setResumes([]); setSaved([]); setProgress({}); setHistory([])
      setStatus(''); setError('')
    } catch (e) { setError(e.message) }
  }

  async function mark(skill, completed) {
    if (!token) return
    try { await api('/progress/' + encodeURIComponent(skill), 'PUT', { completed }, token); setProgress({ ...progress, [skill]: completed }) }
    catch (e) { setError(e.message) }
  }

  const chart = results?.matches.map(match => ({ name: match.job.title.replace(' Intern', ''), score: match.score })) || []
  if (!token) return <div className="landing">
    <header className="landingHero"><div><p className="eyebrow">CareerMatch AI · India</p><h1>Find internships and prepare for placements</h1><p>Explore opportunities and technology news. Create a candidate account to upload your resume, see matches, and build a learning plan.</p><a href="#opportunities" className="heroLink">Explore opportunities</a></div><section className="loginCard"><h2>Candidate access</h2><label>Email<input type="email" value={email} onChange={e => setEmail(e.target.value)} /></label><label>Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} placeholder="At least 12 characters" /></label><div className="buttonRow"><button onClick={() => auth('register')}>Register</button><button className="light" onClick={() => auth('login')}>Log in</button></div>{error && <p className="error" role="alert">{error}</p>}</section></header>
    <main className="landingMain"><section id="opportunities"><p className="eyebrow">Explore</p><h2>Internships and placements</h2><p className="muted">These example cards show the types of roles the platform covers. They are not open vacancies.</p><div className="landingGrid">{(landing?.opportunities || []).map(item => <article className="card" key={item.id}><span className="demoBadge">Sample {item.kind}</span><h3>{item.title}</h3><p>{item.company} · {item.location}</p><p>{item.summary}</p></article>)}</div></section><section><p className="eyebrow">Technology</p><h2>Tech world news</h2><div className="landingGrid">{news.map((item, index) => <article className="card" key={index}><span className="demoBadge">{item.is_demo ? 'Reading link' : item.source}</span><h3>{item.title}</h3><a href={item.url} target="_blank" rel="noreferrer">Read story ↗</a></article>)}</div></section></main><footer>Sample listings are for demonstration. Live job applications appear with source links when a provider is configured.</footer>
  </div>
  return <div className="shell">
    <aside className="sidebar">
      <div className="brand"><Sparkles size={22} /> CareerMatch AI</div>
      <nav><a href="#resume"><FileText size={18} /> Resume</a><a href="#jobs"><Briefcase size={18} /> Jobs</a><a href="#roadmap"><BookOpen size={18} /> Roadmap</a><a href="#insights"><ChartNoAxesCombined size={18} /> Insights</a></nav>
      <div className="account"><h3><LogIn size={18} /> Account</h3><p>Signed in as {email}</p><button className="light" onClick={async () => { await api('/auth/logout', 'POST', undefined, token).catch(() => {}); setToken(''); setResults(null); setResume(''); setResumes([]) }}>Log out</button><button className="light" onClick={deleteAccount}>Delete account</button></div>
    </aside>
    <main>
      <header><p className="eyebrow">Student career dashboard · India</p><h1>Find your next internship</h1><p>Match your resume to roles, understand gaps, and plan what to learn.</p></header>
      {error && <div className="error" role="alert">{error}</div>}{status && <div className="advice" role="status">{status}</div>}
      <section className="card" id="resume"><h2>Resume analyzer</h2><label>Upload PDF, DOCX or TXT<input type="file" accept=".pdf,.docx,.txt" onChange={e => upload(e.target.files[0])} /></label><label>Or paste your resume<textarea value={resume} onChange={e => { setResume(e.target.value); setConfirmed(null) }} placeholder="Skills, projects, experience and education..." /></label><div className="buttonRow"><button className="light" onClick={savePastedResume}>Save pasted resume</button></div>{resumes.length > 0 && <div><h3>Saved resumes</h3>{resumes.map(item => <div className="savedResume" key={item.id}><span>{item.filename} · {item.created_at}</span><button className="light" onClick={async () => { const found = await api('/resumes/' + item.id, 'GET', undefined, token); setResume(found.text) }}>Load</button><button className="light" onClick={() => removeResume(item.id)}>Delete</button></div>)}</div>}<div className="filters"><label>Category<select value={category} onChange={e => setCategory(e.target.value)}>{categories.map(item => <option key={item} value={item}>{item || 'All categories'}</option>)}</select></label><label>Location<input value={location} onChange={e => setLocation(e.target.value)} placeholder="Bengaluru, Hyderabad, remote..." /></label></div><button disabled={busy} onClick={run}>{busy ? 'Matching...' : 'Find internships'}</button></section>
      {results && <><section className="stats"><div><strong>{results.profile.skills.length}</strong><span>Skills found</span></div><div><strong>{results.matches.length}</strong><span>Matching jobs</span></div><div><strong>{results.matches[0]?.score || 0}%</strong><span>Top match</span></div><div><strong>{results.retrieval_mode}</strong><span>Retrieval mode</span></div></section><section className="card"><h2>Confirm your skills</h2><div className="chips">{results.profile.detected_skills.map(skill => <label key={skill} className="chip"><input type="checkbox" checked={(confirmed || results.profile.skills).includes(skill)} onChange={e => { const previous = confirmed || results.profile.skills; setConfirmed(e.target.checked ? [...previous, skill] : previous.filter(item => item !== skill)) }} />{skill}</label>)}</div><p className="muted">Corrected skills are used when you click Find internships again.</p></section><section className="card" id="insights"><h2>Compatibility overview</h2><div className="chart"><ResponsiveContainer width="100%" height="100%"><BarChart data={chart} layout="vertical" margin={{ left: 20, right: 20 }}><CartesianGrid strokeDasharray="3 3" /><XAxis type="number" domain={[0, 100]} /><YAxis dataKey="name" type="category" width={150} /><Tooltip /><Bar dataKey="score" fill="#0d8276" radius={[0, 6, 6, 0]} /></BarChart></ResponsiveContainer></div></section><section id="jobs"><h2>Recommended internships</h2><p className="muted">{results.listing_status === 'live_india' ? 'Current vacancies from Youth4work. Open the source page to check availability and apply.' : 'Example roles for practice. These are not open vacancies.'}</p><div className="jobGrid">{results.matches.map(match => <button key={match.job.id} className={'jobCard ' + (selected?.job.id === match.job.id ? 'active' : '')} onClick={() => { setSelected(match); setPlan([]); setPlanBuilt(false); setPlanExplanation('') }}><span className="score">{match.score}%</span><strong>{match.job.title}</strong><small>{match.job.is_demo || results.listing_status === 'sample' ? 'Example role · not an open vacancy' : `${match.job.company} · ${match.job.location} · ${match.job.source}`}</small><span>Required skills: {match.required_coverage == null ? 'Not specified' : `${match.required_coverage}% covered`}</span></button>)}</div></section></>}
      {results && <section className="card" aria-label="Your career answers"><h2>Your five career answers</h2><div className="answers"><div><h3>1. What skills do I have?</h3><p>{results.profile.skills.join(', ') || 'No skills detected yet. Add or confirm skills above.'}</p></div><div><h3>2. Which roles suit me?</h3><p>{results.matches.slice(0, 3).map(item => item.job.title).join(', ') || 'No roles match these filters.'}</p></div><div><h3>3. How well do I match this job?</h3><p>{selected ? `${selected.job.title}: ${selected.score}% compatibility` : 'Select a job above.'}</p></div><div><h3>4. What skills am I missing?</h3><p>{selected ? (selected.missing_required.join(', ') || 'No required skills missing.') : 'Select a job above.'}</p></div><div><h3>5. What should I learn next?</h3><p>{!selected ? 'Select a job above.' : plan.length ? plan.map(step => step.skill).join(' → ') : planBuilt ? 'You have all listed skills. Build a deeper project for this role.' : 'Select Build roadmap below for a weekly plan.'}</p></div></div></section>}
      {selected && <section className="card" id="roadmap"><div className="titleRow"><div><h2>{selected.job.title}</h2><p>{selected.job.description}</p></div>{token && results?.listing_status === 'sample' && <button className="light" onClick={saveSelected}><Save size={16} /> {saved.includes(selected.job.id) ? 'Saved' : 'Save job'}</button>}</div>{selected.job.apply_url && <p><a href={selected.job.apply_url} target="_blank" rel="noreferrer">Open vacancy on {selected.job.source || 'source site'} ↗</a></p>}<p><b>Matched:</b> {selected.matched_required.join(', ') || 'None'}</p><p><b>Missing required:</b> {selected.missing_required.join(', ') || 'None'}</p><p className="muted">Score factors: {Object.entries(selected.factors).map(([name, value]) => `${name} ${value}%`).join(' · ')}</p><div className="buttonRow"><label>Study hours per week<input type="number" min="1" max="80" value={hours} onChange={e => setHours(e.target.value)} /></label><button disabled={roadmapBusy || explainBusy} onClick={buildRoadmap}>{roadmapBusy ? 'Building roadmap...' : 'Build roadmap'}</button>{planBuilt && plan.length > 0 && <button className="light" disabled={roadmapBusy || explainBusy} onClick={explainRoadmap}>{explainBusy ? 'Explaining...' : 'Explain with AI'}</button>}</div>{planExplanation && <div className="advice"><FormattedAnswer text={planExplanation} /></div>}{planBuilt && !plan.length && <p className="advice">You have all listed skills for this role. Build a stronger project showing how you used them.</p>}{plan.map(step => <div className="step" key={step.skill}><strong>Week {step.week_start}{step.week_end > step.week_start ? `–${step.week_end}` : ''}: {step.skill}</strong><p>{step.practical_task}</p>{step.resource.url ? <a href={step.resource.url} target="_blank" rel="noreferrer">{step.resource.title}</a> : <span>{step.resource.title}</span>}{token && <label className="progress"><input type="checkbox" checked={!!progress[step.skill]} onChange={e => mark(step.skill, e.target.checked)} /> Completed</label>}</div>)}</section>}
      <section className="card"><h2>Compare a custom job</h2><p>Paste an internship description to check your resume against it.</p><label>Job title<input value={customTitle} onChange={e => setCustomTitle(e.target.value)} /></label><label>Job description<textarea value={customDescription} onChange={e => setCustomDescription(e.target.value)} placeholder="Paste the requirements here..." /></label><button onClick={compareCustom}>Compare</button>{customMatch && <div className="advice"><h3>{customMatch.score}% compatibility</h3><p><b>Matched:</b> {customMatch.matched_required.join(', ') || 'None'}</p><p><b>Missing:</b> {customMatch.missing_required.join(', ') || 'None'}</p></div>}</section>
      {results && <section className="card"><h2>Career assistant</h2><p>Ask about roles, resume strengths, applications, interviews, projects, or what to learn next. Gemini uses your skills and linked sources.</p><input value={question} onChange={e => setQuestion(e.target.value)} /><button disabled={assistantBusy} onClick={ask}>{assistantBusy ? 'Thinking...' : 'Ask'}</button>{advice && <div className="advice"><FormattedAnswer text={advice.answer} />{advice.sources.length > 0 && <h3>Sources</h3>}{advice.sources.map((source, index) => <p key={index}>[{source.number}] {source.url ? <a href={source.url} target="_blank" rel="noreferrer">{source.title}</a> : source.title}</p>)}</div>}</section>}
      {token && <section className="card"><h2>Your dashboard</h2><button onClick={saveProfile}>Save profile and resume</button><h3>Saved jobs</h3><p>{saved.length ? saved.join(', ') : 'No saved jobs yet.'}</p><h3>Learning progress</h3><p>{Object.values(progress).filter(Boolean).length} completed skills</p><h3>Recent recommendations</h3>{history.length ? history.slice(0, 5).map(item => <p key={item.id}>{item.created_at}: {item.results.map(result => result.job_id).join(', ')}</p>) : <p>No saved recommendation history yet.</p>}</section>}
      <footer>Vacancy links come from Youth4work when available. Example roles are clearly labeled. Scores are compatibility estimates, not hiring probabilities.</footer>
    </main>
  </div>
}

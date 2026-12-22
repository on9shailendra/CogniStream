import { useEffect, useMemo, useState } from 'react'
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts'

const API = 'http://127.0.0.1:8000'

const NAV_ITEMS = [
  { id: 'overview', label: 'Overview', icon: '◈' },
  { id: 'focus', label: 'Focus Analytics', icon: '◷' },
  { id: 'interruptions', label: 'Interruptions', icon: '↗' },
  { id: 'context', label: 'Context Switching', icon: '⇄' },
]

const cardStyle =
  'bg-[#151f32] border border-slate-800 rounded-2xl p-6'

function App() {
  const [page, setPage] = useState('overview')
  const [overview, setOverview] = useState(null)
  const [focus, setFocus] = useState([])
  const [interruptions, setInterruptions] = useState([])
  const [transitions, setTransitions] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    async function loadData() {
      try {
        setLoading(true)
        setError('')

        const endpoints = [
          '/api/analytics/overview',
          '/api/analytics/focus',
          '/api/analytics/interruptions',
          '/api/analytics/context-switching',
        ]

        const responses = await Promise.all(
          endpoints.map(endpoint => fetch(`${API}${endpoint}`))
        )

        if (responses.some(response => !response.ok)) {
          throw new Error('API request failed')
        }

        const [o, f, i, t] = await Promise.all(
          responses.map(response => response.json())
        )

        setOverview(o)
        setFocus(f)
        setInterruptions(i)
        setTransitions(t)
      } catch (err) {
        setError(`${err.message}. Check FastAPI and CORS.`)
      } finally {
        setLoading(false)
      }
    }

    loadData()
  }, [])

  const developers = [
    ...new Set(focus.map(item => item.developer_id))
  ]

  const averageFocus = focus.length
    ? (
        focus.reduce(
          (sum, item) =>
            sum + Number(item.coding_duration_minutes || 0),
          0
        ) / focus.length
      ).toFixed(1)
    : '0.0'

  const longSessions = focus.filter(
    item =>
      item.long_session_90_plus === true ||
      item.long_session_90_plus === 1
  ).length

  const chartData = developers.map(developer => {
    const sessions = focus.filter(
      item => item.developer_id === developer
    )

    return {
      developer,
      focus: Number(
        sessions.reduce(
          (sum, item) =>
            sum + Number(item.coding_duration_minutes || 0),
          0
        ).toFixed(1)
      ),
    }
  })

  const transitionChart = useMemo(() => {
    const counts = {}

    transitions.forEach(item => {
      const name =
        item.transition ||
        `${item.previous_source} → ${item.source}`

      counts[name] = (counts[name] || 0) + 1
    })

    return Object.entries(counts).map(([transition, count]) => ({
      transition,
      count,
    }))
  }, [transitions])

  const stats = [
    {
      label: 'Total Events',
      value: overview?.total_events ?? 0,
      icon: '◉',
    },
    {
      label: 'Developers',
      value: overview?.total_developers ?? developers.length,
      icon: '♙',
    },
    {
      label: 'Focus Sessions',
      value: focus.length,
      icon: '◷',
    },
    {
      label: 'Interruptions',
      value: interruptions.length,
      icon: '↗',
    },
    {
      label: 'Context Switches',
      value: transitions.length,
      icon: '⇄',
    },
  ]

  function StatCard({ label, value, icon }) {
    return (
      <div className={cardStyle}>
        <div className="flex justify-between items-center">
          <p className="text-slate-400 text-sm">{label}</p>
          <span className="text-cyan-400 text-xl">{icon}</span>
        </div>
        <h3 className="text-3xl font-bold mt-5">
          {loading ? '—' : value}
        </h3>
      </div>
    )
  }

  function PageHeading({ title, description }) {
    return (
      <div className="mb-8">
        <h2 className="text-3xl font-bold">{title}</h2>
        <p className="text-slate-400 mt-2">{description}</p>
      </div>
    )
  }

  function FocusPage() {
    return (
      <>
        <PageHeading
          title="Focus Analytics"
          description="Developer focus sessions and coding duration analysis"
        />

        <section className="grid grid-cols-1 sm:grid-cols-3 gap-5 mb-8">
          <StatCard label="Total Sessions" value={focus.length} icon="◷" />
          <StatCard label="Average Duration" value={`${averageFocus} min`} icon="◉" />
          <StatCard label="Long Sessions" value={longSessions} icon="↗" />
        </section>

        <div className={`${cardStyle} mb-8`}>
          <h3 className="text-lg font-semibold">
            Developer Focus Comparison
          </h3>
          <p className="text-sm text-slate-400 mt-1">
            Total coding duration by developer in minutes
          </p>

          <div className="h-80 mt-6">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid stroke="#273449" strokeDasharray="3 3" />
                <XAxis dataKey="developer" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip />
                <Bar dataKey="focus" fill="#22d3ee" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className={cardStyle}>
          <h3 className="text-lg font-semibold mb-5">
            All Focus Sessions
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-slate-400 border-b border-slate-700">
                <tr>
                  <th className="py-3">Developer</th>
                  <th>Session ID</th>
                  <th>Duration (min)</th>
                  <th>Long Session</th>
                </tr>
              </thead>
              <tbody>
                {focus.map((item, index) => (
                  <tr key={index} className="border-b border-slate-800">
                    <td className="py-3">{item.developer_id}</td>
                    <td>{item.session_id}</td>
                    <td>{Number(item.coding_duration_minutes || 0).toFixed(1)}</td>
                    <td>{item.long_session_90_plus ? 'Yes' : 'No'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {!loading && focus.length === 0 && (
              <p className="text-slate-500 mt-4">No focus data available.</p>
            )}
          </div>
        </div>
      </>
    )
  }

  function InterruptionsPage() {
    return (
      <>
        <PageHeading
          title="Interruption Analytics"
          description="Interruption episodes and estimated recovery patterns"
        />

        <section className="grid grid-cols-1 sm:grid-cols-2 gap-5 mb-8">
          <StatCard label="Interruption Episodes" value={interruptions.length} icon="↗" />
          <StatCard
            label="Average Recovery"
            value={
              interruptions.length
                ? `${(
                    interruptions.reduce(
                      (sum, item) => sum + Number(item.recovery_minutes || 0),
                      0
                    ) / interruptions.filter(item => item.recovery_minutes != null).length
                  ).toFixed(1)} min`
                : '0 min'
            }
            icon="◷"
          />
        </section>

        <div className={cardStyle}>
          <h3 className="text-lg font-semibold mb-5">
            Interruption Episodes
          </h3>

          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-slate-400 border-b border-slate-700">
                <tr>
                  <th className="py-3">Developer</th>
                  <th>Start</th>
                  <th>End</th>
                  <th>Events</th>
                  <th>Recovery (min)</th>
                </tr>
              </thead>
              <tbody>
                {interruptions.map((item, index) => (
                  <tr key={item.episode_id || index} className="border-b border-slate-800">
                    <td className="py-3">{item.developer_id}</td>
                    <td>{item.episode_start}</td>
                    <td>{item.episode_end}</td>
                    <td>{item.event_count}</td>
                    <td>{item.recovery_minutes ?? 'N/A'}</td>
                  </tr>
                ))}
              </tbody>
            </table>

            {!loading && interruptions.length === 0 && (
              <p className="text-slate-500 mt-4">
                No interruption data available.
              </p>
            )}
          </div>
        </div>

        <p className="text-xs text-slate-500 mt-4">
          Recovery values are estimates derived from event timestamps, not measurements of mental state.
        </p>
      </>
    )
  }

  function ContextPage() {
    return (
      <>
        <PageHeading
          title="Context Switching"
          description="Developer transitions between activity sources"
        />

        <section className="grid grid-cols-1 sm:grid-cols-2 gap-5 mb-8">
          <StatCard label="Total Transitions" value={transitions.length} icon="⇄" />
          <StatCard label="Developers" value={new Set(transitions.map(item => item.developer_id)).size} icon="♙" />
        </section>

        <div className={`${cardStyle} mb-8`}>
          <h3 className="text-lg font-semibold">
            Transition Frequency
          </h3>
          <p className="text-sm text-slate-400 mt-1">
            Number of recorded transitions by source pair
          </p>

          <div className="h-80 mt-6">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={transitionChart}>
                <CartesianGrid stroke="#273449" strokeDasharray="3 3" />
                <XAxis
                  dataKey="transition"
                  stroke="#94a3b8"
                  angle={-20}
                  textAnchor="end"
                  height={80}
                  interval={0}
                />
                <YAxis stroke="#94a3b8" />
                <Tooltip />
                <Bar dataKey="count" fill="#818cf8" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className={cardStyle}>
          <h3 className="text-lg font-semibold mb-5">
            Context Transition Records
          </h3>

          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-slate-400 border-b border-slate-700">
                <tr>
                  <th className="py-3">Developer</th>
                  <th>Previous Source</th>
                  <th>New Source</th>
                  <th>Transition</th>
                  <th>Timestamp</th>
                </tr>
              </thead>
              <tbody>
                {transitions.map((item, index) => (
                  <tr key={index} className="border-b border-slate-800">
                    <td className="py-3">{item.developer_id}</td>
                    <td>{item.previous_source}</td>
                    <td>{item.source}</td>
                    <td>{item.transition}</td>
                    <td>{item.event_timestamp}</td>
                  </tr>
                ))}
              </tbody>
            </table>

            {!loading && transitions.length === 0 && (
              <p className="text-slate-500 mt-4">
                No context transition data available.
              </p>
            )}
          </div>
        </div>
      </>
    )
  }

  function OverviewPage() {
    return (
      <>
        <PageHeading
          title="Overview"
          description="Developer productivity analytics dashboard"
        />

        <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-5 gap-5">
          {stats.map(stat => (
            <StatCard key={stat.label} {...stat} />
          ))}
        </section>

        <section className="grid grid-cols-1 xl:grid-cols-3 gap-5 mt-8">
          <div className={`${cardStyle} xl:col-span-2`}>
            <h3 className="text-lg font-semibold">
              Developer Focus Analysis
            </h3>
            <p className="text-sm text-slate-400 mt-1">
              Total coding duration by developer (minutes)
            </p>

            <div className="h-72 mt-6">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <CartesianGrid stroke="#273449" strokeDasharray="3 3" />
                  <XAxis dataKey="developer" stroke="#94a3b8" />
                  <YAxis stroke="#94a3b8" />
                  <Tooltip />
                  <Bar dataKey="focus" fill="#22d3ee" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className={cardStyle}>
            <h3 className="text-lg font-semibold">Focus Summary</h3>

            <div className="mt-8">
              <p className="text-slate-400 text-sm">
                Average Focus Duration
              </p>
              <h2 className="text-4xl font-bold text-cyan-400 mt-3">
                {loading ? '—' : averageFocus}
              </h2>
              <p className="text-slate-500 text-sm mt-1">
                Minutes per session
              </p>
            </div>

            <div className="border-t border-slate-700 mt-8 pt-6">
              <p className="text-slate-400 text-sm">
                Long Focus Sessions
              </p>
              <h2 className="text-3xl font-bold mt-2">
                {loading ? '—' : longSessions}
              </h2>
            </div>

            <div className="border-t border-slate-700 mt-6 pt-6">
              <p className="text-slate-400 text-sm">Coding Events</p>
              <h2 className="text-3xl font-bold mt-2">
                {loading ? '—' : overview?.coding_events ?? 0}
              </h2>
            </div>
          </div>
        </section>

        <section className="grid grid-cols-1 lg:grid-cols-2 gap-5 mt-8">
          <div className={cardStyle}>
            <h3 className="text-lg font-semibold">
              Recent Focus Sessions
            </h3>

            <div className="overflow-x-auto mt-5">
              <table className="w-full text-sm text-left">
                <thead className="text-slate-400 border-b border-slate-700">
                  <tr>
                    <th className="py-3">Developer</th>
                    <th>Session</th>
                    <th>Minutes</th>
                  </tr>
                </thead>
                <tbody>
                  {focus.slice(0, 6).map((item, index) => (
                    <tr key={index} className="border-b border-slate-800">
                      <td className="py-3">{item.developer_id}</td>
                      <td>{item.session_id}</td>
                      <td>
                        {Number(item.coding_duration_minutes || 0).toFixed(1)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className={cardStyle}>
            <h3 className="text-lg font-semibold">
              Analytics Summary
            </h3>

            <div className="space-y-5 mt-6">
              <div>
                <p className="text-slate-400 text-sm">
                  Interruption Episodes
                </p>
                <p className="text-2xl font-bold mt-1">
                  {loading ? '—' : interruptions.length}
                </p>
              </div>

              <div>
                <p className="text-slate-400 text-sm">
                  Context Transitions
                </p>
                <p className="text-2xl font-bold mt-1">
                  {loading ? '—' : transitions.length}
                </p>
              </div>

              <div>
                <p className="text-slate-400 text-sm">
                  Average Focus Duration
                </p>
                <p className="text-2xl font-bold mt-1">
                  {loading ? '—' : `${averageFocus} min`}
                </p>
              </div>
            </div>
          </div>
        </section>
      </>
    )
  }

  function renderPage() {
    if (page === 'focus') return <FocusPage />
    if (page === 'interruptions') return <InterruptionsPage />
    if (page === 'context') return <ContextPage />
    return <OverviewPage />
  }

  return (
    <div className="min-h-screen bg-[#0b1120] text-slate-100 flex">

      {/* Sidebar */}
      <aside className="w-64 min-h-screen bg-[#111827] border-r border-slate-800 p-6 hidden md:flex md:flex-col">
        <h1 className="text-2xl font-bold text-cyan-400">
          CogniStream
        </h1>

        <p className="text-xs text-slate-500 mt-1">
          Developer Intelligence
        </p>

        <nav className="mt-12 space-y-3">
          {NAV_ITEMS.map(item => (
            <button
              key={item.id}
              onClick={() => setPage(item.id)}
              className={`w-full text-left rounded-lg p-3 transition ${
                page === item.id
                  ? 'bg-cyan-500/10 text-cyan-400'
                  : 'text-slate-400 hover:bg-slate-800 hover:text-white'
              }`}
            >
              {item.icon} &nbsp; {item.label}
            </button>
          ))}
        </nav>

        <div className="mt-auto text-xs text-slate-600">
          CogniStream v1.0
        </div>
      </aside>

      {/* Main */}
      <main className="flex-1 min-w-0 p-6 md:p-10">

        <header className="flex flex-wrap justify-between items-center gap-4 mb-8">
          <div>
            <p className="text-xs text-slate-500 mb-2">
              COGNISTREAM / ANALYTICS
            </p>
            <h1 className="text-xl font-semibold">
              Developer Intelligence Platform
            </h1>
          </div>

          <div className={`px-4 py-2 rounded-lg text-sm ${
            error
              ? 'bg-red-500/10 text-red-400'
              : loading
                ? 'bg-amber-500/10 text-amber-400'
                : 'bg-emerald-500/10 text-emerald-400'
          }`}>
            ● {error ? 'Connection Error' : loading ? 'Connecting...' : 'Backend Connected'}
          </div>
        </header>

        {error && (
          <div className="bg-red-500/10 border border-red-500/30 text-red-300 p-4 rounded-xl mb-6">
            {error}
          </div>
        )}

        {loading && (
          <p className="text-cyan-400 mb-6">
            Loading analytics...
          </p>
        )}

        {renderPage()}

        <footer className="text-center text-slate-600 text-xs mt-12">
          CogniStream Developer Intelligence Platform
        </footer>

      </main>
    </div>
  )
}

export default App
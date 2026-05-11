import React, { useState, useEffect } from 'react';
import { StandingsTable } from './components/StandingsTable';
import type { TeamStanding } from './components/StandingsTable';
import { ScenarioResults } from './components/ScenarioResults';
import type { ScenarioResult } from './components/ScenarioResults';

const API_URL = 'http://127.0.0.1:8000';

const TEAM_NAMES: Record<string, string> = {
  PBKS:'Punjab Kings', RCB:'Royal Challengers Bengaluru', SRH:'Sunrisers Hyderabad',
  RR:'Rajasthan Royals', GT:'Gujarat Titans', CSK:'Chennai Super Kings',
  DC:'Delhi Capitals', KKR:'Kolkata Knight Riders', MI:'Mumbai Indians', LSG:'Lucknow Super Giants',
};

const TEAM_COLOR: Record<string, string> = {
  PBKS:'#dc2626', RCB:'#b91c1c', SRH:'#f97316', RR:'#7c3aed',
  GT:'#0891b2', CSK:'#eab308', DC:'#3b82f6', KKR:'#7c3aed',
  MI:'#1d4ed8', LSG:'#059669',
};

/* Upcoming remaining matches (M40–M70 subset shown in Match Center) */
const UPCOMING = [
  { id:'M40', home:'PBKS', away:'RR',   date:'28 Apr', venue:'New Chandigarh' },
  { id:'M41', home:'MI',   away:'SRH',  date:'29 Apr', venue:'Mumbai' },
  { id:'M42', home:'GT',   away:'RCB',  date:'30 Apr', venue:'Ahmedabad' },
  { id:'M43', home:'RR',   away:'DC',   date:'1 May',  venue:'Jaipur' },
  { id:'M44', home:'CSK',  away:'MI',   date:'2 May',  venue:'Chennai' },
  { id:'M45', home:'SRH',  away:'KKR',  date:'3 May',  venue:'Hyderabad' },
  { id:'M46', home:'GT',   away:'PBKS', date:'3 May',  venue:'Ahmedabad' },
  { id:'M47', home:'MI',   away:'LSG',  date:'4 May',  venue:'Mumbai' },
  { id:'M48', home:'DC',   away:'CSK',  date:'5 May',  venue:'Delhi' },
  { id:'M49', home:'SRH',  away:'PBKS', date:'6 May',  venue:'Hyderabad' },
];

/* Team performance summary cards */
function TeamCard({ team }: { team: TeamStanding }) {
  const rank = 0; // not needed here
  const color = TEAM_COLOR[team.team_id] || '#3b82f6';
  const remaining = 14 - team.played; // approx
  const maxPts = team.points + remaining * 2;
  const inForm = team.wins > team.losses;
  return (
    <div className="scorecard p-4 flex flex-col gap-3 hover:scale-[1.01] transition-transform duration-200">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl flex items-center justify-center font-display font-bold text-sm"
               style={{ background: `${color}22`, border: `1.5px solid ${color}55`, color }}>
            {team.team_id}
          </div>
          <div>
            <p className="font-bold text-sm text-[var(--text-primary)]">{team.team_id}</p>
            <p className="text-xs text-[var(--text-dim)]">{TEAM_NAMES[team.team_id]}</p>
          </div>
        </div>
        <span className={`text-xs font-bold px-2 py-1 rounded-full ${
          inForm
            ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
            : 'bg-rose-500/10 text-rose-400 border border-rose-500/20'
        }`}>
          {inForm ? '📈 In Form' : '📉 Under Pressure'}
        </span>
      </div>
      <div className="grid grid-cols-4 gap-2 text-center">
        {[['Pts', team.points, 'text-blue-300'], ['W', team.wins, 'text-emerald-400'],
          ['L', team.losses, 'text-rose-400'], ['Max', maxPts, 'text-yellow-400']].map(([label, val, cls]) => (
          <div key={label as string} className="bg-black/20 rounded-lg py-2">
            <p className={`font-display text-lg font-bold ${cls}`}>{val}</p>
            <p className="text-xs text-[var(--text-dim)]">{label}</p>
          </div>
        ))}
      </div>
      <div>
        <div className="flex justify-between text-xs text-[var(--text-dim)] mb-1">
          <span>Win rate</span>
          <span>{team.played > 0 ? Math.round((team.wins / team.played) * 100) : 0}%</span>
        </div>
        <div className="h-1.5 rounded-full bg-white/5 overflow-hidden">
          <div className="h-full rounded-full transition-all duration-700"
               style={{ width: `${team.played > 0 ? (team.wins / team.played) * 100 : 0}%`, background: color }} />
        </div>
      </div>
    </div>
  );
}

/* Match fixture card */
function MatchCard({ m }: { m: typeof UPCOMING[0] }) {
  const hc = TEAM_COLOR[m.home] || '#3b82f6';
  const ac = TEAM_COLOR[m.away] || '#6d28d9';
  return (
    <div className="scorecard p-4 hover:scale-[1.01] transition-transform duration-200">
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-bold text-[var(--text-dim)] uppercase tracking-wider">{m.id}</span>
        <span className="text-xs font-semibold text-blue-300 bg-blue-500/10 border border-blue-500/20 px-2 py-0.5 rounded-full">
          🗓 {m.date}
        </span>
      </div>
      <div className="flex items-center justify-between gap-2 mb-3">
        <div className="flex flex-col items-center gap-1 flex-1">
          <div className="w-12 h-12 rounded-xl flex items-center justify-center font-display font-bold text-sm"
               style={{ background: `${hc}22`, border: `1.5px solid ${hc}55`, color: hc }}>
            {m.home}
          </div>
          <p className="text-xs text-[var(--text-secondary)] font-semibold">{m.home}</p>
        </div>
        <div className="flex flex-col items-center gap-1">
          <span className="font-display text-lg font-bold text-[var(--text-dim)]">VS</span>
        </div>
        <div className="flex flex-col items-center gap-1 flex-1">
          <div className="w-12 h-12 rounded-xl flex items-center justify-center font-display font-bold text-sm"
               style={{ background: `${ac}22`, border: `1.5px solid ${ac}55`, color: ac }}>
            {m.away}
          </div>
          <p className="text-xs text-[var(--text-secondary)] font-semibold">{m.away}</p>
        </div>
      </div>
      <div className="text-center">
        <p className="text-xs text-[var(--text-dim)]">📍 {m.venue}</p>
      </div>
    </div>
  );
}

/* ── Main App ────────────────────────────────────────────── */
type Tab = 'matches' | 'standings' | 'playoffs';

function App() {
  const [standings, setStandings] = useState<TeamStanding[]>([]);
  const [targetTeam, setTargetTeam] = useState('');
  const [targetRank, setTargetRank] = useState(4);
  const [isSolving, setIsSolving] = useState(false);
  const [scenarioData, setScenarioData] = useState<{
    isPossible: boolean | null; message: string; scenario: ScenarioResult | null;
  }>({ isPossible: null, message: '', scenario: null });
  const [dataSource, setDataSource] = useState<string>('');

  useEffect(() => {
    const loadStandings = () => {
      fetch(`${API_URL}/standings`)
        .then(r => r.json())
        .then(d => {
          if (d.teams) {
            setStandings(d.teams);
            setDataSource(d.source || 'mock');
            if (!targetTeam && d.teams.length > 0) setTargetTeam(d.teams[0].team_id);
          }
        })
        .catch(err => console.error('Failed to fetch standings:', err));
    };

    loadStandings();
    const interval = setInterval(loadStandings, 30000); // Poll every 30s
    return () => clearInterval(interval);
  }, [targetTeam]);

  const handleSolve = async () => {
    if (!targetTeam) return;
    setIsSolving(true);
    setScenarioData({ isPossible: null, message: '', scenario: null });
    try {
      const res = await fetch(`${API_URL}/scenarios/solve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target_team: targetTeam, target_rank: targetRank }),
      });
      const d = await res.json();
      setScenarioData({
        isPossible: d.is_possible,
        message: d.message,
        scenario: d.scenarios?.length > 0 ? d.scenarios[0] : null,
      });
    } catch {
      setScenarioData({ isPossible: false, message: 'Could not connect to the Scenario Engine. Is the backend running?', scenario: null });
    } finally {
      setIsSolving(false);
    }
  };

  return (
    <div className="relative min-h-screen z-10">
      {/* ── Top Bar ───────────────────────────── */}
      <header className="sticky top-0 z-50 backdrop-blur-xl border-b border-[var(--border)]"
              style={{ background: 'rgba(6,11,24,0.92)' }}>
        <div className="max-w-7xl mx-auto px-4 md:px-6">
          <div className="flex items-center justify-between h-14">
            {/* Brand */}
            <div className="flex items-center gap-3">
              <span className="text-2xl">🏆</span>
              <div>
                <h1 className="font-display text-lg font-bold text-[var(--text-primary)] leading-tight tracking-wide">
                  IPL 2026 <span className="text-[var(--gold)]">Match Insights</span>
                </h1>
                <p className="text-xs text-[var(--text-dim)] leading-tight hidden sm:block">
                  Playoff Qualification Engine
                </p>
              </div>
            </div>

            {/* Status */}
            <div className="flex items-center gap-2 text-xs font-semibold text-emerald-300 bg-emerald-500/10 border border-emerald-500/20 px-3 py-1.5 rounded-full">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 live-dot" />
              Engine Live
            </div>
          </div>
        </div>
      </header>

      {/* ── Season Banner ─────────────────────── */}
      <div className="border-b border-[var(--border)] py-2 overflow-hidden"
           style={{ background: 'linear-gradient(90deg, rgba(245,166,35,0.08) 0%, transparent 40%, rgba(59,130,246,0.06) 100%)' }}>
        <div className="max-w-7xl mx-auto px-4 md:px-6 flex items-center justify-between flex-wrap gap-2 text-xs font-semibold text-[var(--text-dim)]">
          <div className="flex items-center gap-6">
            <span>🗓 TATA IPL 2026</span>
            <span>⚡ Match 39 completed</span>
            <span>🏟 31 league matches remaining</span>
          </div>
          <span className={`px-2 py-0.5 rounded-full font-medium ${
            dataSource === 'live'
              ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
              : 'bg-yellow-500/10 text-yellow-400 border border-yellow-500/20'
          }`}>
            {dataSource === 'live' ? '🟢 Live Data' : '🟡 Static Snapshot'}
          </span>
        </div>
      </div>

      {/* ── Main Content ──────────────────────── */}
      <main className="max-w-7xl mx-auto px-4 md:px-6 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Left: Points Table */}
          <div className="lg:col-span-7 space-y-6">
            <h2 className="font-display text-2xl font-bold text-[var(--text-primary)]">📊 Points Table</h2>
            <StandingsTable standings={standings} />
          </div>

          {/* Right: Simulator + Prediction */}
          <div className="lg:col-span-5 space-y-6">
            <h2 className="font-display text-2xl font-bold text-[var(--text-primary)]">🎯 Qualification Simulator</h2>
            
            <div className="scorecard p-6 relative overflow-hidden">
              <div className="absolute inset-0 opacity-[0.03] pointer-events-none"
                   style={{ backgroundImage: 'radial-gradient(circle at 80% 20%, #f5a623 0%, transparent 60%)' }} />

              <div className="space-y-5">
                {/* Team selector */}
                <div>
                  <label className="block text-xs font-bold text-[var(--text-dim)] uppercase tracking-widest mb-3">
                    Select Target Team
                  </label>
                  <div className="grid grid-cols-5 gap-2">
                        {standings.map(t => {
                          const color = TEAM_COLOR[t.team_id] || 'var(--blue-vivid)';
                          const active = targetTeam === t.team_id;
                          return (
                            <button key={t.team_id}
                              onClick={() => setTargetTeam(t.team_id)}
                              className="flex flex-col items-center gap-1 py-2 px-1 rounded-xl border transition-all duration-150 cursor-pointer"
                              style={{
                                background: active ? `${color}15` : 'rgba(255,255,255,0.03)',
                                borderColor: active ? `${color}40` : 'rgba(255,255,255,0.05)',
                                color: active ? color : 'var(--text-secondary)',
                                boxShadow: active ? `0 4px 12px ${color}15` : 'none',
                              }}>
                              <span className="font-display font-bold text-xs">{t.team_id}</span>
                            </button>
                          );
                        })}
                      </div>
                    </div>

                    {/* Rank slider */}
                    <div>
                      <div className="flex items-center justify-between mb-2">
                        <label className="text-xs font-bold text-[var(--text-dim)] uppercase tracking-widest">
                          Target Rank
                        </label>
                        <span className="font-display text-xl font-bold text-[var(--gold)]/80">Top {targetRank}</span>
                      </div>
                      <input type="range" min={1} max={10} value={targetRank}
                        onChange={e => setTargetRank(Number(e.target.value))}
                        className="w-full h-1.5 rounded-full cursor-pointer appearance-none bg-slate-800"
                        style={{ accentColor: 'var(--gold)' }}
                      />
                    </div>

                    {/* CTA */}
                    <button
                      onClick={handleSolve}
                      disabled={isSolving || standings.length === 0}
                      className="btn-primary w-full py-3 rounded-xl font-display font-bold text-white text-base tracking-wide flex items-center justify-center gap-2 opacity-90 hover:opacity-100">
                      {isSolving ? 'Calculating...' : 'Simulate Path'}
                    </button>
              </div>
            </div>

            {/* Results */}
            <ScenarioResults
              isLoading={isSolving}
              isPossible={scenarioData.isPossible}
              message={scenarioData.message}
              scenario={scenarioData.scenario}
            />
          </div>
        </div>
      </main>

      {/* ── Footer ────────────────────────────── */}
      <footer className="mt-12 border-t border-[var(--border)] py-5">
        <div className="max-w-7xl mx-auto px-4 md:px-6 flex items-center justify-between text-xs text-[var(--text-dim)]">
          <span>🏆 IPL 2026 Insights</span>
          <span className="flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 live-dot" />
            Engine Online
          </span>
        </div>
      </footer>
    </div>
  );
}


export default App;

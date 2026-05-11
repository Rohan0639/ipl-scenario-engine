import React from 'react';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

export interface TeamStanding {
  team_id: string;
  played: number;
  wins: number;
  losses: number;
  points: number;
  nrr: number;
}

/* IPL team full names */
const TEAM_NAMES: Record<string, string> = {
  PBKS: 'Punjab Kings',
  RCB:  'Royal Challengers Bengaluru',
  SRH:  'Sunrisers Hyderabad',
  RR:   'Rajasthan Royals',
  GT:   'Gujarat Titans',
  CSK:  'Chennai Super Kings',
  DC:   'Delhi Capitals',
  KKR:  'Kolkata Knight Riders',
  MI:   'Mumbai Indians',
  LSG:  'Lucknow Super Giants',
};

/* Team accent colors (CSS var names) */
const TEAM_COLOR: Record<string, string> = {
  PBKS: '#dc2626', RCB: '#b91c1c', SRH: '#f97316', RR: '#7c3aed',
  GT:   '#0891b2', CSK: '#eab308', DC: '#3b82f6',  KKR: '#7c3aed',
  MI:   '#1d4ed8', LSG: '#059669',
};

/* Simulated recent form (W/L) — 5 most recent first */
const MOCK_FORM: Record<string, string[]> = {
  PBKS: ['W','W','W','W','N','W'], RCB: ['W','W','L','W','W','L'],
  SRH:  ['W','L','W','W','L','W'], RR:  ['W','W','L','L','W','W'],
  GT:   ['L','W','L','W','L','W'], CSK: ['L','L','W','L','W','L'],
  DC:   ['L','L','L','W','W','L'], KKR: ['L','L','N','W','L','L'],
  MI:   ['L','L','L','W','L','W'], LSG: ['L','W','L','L','L','L'],
};

function FormDots({ teamId }: { teamId: string }) {
  const form = (MOCK_FORM[teamId] || []).slice(0, 6).reverse();
  return (
    <div className="flex gap-1.5 items-center">
      {form.map((r, i) => (
        <span
          key={i}
          className={`form-dot ${r === 'W' ? 'form-W' : r === 'L' ? 'form-L' : 'form-N'}`}
          title={r === 'W' ? 'Win' : r === 'L' ? 'Loss' : 'No Result'}
        />
      ))}
    </div>
  );
}

function NRRBar({ nrr }: { nrr: number }) {
  const clamped = Math.max(-2, Math.min(2, nrr));
  const pct = ((clamped + 2) / 4) * 100;
  const color = nrr > 0 ? 'var(--emerald)' : nrr > -0.5 ? 'var(--gold)' : 'var(--rose)';
  return (
    <div className="flex items-center gap-2">
      <span className={`text-sm font-mono font-bold ${nrr >= 0 ? 'text-emerald-500/80' : 'text-rose-500/80'}`}>
        {nrr > 0 ? '+' : ''}{nrr.toFixed(3)}
      </span>
      <div className="nrr-bar-track bg-slate-800/50">
        <div className="nrr-bar-fill opacity-60" style={{ width: `${pct}%`, background: color }} />
      </div>
    </div>
  );
}

function RankBadge({ rank }: { rank: number }) {
  if (rank === 1) return (
    <span className="inline-flex items-center justify-center w-7 h-7 rounded-full bg-yellow-500/10 text-yellow-500/80 font-bold text-sm border border-yellow-500/20">1</span>
  );
  if (rank <= 4) return (
    <span className="inline-flex items-center justify-center w-7 h-7 rounded-full bg-blue-500/10 text-blue-400/80 font-bold text-sm border border-blue-500/20">{rank}</span>
  );
  return (
    <span className="inline-flex items-center justify-center w-7 h-7 rounded-full text-slate-600 font-semibold text-sm">{rank}</span>
  );
}

interface StandingsTableProps {
  standings: TeamStanding[];
}

export const StandingsTable: React.FC<StandingsTableProps> = ({ standings }) => {
  if (standings.length === 0) {
    return (
      <div className="scorecard p-10 flex flex-col items-center justify-center gap-3 animate-pulse">
        <div className="w-8 h-8 rounded-full border-2 border-blue-400 border-t-transparent spin" />
        <p className="text-slate-400 text-sm">Fetching match data…</p>
      </div>
    );
  }

  return (
    <div className="scorecard overflow-hidden">
      {/* Header */}
      <div className="px-6 py-4 border-b border-[var(--border)] flex items-center justify-between"
           style={{ background: 'linear-gradient(90deg, rgba(30,60,120,0.5) 0%, transparent 100%)' }}>
        <div>
          <h2 className="font-display text-xl font-bold text-[var(--text-primary)] tracking-wide flex items-center gap-2">
            <span className="text-2xl">🏆</span> Points Table
          </h2>
          <p className="text-xs text-[var(--text-dim)] mt-0.5">After Match 39 · 27 Apr 2026</p>
        </div>
        <div className="flex items-center gap-2 text-xs font-semibold text-blue-300 bg-blue-500/10 border border-blue-500/20 px-3 py-1.5 rounded-full">
          <span className="w-1.5 h-1.5 rounded-full bg-blue-400 live-dot" />
          IPL 2026
        </div>
      </div>

      {/* Playoff zone legend */}
      <div className="px-6 py-2 bg-blue-600/5 border-b border-[var(--border)] flex items-center gap-2">
        <span className="w-2.5 h-2.5 rounded-sm bg-blue-500 opacity-70" />
        <span className="text-xs text-blue-300/70 font-medium">Playoff Qualification Zone (Top 4)</span>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-xs font-semibold text-[var(--text-dim)] uppercase tracking-wider">
              <th className="px-5 py-3 text-left">Rank</th>
              <th className="px-4 py-3 text-left">Team</th>
              <th className="px-3 py-3 text-center">M</th>
              <th className="px-3 py-3 text-center text-emerald-400/80">W</th>
              <th className="px-3 py-3 text-center text-rose-400/80">L</th>
              <th className="px-3 py-3 text-center">Pts</th>
              <th className="px-4 py-3 text-left">NRR</th>
              <th className="px-4 py-3 text-left hidden sm:table-cell">Form</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[var(--border)]">
            {standings.map((team, idx) => {
              const rank = idx + 1;
              const isPlayoff = rank <= 4;
              const color = TEAM_COLOR[team.team_id] || '#3b82f6';
              return (
                <tr
                  key={team.team_id}
                  className={`group transition-colors duration-150 hover:bg-white/[0.02] ${isPlayoff ? 'playoff-row' : ''}`}
                >
                  <td className="px-5 py-3.5">
                    <RankBadge rank={rank} />
                  </td>
                  <td className="px-4 py-3.5">
                    <div className="flex items-center gap-3">
                      <span
                        className="w-1 h-8 rounded-full flex-shrink-0"
                        style={{ background: color, opacity: isPlayoff ? 1 : 0.4 }}
                      />
                      <div>
                        <p className="font-bold text-[var(--text-primary)] text-sm leading-tight">{team.team_id}</p>
                        <p className="text-xs text-[var(--text-dim)] leading-tight hidden lg:block">
                          {TEAM_NAMES[team.team_id] || team.team_id}
                        </p>
                      </div>
                    </div>
                  </td>
                  <td className="px-3 py-3.5 text-center text-[var(--text-secondary)] font-medium">{team.played}</td>
                  <td className="px-3 py-3.5 text-center font-bold text-emerald-400">{team.wins}</td>
                  <td className="px-3 py-3.5 text-center font-bold text-rose-400">{team.losses}</td>
                  <td className="px-3 py-3.5 text-center">
                    <span className={`font-display text-lg font-bold ${isPlayoff ? 'text-blue-300' : 'text-[var(--text-secondary)]'}`}>
                      {team.points}
                    </span>
                  </td>
                  <td className="px-4 py-3.5">
                    <NRRBar nrr={team.nrr} />
                  </td>
                  <td className="px-4 py-3.5 hidden sm:table-cell">
                    <FormDots teamId={team.team_id} />
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Footer */}
      <div className="px-6 py-3 border-t border-[var(--border)] flex items-center justify-between text-xs text-[var(--text-dim)]">
        <span>{standings.length} teams · {70 - 31} matches played</span>
        <span className="flex items-center gap-1.5">
          <span className="form-dot form-W scale-75" /> Win
          <span className="form-dot form-L scale-75 ml-2" /> Loss
        </span>
      </div>
    </div>
  );
};

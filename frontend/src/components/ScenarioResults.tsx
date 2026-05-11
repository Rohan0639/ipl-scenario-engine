import React from 'react';

export interface MatchOutcome {
  match_id: string;
  winner: string;
  loser: string;
}

export interface ScenarioResult {
  scenario_id: string;
  target_team: string;
  final_rank: number;
  required_outcomes: MatchOutcome[];
}

interface ScenarioResultsProps {
  isPossible: boolean | null;
  message: string;
  scenario: ScenarioResult | null;
  isLoading: boolean;
}

function Commentary({ outcomes, targetTeam }: { outcomes: MatchOutcome[]; targetTeam: string }) {
  const targetWins = outcomes.filter(o => o.winner === targetTeam).length;
  const others = outcomes.filter(o => o.winner !== targetTeam).length;

  return (
    <div className="px-5 py-4 border-b border-[var(--border)] bg-emerald-950/20">
      <p className="text-xs font-semibold text-[var(--text-dim)] uppercase tracking-widest mb-2">📢 Commentary Insight</p>
      <p className="text-sm text-[var(--text-primary)] leading-relaxed">
        <span className="font-bold text-emerald-400">{targetTeam}</span> must win{' '}
        <span className="font-bold text-white">{targetWins} of their remaining {targetWins + outcomes.filter(o => o.loser === targetTeam).length} matches</span>
        {others > 0 && (
          <>, plus <span className="font-bold text-yellow-400">{others} favourable results</span> from other fixtures</>
        )}.
      </p>
    </div>
  );
}

export const ScenarioResults: React.FC<ScenarioResultsProps> = ({
  isPossible, message, scenario, isLoading,
}) => {

  /* ── Loading ─────────────────────────────── */
  if (isLoading) {
    return (
      <div className="scorecard p-10 flex flex-col items-center justify-center gap-4">
        <div className="relative">
          <div className="w-14 h-14 rounded-full border-4 border-blue-900 border-t-blue-400 spin" />
          <div className="absolute inset-0 flex items-center justify-center text-xl">🏏</div>
        </div>
        <div className="text-center">
          <p className="font-bold text-blue-300 text-sm">Running Constraint Solver…</p>
        </div>
      </div>
    );
  }

  /* ── Idle ─────────────────────────────────── */
  if (isPossible === null) {
    return (
      <div className="scorecard p-10 flex flex-col items-center justify-center gap-3 opacity-60">
        <span className="text-4xl">🎯</span>
        <div className="text-center">
          <p className="font-bold text-[var(--text-secondary)]">Playoff Simulator Ready</p>
        </div>
      </div>
    );
  }

  /* ── Impossible ──────────────────────────── */
  if (!isPossible) {
    return (
      <div className="scorecard p-6 flex flex-col items-center justify-center text-center gap-2">
        <span className="text-2xl opacity-50">⚠️</span>
        <div>
          <h3 className="font-display text-lg font-bold text-slate-400 tracking-wide uppercase">Not Mathematically Possible</h3>
          <p className="text-xs text-slate-500 max-w-xs mx-auto">This team cannot reach the target rank regardless of future match outcomes.</p>
        </div>
      </div>
    );
  }

  /* ── Success ─────────────────────────────── */
  return (
    <div className="scorecard overflow-hidden tick-in border-emerald-500/10">
      {/* Success header */}
      <div className="px-5 py-4 flex items-center gap-3 border-b border-emerald-500/10"
           style={{ background: 'linear-gradient(90deg, rgba(5,150,105,0.05) 0%, transparent 100%)' }}>
        <div className="text-xl">📊</div>
        <div className="flex-1 min-w-0">
          <h3 className="font-display text-base font-bold text-emerald-500/80 tracking-wide">Qualification Path</h3>
        </div>
      </div>

      {/* Commentary insight */}
      {scenario && <Commentary outcomes={scenario.required_outcomes} targetTeam={scenario.target_team} />}

      {/* Unified Outcome list */}
      {scenario && scenario.required_outcomes.length > 0 && (
        <div className="p-5">
          <p className="text-xs font-bold text-[var(--text-dim)] uppercase tracking-widest mb-3 flex items-center gap-2">
            <span>📅</span> Required Match Sequence
          </p>
          <div className="space-y-2">
            {[...scenario.required_outcomes]
              .sort((a, b) => a.match_id.localeCompare(b.match_id, undefined, { numeric: true }))
              .map((outcome, idx) => {
                const isTargetWin = outcome.winner === scenario.target_team;
                return (
                  <div key={idx}
                    className={`outcome-row flex items-center gap-3 px-4 py-3 rounded-xl border transition-all ${
                      isTargetWin 
                        ? 'border-emerald-500/20 bg-emerald-950/10' 
                        : 'border-[var(--border)] bg-[var(--bg-elevated)]/20'
                    }`}>
                    <span className="text-xs font-mono text-[var(--text-dim)] w-8 flex-shrink-0">{outcome.match_id}</span>
                    <div className="flex items-center gap-2 flex-1 min-w-0">
                      <span className={`font-bold text-sm ${isTargetWin ? 'text-emerald-500/90' : 'text-[var(--text-secondary)]'}`}>
                        {outcome.winner}
                      </span>
                      <span className="text-xs text-[var(--text-dim)] px-1.5 py-0.5">beats</span>
                      <span className={`font-medium text-sm ${isTargetWin ? 'text-rose-500/60' : 'text-[var(--text-dim)]'}`}>
                        {outcome.loser}
                      </span>
                    </div>
                    {isTargetWin ? (
                      <span className="text-[10px] font-bold text-emerald-500/70 bg-emerald-500/5 border border-emerald-500/10 px-2 py-0.5 rounded uppercase tracking-tighter">
                        Critical Win
                      </span>
                    ) : (
                      <span className="text-[10px] font-bold text-slate-500/70 bg-slate-500/5 border border-slate-500/10 px-2 py-0.5 rounded uppercase tracking-tighter">
                        Needed
                      </span>
                    )}
                  </div>
                );
              })}
          </div>
        </div>
      )}

      <div className="px-5 py-3 border-t border-[var(--border)] text-xs text-[var(--text-dim)] flex items-center gap-2">
        <span>⚡</span>
        <span>Computed by DFS constraint solver · Branch-and-bound pruning</span>
      </div>
    </div>
  );
};

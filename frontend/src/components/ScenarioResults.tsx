import React from 'react';
import { CheckCircle2, XCircle } from 'lucide-react';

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

export const ScenarioResults: React.FC<ScenarioResultsProps> = ({ isPossible, message, scenario, isLoading }) => {
  if (isLoading) {
    return (
      <div className="w-full p-12 flex flex-col items-center justify-center bg-[var(--card)] rounded-xl border border-[var(--border)] shadow-xl animate-pulse">
        <div className="w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mb-4"></div>
        <p className="text-blue-400 font-medium">Running Constraint Solver...</p>
        <p className="text-xs text-gray-500 mt-2">Computing millions of branches...</p>
      </div>
    );
  }

  if (isPossible === null) {
    return (
      <div className="w-full p-12 flex flex-col items-center justify-center bg-[var(--card)] rounded-xl border border-[var(--border)] shadow-xl opacity-50">
        <p className="text-gray-400">Select a team and rank, then generate a scenario.</p>
      </div>
    );
  }

  if (!isPossible) {
    return (
      <div className="w-full p-8 bg-rose-950/30 rounded-xl border border-rose-900 shadow-xl flex items-start gap-4">
        <XCircle className="w-8 h-8 text-rose-500 flex-shrink-0" />
        <div>
          <h3 className="text-lg font-bold text-rose-400 mb-1">Mathematically Impossible</h3>
          <p className="text-rose-200/80">{message}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="w-full bg-[var(--card)] rounded-xl border border-[var(--border)] shadow-xl overflow-hidden">
      <div className="p-6 bg-gradient-to-r from-emerald-900/40 to-[var(--card)] border-b border-[var(--border)] flex items-start gap-4">
        <CheckCircle2 className="w-8 h-8 text-emerald-500 flex-shrink-0" />
        <div>
          <h3 className="text-lg font-bold text-emerald-400 mb-1">Scenario Found</h3>
          <p className="text-gray-300 text-sm">
            {message} 
            {scenario && <span className="ml-2 text-xs text-gray-500 bg-black/30 px-2 py-1 rounded-md">ID: {scenario.scenario_id}</span>}
          </p>
        </div>
      </div>

      {scenario && scenario.required_outcomes.length > 0 && (
        <div className="p-6">
          <h4 className="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-4">Required Match Outcomes</h4>
          <div className="grid gap-3">
            {scenario.required_outcomes.map((outcome, idx) => (
              <div key={idx} className="flex items-center justify-between p-4 rounded-lg bg-slate-800/50 border border-slate-700/50 hover:bg-slate-800 transition-colors">
                <div className="flex items-center gap-3">
                  <span className="text-xs font-mono text-gray-500 w-8">{outcome.match_id}</span>
                  <div className="flex items-center gap-3 font-bold">
                    <span className="text-emerald-400">{outcome.winner}</span>
                    <span className="text-gray-500 text-xs px-2 py-0.5 bg-black/40 rounded">beats</span>
                    <span className="text-rose-400 opacity-80">{outcome.loser}</span>
                  </div>
                </div>
                {outcome.winner === scenario.target_team && (
                  <span className="text-xs font-medium text-blue-400 bg-blue-500/10 px-2 py-1 rounded-full flex items-center gap-1">
                    <span className="w-1.5 h-1.5 rounded-full bg-blue-500"></span>
                    Target Team Win
                  </span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

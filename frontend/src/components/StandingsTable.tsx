import React from 'react';

export interface TeamStanding {
  team_id: string;
  played: number;
  wins: number;
  losses: number;
  points: number;
  nrr: number;
}

interface StandingsTableProps {
  standings: TeamStanding[];
}

export const StandingsTable: React.FC<StandingsTableProps> = ({ standings }) => {
  if (standings.length === 0) return <div className="p-4 text-center text-gray-400">Loading standings...</div>;

  return (
    <div className="w-full overflow-hidden rounded-xl bg-[var(--card)] border border-[var(--border)] shadow-xl">
      <div className="p-4 bg-slate-800 border-b border-[var(--border)]">
        <h2 className="text-lg font-semibold text-[var(--foreground)] flex items-center gap-2">
          <span className="text-xl">🏆</span> Current Standings
        </h2>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="text-xs text-gray-400 uppercase bg-slate-800/50">
            <tr>
              <th className="px-6 py-3 font-medium">Rank</th>
              <th className="px-6 py-3 font-medium">Team</th>
              <th className="px-4 py-3 font-medium text-center">P</th>
              <th className="px-4 py-3 font-medium text-center">W</th>
              <th className="px-4 py-3 font-medium text-center">L</th>
              <th className="px-6 py-3 font-medium text-right text-blue-400">Pts</th>
              <th className="px-6 py-3 font-medium text-right">NRR</th>
            </tr>
          </thead>
          <tbody>
            {standings.map((team, index) => (
              <tr 
                key={team.team_id} 
                className={`border-b border-[var(--border)] hover:bg-slate-700/30 transition-colors ${index < 4 ? 'bg-blue-900/10' : ''}`}
              >
                <td className="px-6 py-4 font-semibold">
                  <span className={`inline-flex items-center justify-center w-6 h-6 rounded-full ${index < 4 ? 'bg-blue-500/20 text-blue-400' : 'text-gray-500'}`}>
                    {index + 1}
                  </span>
                </td>
                <td className="px-6 py-4 font-bold text-white">{team.team_id}</td>
                <td className="px-4 py-4 text-center text-gray-300">{team.played}</td>
                <td className="px-4 py-4 text-center text-emerald-400">{team.wins}</td>
                <td className="px-4 py-4 text-center text-rose-400">{team.losses}</td>
                <td className="px-6 py-4 text-right font-bold text-blue-400 text-lg">{team.points}</td>
                <td className={`px-6 py-4 text-right font-medium ${team.nrr >= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                  {team.nrr > 0 ? '+' : ''}{team.nrr.toFixed(3)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

import React, { useState, useEffect } from 'react';
import { StandingsTable } from './components/StandingsTable';
import type { TeamStanding } from './components/StandingsTable';
import { ScenarioResults } from './components/ScenarioResults';
import type { ScenarioResult } from './components/ScenarioResults';
import { Trophy, Activity, Target } from 'lucide-react';

const API_URL = "http://127.0.0.1:8001";

function App() {
  const [standings, setStandings] = useState<TeamStanding[]>([]);
  const [targetTeam, setTargetTeam] = useState<string>("");
  const [targetRank, setTargetRank] = useState<number>(4);
  
  const [isSolving, setIsSolving] = useState(false);
  const [scenarioData, setScenarioData] = useState<{
    isPossible: boolean | null;
    message: string;
    scenario: ScenarioResult | null;
  }>({ isPossible: null, message: "", scenario: null });

  useEffect(() => {
    fetch(`${API_URL}/standings`)
      .then(res => res.json())
      .then(data => {
        if (data.teams) {
          setStandings(data.teams);
          if (data.teams.length > 0) {
            setTargetTeam(data.teams[0].team_id);
          }
        }
      })
      .catch(err => console.error("Failed to fetch standings:", err));
  }, []);

  const handleGenerate = async () => {
    if (!targetTeam) return;
    
    setIsSolving(true);
    setScenarioData({ isPossible: null, message: "", scenario: null });
    
    try {
      const response = await fetch(`${API_URL}/scenarios/solve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target_team: targetTeam, target_rank: targetRank })
      });
      
      const data = await response.json();
      
      setScenarioData({
        isPossible: data.is_possible,
        message: data.message,
        scenario: data.scenarios && data.scenarios.length > 0 ? data.scenarios[0] : null
      });
    } catch (error) {
      console.error(error);
      setScenarioData({
        isPossible: false,
        message: "Failed to connect to the Optimization Engine. Is the FastAPI backend running?",
        scenario: null
      });
    } finally {
      setIsSolving(false);
    }
  };

  return (
    <div className="min-h-screen bg-[var(--background)] text-[var(--foreground)] selection:bg-blue-500/30">
      <div className="max-w-7xl mx-auto p-4 md:p-8">
        
        {/* Header */}
        <header className="mb-12 flex items-center justify-between">
          <div>
            <h1 className="text-3xl md:text-5xl font-extrabold tracking-tight bg-gradient-to-r from-blue-400 to-cyan-300 bg-clip-text text-transparent mb-2 flex items-center gap-3">
              <Trophy className="w-10 h-10 text-blue-400" />
              Dynamic IPL Re-Optimizer
            </h1>
            <p className="text-slate-400 text-lg">Inverse Constraint Engine for Playoff Qualification</p>
          </div>
          <div className="hidden md:flex items-center gap-2 px-4 py-2 bg-slate-800 rounded-full border border-slate-700 text-sm font-medium">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
            Engine Online
          </div>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          
          {/* Left Column: Standings */}
          <div className="lg:col-span-7">
            <StandingsTable standings={standings} />
          </div>

          {/* Right Column: Controls & Results */}
          <div className="lg:col-span-5 space-y-8">
            
            {/* Control Panel */}
            <div className="bg-[var(--card)] rounded-xl border border-[var(--border)] shadow-xl p-6 relative overflow-hidden">
              <div className="absolute top-0 right-0 p-4 opacity-5 pointer-events-none">
                <Target className="w-32 h-32" />
              </div>
              
              <h2 className="text-xl font-bold mb-6 flex items-center gap-2">
                <Activity className="w-5 h-5 text-blue-400" />
                Scenario Configurator
              </h2>
              
              <div className="space-y-5 relative z-10">
                <div>
                  <label className="block text-sm font-medium text-slate-400 mb-1.5">Target Team</label>
                  <select 
                    value={targetTeam}
                    onChange={(e) => setTargetTeam(e.target.value)}
                    className="w-full bg-slate-800/50 border border-slate-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-blue-500/50 transition-all"
                  >
                    {standings.map(t => (
                      <option key={t.team_id} value={t.team_id}>{t.team_id}</option>
                    ))}
                  </select>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-slate-400 mb-1.5">Target Rank Requirement</label>
                  <div className="flex items-center gap-4">
                    <input 
                      type="range" 
                      min="1" 
                      max="10" 
                      value={targetRank}
                      onChange={(e) => setTargetRank(Number(e.target.value))}
                      className="w-full h-2 bg-slate-700 rounded-lg appearance-none cursor-pointer accent-blue-500"
                    />
                    <div className="w-16 h-10 bg-slate-800 rounded-lg flex items-center justify-center font-mono font-bold text-lg border border-slate-700">
                      Top {targetRank}
                    </div>
                  </div>
                </div>

                <button
                  onClick={handleGenerate}
                  disabled={isSolving || standings.length === 0}
                  className="w-full mt-4 bg-gradient-to-r from-blue-600 to-blue-500 hover:from-blue-500 hover:to-blue-400 text-white font-bold py-3.5 px-6 rounded-lg shadow-lg shadow-blue-500/25 transition-all transform active:scale-[0.98] disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                >
                  {isSolving ? 'Computing Path...' : 'Initialize Heuristic Search'}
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
      </div>
    </div>
  );
}

export default App;

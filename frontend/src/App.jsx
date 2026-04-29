import React, { useState, useEffect } from 'react';
import { 
  Activity, ShieldAlert, ShieldCheck, Crosshair, 
  Terminal, Server, Globe, Database, Network
} from 'lucide-react';
import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer,
  BarChart, Bar, Cell
} from 'recharts';

const STAGES = [
  "Reconnaissance", "Weaponization", "Delivery", 
  "Exploitation", "Installation", "Command & Control", "Actions on Objectives"
];

const STAGE_COLORS = {
  "Reconnaissance": "#3b82f6",
  "Weaponization": "#8b5cf6",
  "Delivery": "#a855f7",
  "Exploitation": "#f59e0b",
  "Installation": "#ef4444",
  "Command & Control": "#b91c1c",
  "Actions on Objectives": "#7f1d1d"
};

export default function App() {
  const [metrics, setMetrics] = useState({
    current_stage: "Safe",
    stage_probabilities: {},
    total_events: 0,
    severity_distribution: {},
    recent_events: []
  });
  
  const [wsStatus, setWsStatus] = useState('Connecting...');

  useEffect(() => {
    const connectWs = () => {
      const ws = new WebSocket('ws://localhost:8000/ws/stream');
      
      ws.onopen = () => setWsStatus('Connected (Live)');
      ws.onclose = () => {
        setWsStatus('Disconnected - Retrying...');
        setTimeout(connectWs, 3000);
      };
      
      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          setMetrics(data);
        } catch (e) {
          console.error("Failed to parse websocket message", e);
        }
      };
      return ws;
    };
    
    const ws = connectWs();
    return () => ws.close();
  }, []);

  // Format chart data
  const probChartData = Object.keys(metrics.stage_probabilities).map(key => ({
    name: key,
    probability: metrics.stage_probabilities[key]
  }));

  const activeStageIndex = STAGES.indexOf(metrics.current_stage);

  return (
    <div className="p-6 md:p-8 max-w-[1920px] mx-auto min-h-screen">
      {/* Header */}
      <header className="flex flex-col md:flex-row justify-between items-start md:items-center mb-8 gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white flex items-center gap-3 font-mono">
            <ShieldAlert className="text-cyber-red animate-pulse" size={32} />
            DARK INTELLIGENCE <span className="text-cyber-red neon-text-red">NEXUS</span>
          </h1>
          <p className="text-slate-400 mt-2 flex items-center gap-2">
            <span className={`w-2 h-2 rounded-full ${wsStatus.includes('Live') ? 'bg-cyber-green shadow-[0_0_8px_#00ff41]' : 'bg-yellow-500'}`}></span>
            {wsStatus} | Wazuh SIEM Link
          </p>
        </div>
        <div className="glass-panel px-6 py-4 flex gap-8">
          <div className="flex flex-col">
            <span className="text-xs text-slate-500 uppercase tracking-wider">Total Events</span>
            <span className="text-2xl font-bold font-mono text-cyber-blue">{metrics.total_events}</span>
          </div>
          <div className="flex flex-col">
            <span className="text-xs text-slate-500 uppercase tracking-wider">Current Stage</span>
            <span className={`text-2xl font-bold font-mono ${activeStageIndex >= 4 ? 'text-cyber-red' : 'text-yellow-400'}`}>
              {metrics.current_stage}
            </span>
          </div>
        </div>
      </header>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        
        {/* Left Column: Live Feed & Timeline */}
        <div className="xl:col-span-2 flex flex-col gap-6">
          
          {/* Kill Chain Pipeline */}
          <section className="glass-panel p-6">
            <h2 className="text-lg font-medium text-white mb-6 flex items-center gap-2 border-b border-white/10 pb-2">
              <Crosshair size={20} className="text-cyber-blue" />
              Kill Chain Progression
            </h2>
            <div className="flex justify-between items-center relative py-4">
              <div className="absolute left-0 top-1/2 w-full h-1 bg-slate-800 -z-10 -translate-y-1/2 rounded-full"></div>
              {STAGES.map((stage, idx) => {
                const isActive = idx === activeStageIndex;
                const isPast = idx < activeStageIndex;
                return (
                  <div key={stage} className="flex flex-col items-center gap-3 relative group">
                    <div 
                      className={`w-6 h-6 rounded-full border-2 transition-all duration-500 z-10 flex items-center justify-center
                        ${isActive ? 'bg-cyber-red border-cyber-red scale-150 shadow-[0_0_15px_#ff003c]' : 
                          isPast ? 'bg-cyber-blue border-cyber-blue shadow-[0_0_10px_#00f0ff]' : 'bg-slate-900 border-slate-700'}`}
                    >
                      {isPast && <div className="w-2 h-2 rounded-full bg-white"></div>}
                      {isActive && <div className="w-3 h-3 rounded-full bg-white animate-ping"></div>}
                    </div>
                    <span className={`text-xs font-medium whitespace-nowrap hidden md:block absolute top-10
                      ${isActive ? 'text-white' : 'text-slate-500'}`}>
                      {stage}
                    </span>
                    
                    {/* Tooltip on hover */}
                    <div className="absolute -top-12 opacity-0 group-hover:opacity-100 transition-opacity bg-slate-900 text-xs px-3 py-2 rounded pointer-events-none whitespace-nowrap z-20 border border-slate-700 shadow-xl">
                      {stage} ({metrics.stage_probabilities[stage] || 0}%)
                    </div>
                  </div>
                );
              })}
            </div>
          </section>

          {/* Probability Chart */}
          <section className="glass-panel p-6 min-h-[300px]">
            <h2 className="text-lg font-medium text-white mb-4 flex items-center gap-2 border-b border-white/10 pb-2">
              <Activity size={20} className="text-cyber-green" />
              Stage Transition Probability Mapping
            </h2>
            <div className="h-[250px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={probChartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" vertical={false} />
                  <XAxis dataKey="name" tick={{fill: '#6b7280', fontSize: 11}} axisLine={{stroke: '#374151'}} tickFormatter={(v) => v.split(' ')[0]} />
                  <YAxis tick={{fill: '#6b7280', fontSize: 11}} axisLine={{stroke: '#374151'}} />
                  <RechartsTooltip 
                    cursor={{fill: '#1f2937'}}
                    contentStyle={{backgroundColor: '#0a0a0f', borderColor: '#374151', color: '#fff'}}
                  />
                  <Bar dataKey="probability" radius={[4, 4, 0, 0]}>
                    {probChartData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={STAGE_COLORS[entry.name] || '#374151'} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </section>

        </div>

        {/* Right Column: Active Threats & Logs */}
        <div className="flex flex-col gap-6">
          
          {/* Defense Recommendations */}
          <section className="glass-panel p-6 bg-gradient-to-b from-cyber-surface to-cyber-bg border-t-2 border-t-cyber-blue">
            <h2 className="text-lg font-medium text-white mb-4 flex items-center gap-2">
              <ShieldCheck size={20} className="text-cyber-blue" />
              Active Defense Strategy
            </h2>
            {metrics.recent_events.length > 0 ? (
              <div className="bg-slate-900/50 rounded-lg p-4 font-mono text-sm border border-slate-700/50 text-cyber-blue/90 leading-relaxed shadow-[inset_0_0_10px_rgba(0,0,0,0.5)]">
                &gt; {metrics.recent_events[metrics.recent_events.length - 1].recommended_action}
              </div>
            ) : (
              <div className="text-slate-500 italic text-sm">Monitoring for threats...</div>
            )}
          </section>

          {/* Live Alert Feed */}
          <section className="glass-panel flex-grow flex flex-col overflow-hidden max-h-[600px]">
             <div className="p-4 border-b border-white/5 flex justify-between items-center bg-slate-900/30">
               <h2 className="text-lg font-medium text-white flex items-center gap-2">
                 <Terminal size={20} className="text-slate-400" />
                 Live Threat Feed
               </h2>
               <div className="animate-pulse w-3 h-3 bg-cyber-red rounded-full shadow-[0_0_8px_#ff003c]"></div>
             </div>
             
             <div className="flex-grow overflow-y-auto p-4 space-y-3">
                {[...metrics.recent_events].reverse().map((event, idx) => (
                  <div key={`${event.alert.id}-${idx}`} className="bg-slate-900/80 rounded-md p-3 border border-slate-800 hover:border-slate-600 transition-colors">
                    <div className="flex justify-between items-start mb-2">
                      <span className="text-xs font-mono text-slate-500">{new Date(event.alert.timestamp).toLocaleTimeString()}</span>
                      <span className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded-sm ${
                        event.alert.rule_level >= 12 ? 'bg-red-500/20 text-red-500 border border-red-500/30' :
                        event.alert.rule_level >= 8 ? 'bg-orange-500/20 text-orange-500 border border-orange-500/30' :
                        'bg-blue-500/20 text-blue-400 border border-blue-500/30'
                      }`}>
                        Level {event.alert.rule_level}
                      </span>
                    </div>
                    <div className="text-sm font-medium text-slate-200 mb-1 leading-snug">
                      {event.alert.rule_description}
                    </div>
                    <div className="flex justify-between items-center mt-3 pt-2 border-t border-slate-800/50">
                      <div className="flex gap-3 text-xs text-slate-400 font-mono">
                        <span className="flex items-center gap-1"><Network size={12}/> {event.alert.src_ip || 'N/A'}</span>
                        <span className="flex items-center gap-1"><Server size={12}/> {event.alert.agent_name}</span>
                      </div>
                      <span className="text-[10px] text-cyber-blue/80 bg-cyber-blue/10 px-1.5 py-0.5 rounded">{event.kill_chain_stage}</span>
                    </div>
                    {event.ioc_matched && (
                      <div className="mt-2 text-xs text-cyber-red flex items-center gap-1 font-bold">
                        <ShieldAlert size={12} /> KNOWN MALICIOUS IOC
                      </div>
                    )}
                  </div>
                ))}
                {metrics.recent_events.length === 0 && (
                  <div className="h-full flex items-center justify-center text-slate-500 text-sm py-10">
                    Awaiting telemetry stream...
                  </div>
                )}
             </div>
          </section>

        </div>
      </div>
    </div>
  );
}

import React from 'react';

const PacketFlow = ({ status }) => {
  const isAttack = status === 'ATTACK';

  return (
    <div className="card p-4 mt-4">
      <h2 className="text-sm font-semibold text-slate-200 mb-3">
        Live Packet Flow
      </h2>
      <div className="relative flex items-center justify-between text-xs text-slate-400">
        {/* Left node */}
        <div className="flex flex-col items-center gap-1">
          <div className="h-10 w-10 rounded-xl border border-slate-600 bg-slate-900/80 flex items-center justify-center shadow-md shadow-slate-900/60">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          </div>
          <span className="text-[11px] uppercase tracking-wide">Source</span>
        </div>

        {/* Animated path */}
        <div className="relative flex-1 mx-4 h-12 flex items-center">
          <div className="w-full h-0.5 bg-slate-700/70 rounded-full" />

          {/* Moving packet */}
          <div
            className={`packet-dot absolute h-4 w-4 rounded-full shadow-lg shadow-emerald-500/40
              ${isAttack ? 'bg-red-400 packet-dot-attack' : 'bg-emerald-400 packet-dot-safe'}`}
          />
        </div>

        {/* Right node */}
        <div className="flex flex-col items-center gap-1">
          <div className="h-10 w-10 rounded-xl border border-slate-600 bg-slate-900/80 flex items-center justify-center shadow-md shadow-slate-900/60">
            <span
              className={`w-2 h-2 rounded-full ${
                isAttack ? 'bg-red-400 animate-pulse' : 'bg-emerald-400 animate-pulse'
              }`}
            />
          </div>
          <span className="text-[11px] uppercase tracking-wide">Sink / Node</span>
        </div>
      </div>

      <p className="mt-3 text-[11px] text-slate-500">
        {isAttack
          ? 'Packets highlighted in red indicate potential DoS attack traffic.'
          : 'Packets highlighted in green indicate normal traffic.'}
      </p>
    </div>
  );
};

export default PacketFlow;


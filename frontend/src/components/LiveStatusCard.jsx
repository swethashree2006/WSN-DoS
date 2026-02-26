import React from 'react';

const LiveStatusCard = ({ status, alert, timestamp }) => {
  const isAttack = status === 'ATTACK';

  return (
    <div className="card p-6 flex items-center justify-between gap-4">
      <div>
        <h2 className="text-lg font-semibold text-slate-200">Live Status</h2>
        <p className="mt-2 text-3xl font-bold">
          {isAttack ? (
            <span className="text-accentRed">ATTACK</span>
          ) : (
            <span className="text-accentGreen">SAFE</span>
          )}
        </p>
        {timestamp && (
          <p className="mt-2 text-xs text-slate-400">Last update: {timestamp}</p>
        )}
      </div>

      {/* Animated status indicator */}
      <div className="flex items-center gap-3">
        <div className="relative flex">
          <span
            className={`absolute inline-flex h-10 w-10 rounded-full ${
              isAttack ? 'bg-red-500/40' : 'bg-emerald-500/40'
            } animate-ping-slow`}
          />
          <span
            className={`relative inline-flex h-10 w-10 rounded-full border-2 ${
              isAttack
                ? 'border-accentRed bg-red-500/60'
                : 'border-accentGreen bg-emerald-500/60'
            } shadow-lg`}
          />
        </div>
        <div className="flex flex-col text-xs text-slate-300">
          <span>Live monitoring</span>
          <span className="text-[10px] text-slate-500">
            Auto-refresh every 2 seconds
          </span>
        </div>
      </div>
    </div>
  );
};

export default LiveStatusCard;
import React, { useState } from 'react';

const isAttackLog = (log) => {
  if (log.status === 'ATTACK') return true;
  if (typeof log.prediction === 'number') return log.prediction === 1;
  if (typeof log.prediction === 'string') {
    return log.prediction.toLowerCase() !== 'normal';
  }
  return false;
};

const LogsTable = ({ logs, loading }) => {
  const [expandedKey, setExpandedKey] = useState(null);

  const toggleRow = (key) => {
    setExpandedKey((prev) => (prev === key ? null : key));
  };
  return (
    <div className="card p-4 mt-6">
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-lg font-semibold text-slate-200">Prediction Logs</h2>
        <span className="text-xs text-slate-400">
          {loading ? 'Refreshing…' : `Total: ${logs.length}`}
        </span>
      </div>

      <div className="overflow-x-auto max-h-80">
        <table className="min-w-full text-sm text-left">
          <thead className="bg-slate-900/70 text-slate-300 sticky top-0">
            <tr>
              <th className="px-3 py-2 font-medium">Timestamp (UTC)</th>
              <th className="px-3 py-2 font-medium">Prediction</th>
              <th className="px-3 py-2 font-medium">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {logs.length === 0 && !loading && (
              <tr>
                <td
                  colSpan={3}
                  className="px-3 py-4 text-center text-slate-500"
                >
                  No logs yet. Waiting for live predictions…
                </td>
              </tr>
            )}
            {logs.map((log, idx) => {
              const attack = isAttackLog(log);
              const statusText = attack ? 'DoS Attack Detected' : 'SAFE';
              const rowKey = `${log.timestamp}-${idx}`;
              const isExpanded = expandedKey === rowKey;

              // All packet features except meta fields
              const featureEntries = Object.entries(log).filter(
                ([key]) =>
                  !['timestamp', 'prediction', 'status', 'packet_index'].includes(key),
              );

              return (
                <>
                  <tr
                    key={rowKey}
                    className="hover:bg-slate-900/40 cursor-pointer"
                    onClick={() => toggleRow(rowKey)}
                  >
                    <td className="px-3 py-2 text-slate-300">
                      <div className="flex items-center gap-2">
                        <span
                          className={`inline-block h-2 w-2 rounded-full ${
                            isExpanded ? 'bg-emerald-400' : 'bg-slate-500'
                          }`}
                        />
                        <span>{log.timestamp}</span>
                      </div>
                    </td>
                    <td className="px-3 py-2">
                      <span
                        className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-semibold ${
                          attack
                            ? 'bg-red-900/70 text-red-200'
                            : 'bg-emerald-900/60 text-emerald-200'
                        }`}
                      >
                        {log.prediction}
                      </span>
                    </td>
                    <td className="px-3 py-2">
                      <span
                        className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-semibold ${
                          attack
                            ? 'bg-red-800/70 text-red-100'
                            : 'bg-emerald-700/80 text-emerald-100'
                        }`}
                      >
                        {statusText}
                      </span>
                    </td>
                  </tr>
                  {isExpanded && featureEntries.length > 0 && (
                    <tr key={`${rowKey}-details`} className="bg-slate-950/60">
                      <td colSpan={3} className="px-3 py-3 text-[11px] text-slate-300">
                        <div className="grid gap-2 sm:grid-cols-2">
                          {featureEntries.map(([key, value]) => (
                            <div
                              key={key}
                              className="flex items-center justify-between gap-2 border border-slate-800/80 rounded-md px-2 py-1 bg-slate-900/60"
                            >
                              <span className="font-medium text-slate-400 truncate">
                                {key}
                              </span>
                              <span className="text-slate-200 text-right truncate max-w-[60%]">
                                {String(value)}
                              </span>
                            </div>
                          ))}
                        </div>
                      </td>
                    </tr>
                  )}
                </>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default LogsTable;
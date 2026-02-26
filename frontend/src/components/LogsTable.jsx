import React from 'react';

const LogsTable = ({ logs, loading }) => {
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
              const isAttack = log.status === 'ATTACK';
              return (
                <tr key={`${log.timestamp}-${idx}`} className="hover:bg-slate-900/40">
                  <td className="px-3 py-2 text-slate-300">{log.timestamp}</td>
                  <td className="px-3 py-2">
                    <span
                      className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-semibold ${
                        isAttack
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
                        isAttack
                          ? 'bg-red-800/70 text-red-100'
                          : 'bg-emerald-700/80 text-emerald-100'
                      }`}
                    >
                      {log.status}
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default LogsTable;
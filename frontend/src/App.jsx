import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { MdSecurity, MdDownload } from 'react-icons/md';
import LiveStatusCard from './components/LiveStatusCard.jsx';
import AlertBanner from './components/AlertBanner.jsx';
import LogsTable from './components/LogsTable.jsx';
import AttackTrends from './components/AttackTrends.jsx';
import PacketFlow from './components/PacketFlow.jsx';

// Adjust base URL if backend is hosted elsewhere
const API_BASE_URL = 'http://localhost:5000';

const App = () => {
  const [latest, setLatest] = useState(null);
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [backendHealthy, setBackendHealthy] = useState(true);
  const [isRunning, setIsRunning] = useState(false);
  const [lastAlertTimestamp, setLastAlertTimestamp] = useState(null);

  // Fetch latest prediction + logs
  // runPredict controls whether a new packet is predicted this tick.
  const fetchData = async (runPredict = false) => {
    try {
      setLoading(true);

      // When requested, trigger a new prediction (live streaming tick)
      if (runPredict) {
        const predictRes = await axios.get(`${API_BASE_URL}/predict-live`);
        setLatest(predictRes.data);
      }

      // Always refresh logs so UI stays in sync
      const logsRes = await axios.get(`${API_BASE_URL}/logs`);
      setLogs(logsRes.data.logs || []);
      setBackendHealthy(true);
    } catch (err) {
      console.error('Error fetching data:', err);
      setBackendHealthy(false);
    } finally {
      setLoading(false);
    }
  };

  const startSimulation = () => {
    if (!isRunning) {
      setIsRunning(true);
    }
  };

  const stopSimulation = () => {
    if (isRunning) {
      setIsRunning(false);
    }
  };

  useEffect(() => {
    let intervalId;

    const tick = () => {
      // When running, predict + refresh logs.
      // When stopped, only refresh logs (no new packets).
      fetchData(isRunning);
    };

    // Always run once when state changes so UI updates immediately
    tick();

    if (isRunning) {
      intervalId = setInterval(tick, 2000);
    }

    return () => {
      if (intervalId) {
        clearInterval(intervalId);
      }
    };
  }, [isRunning]);

  const handleDownloadLogs = () => {
    // Simple way: open the download URL in a new tab
    window.open(`${API_BASE_URL}/download-logs`, '_blank');
  };

  const status = latest?.status ?? 'SAFE';
  const alert = latest?.alert ?? false;
  const timestamp = latest?.timestamp ?? '';

  const startButtonLabel = isRunning ? 'Running' : logs.length > 0 ? 'Resume' : 'Start';

  // Browser push-style notifications for new attacks (works even when tab is in background,
  // as long as browser is open and permission is granted)
  useEffect(() => {
    if (!alert || !timestamp) return;
    if (!('Notification' in window)) return;
    if (timestamp === lastAlertTimestamp) return;

    const showNotification = () => {
      if (Notification.permission === 'granted') {
        new Notification('DoS Attack Detected', {
          body: `A packet was classified as DoS at ${timestamp}`,
          tag: 'dos-attack',
          renotify: true,
        });
        setLastAlertTimestamp(timestamp);
      }
    };

    if (Notification.permission === 'default') {
      Notification.requestPermission().then((perm) => {
        if (perm === 'granted') {
          showNotification();
        }
      });
    } else if (Notification.permission === 'granted') {
      showNotification();
    }
  }, [alert, timestamp, lastAlertTimestamp]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-slate-100">
      <div className="max-w-6xl mx-auto px-4 py-6">
        {/* Header */}
        <header className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-3">
            <div className="flex items-center justify-center h-10 w-10 rounded-lg bg-emerald-500/10 border border-emerald-400/50 shadow-md shadow-emerald-500/30">
              <MdSecurity className="text-emerald-400 text-2xl" />
            </div>
            <div>
              <h1 className="text-xl sm:text-2xl font-semibold tracking-tight">
                DoS Attack Detection Dashboard
              </h1>
              <p className="text-xs text-slate-400">
                Live monitoring of simulated network traffic using Decision Tree model
              </p>
            </div>
          </div>
          <div className="flex flex-col items-end gap-2">
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={startSimulation}
                className={`px-3 py-1 rounded-md text-[11px] font-medium border transition-colors ${
                  isRunning
                    ? 'bg-emerald-700/60 text-emerald-100 border-emerald-500/60 cursor-default'
                    : 'bg-slate-900/80 text-emerald-300 border-emerald-500/60 hover:bg-emerald-900/60'
                }`}
              >
                {startButtonLabel}
              </button>
              <button
                type="button"
                onClick={stopSimulation}
                className={`px-3 py-1 rounded-md text-[11px] font-medium border transition-colors ${
                  !isRunning
                    ? 'bg-red-800/70 text-red-100 border-red-500/70 cursor-default'
                    : 'bg-slate-900/80 text-red-300 border-red-500/60 hover:bg-red-900/60'
                }`}
              >
                Stop
              </button>
            </div>
            <span
              className={`inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-medium border ${
                backendHealthy
                  ? 'bg-emerald-900/60 text-emerald-200 border-emerald-500/40'
                  : 'bg-red-900/60 text-red-200 border-red-500/40'
              }`}
            >
              <span
                className={`h-2 w-2 rounded-full mr-1 ${
                  backendHealthy ? 'bg-emerald-400 animate-pulse' : 'bg-red-400'
                }`}
              />
              {backendHealthy ? 'Backend online' : 'Backend error'}
            </span>
          </div>
        </header>

        {/* Main content */}
        <main>
          <div className="grid gap-4 md:grid-cols-3">
            <div className="md:col-span-2">
              <LiveStatusCard status={status} alert={alert} timestamp={timestamp} />
            </div>
            <div className="flex flex-col gap-3">
              <AlertBanner visible={alert} />
              <button
                type="button"
                onClick={handleDownloadLogs}
                className="card px-4 py-3 flex items-center justify-center gap-2 text-sm font-medium hover:bg-slate-800/80 transition-colors"
              >
                <MdDownload className="text-lg" />
                <span>Download Logs (CSV)</span>
              </button>
            </div>
          </div>

          {/* <PacketFlow status={status} /> */}
          <AttackTrends logs={logs} />
          <LogsTable logs={logs} loading={loading} />
        </main>

        {/* Footer */}
        <footer className="mt-6 text-[11px] text-slate-500 text-right">
          Auto-refresh interval: 2 seconds · 0 = Normal · 1 = DoS Attack
        </footer>
      </div>
    </div>
  );
};

export default App;
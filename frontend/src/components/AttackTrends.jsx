import React, { useMemo } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  Tooltip,
  Legend,
} from 'chart.js';
import { Line, Pie } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  Tooltip,
  Legend,
);

const AttackTrends = ({ logs }) => {
  const { lineData, lineOptions, pieData, pieOptions } = useMemo(() => {
    const labels = logs.map((log, idx) => `#${idx + 1}`);

    // Robust attack detection to handle multiple backend formats:
    // - status === 'ATTACK'
    // - numeric prediction === 1
    // - string prediction not equal to 'normal'
    const isAttackLog = (log) => {
      if (log.status === 'ATTACK') return true;
      if (typeof log.prediction === 'number') return log.prediction === 1;
      if (typeof log.prediction === 'string') {
        return log.prediction.toLowerCase() !== 'normal';
      }
      return false;
    };

    const attackSeries = logs.map((log) => (isAttackLog(log) ? 1 : 0));

    // Cumulative attacks over time for a clearer trend
    let cumulative = 0;
    const cumulativeSeries = attackSeries.map((val) => {
      cumulative += val;
      return cumulative;
    });

    const attackCount = logs.filter((l) => isAttackLog(l)).length;
    const safeCount = logs.length - attackCount;

    const lineDataInner = {
      labels,
      datasets: [
        {
          label: 'Cumulative Attacks',
          data: cumulativeSeries,
          borderColor: '#ef4444',
          backgroundColor: 'rgba(239, 68, 68, 0.2)',
          tension: 0.3,
          pointRadius: 2,
        },
      ],
    };

    const lineOptionsInner = {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: {
            color: '#e5e7eb',
          },
        },
      },
      scales: {
        x: {
          ticks: { color: '#9ca3af', maxRotation: 0 },
          grid: { color: 'rgba(55, 65, 81, 0.4)' },
        },
        y: {
          ticks: { color: '#9ca3af', precision: 0 },
          grid: { color: 'rgba(55, 65, 81, 0.4)' },
        },
      },
    };

    const pieDataInner = {
      labels: ['Safe', 'Attack'],
      datasets: [
        {
          data: [safeCount, attackCount],
          backgroundColor: ['#22c55e', '#ef4444'],
          borderColor: ['#16a34a', '#b91c1c'],
          borderWidth: 1,
        },
      ],
    };

    const pieOptionsInner = {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            color: '#e5e7eb',
          },
        },
      },
    };

    return {
      lineData: lineDataInner,
      lineOptions: lineOptionsInner,
      pieData: pieDataInner,
      pieOptions: pieOptionsInner,
    };
  }, [logs]);

  return (
    <div className="grid gap-4 lg:grid-cols-3 mt-6">
      <div className="card p-4 lg:col-span-2 h-64 sm:h-72">
        <h2 className="text-sm font-semibold text-slate-200 mb-2">
          Attack Trend Over Time
        </h2>
        {logs.length === 0 ? (
          <p className="text-xs text-slate-500 mt-4">
            Not enough data yet. Trend will appear as predictions are logged.
          </p>
        ) : (
          <Line data={lineData} options={lineOptions} />
        )}
      </div>

      <div className="card p-4 h-64 sm:h-72">
        <h2 className="text-sm font-semibold text-slate-200 mb-2">
          Attack vs Safe Ratio
        </h2>
        {logs.length === 0 ? (
          <p className="text-xs text-slate-500 mt-4">
            No packets processed yet. Ratio chart will appear once logs exist.
          </p>
        ) : (
          <Pie data={pieData} options={pieOptions} />
        )}
      </div>
    </div>
  );
};

export default AttackTrends;


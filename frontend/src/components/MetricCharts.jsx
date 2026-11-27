import React from 'react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
} from 'recharts';

function formatTimeLabel(isoStr, days) {
  const d = new Date(isoStr);
  if (Number.isNaN(d.getTime())) return isoStr;
  if (days <= 1) {
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }
  return d.toLocaleDateString([], { month: 'short', day: 'numeric' });
}

export function MetricLineChart({
  title,
  records,
  unit,
  color = '#0d9488',
  days = 7,
  baselineValue = null,
  baselineLabel = 'Baseline',
  emptyMessage = 'No real smartwatch records in this period.',
}) {
  const data = (records || []).map((r) => ({
    time: formatTimeLabel(r.recorded_at, days),
    value: Number(r.value),
    source: r.source_device || r.source_package,
  }));

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-semibold text-slate-800">{title}</h3>
        <span className="text-xs text-slate-500">{data.length} points</span>
      </div>

      {data.length === 0 ? (
        <div className="h-56 flex items-center justify-center text-sm text-slate-500 bg-slate-50 rounded-lg border border-dashed border-slate-200 px-4 text-center">
          {emptyMessage}
        </div>
      ) : (
        <div className="h-56">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={data} margin={{ top: 8, right: 12, left: -12, bottom: 4 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="time" tick={{ fontSize: 11, fill: '#64748b' }} />
              <YAxis tick={{ fontSize: 11, fill: '#64748b' }} unit={unit ? ` ${unit}` : ''} />
              <Tooltip
                formatter={(val) => [`${val} ${unit || ''}`, title]}
                contentStyle={{ borderRadius: '8px', borderColor: '#cbd5e1', fontSize: '12px' }}
              />
              {baselineValue != null && (
                <ReferenceLine
                  y={baselineValue}
                  stroke="#f59e0b"
                  strokeDasharray="4 4"
                  label={{ value: baselineLabel, position: 'insideTopRight', fill: '#b45309', fontSize: 11 }}
                />
              )}
              <Line
                type="monotone"
                dataKey="value"
                stroke={color}
                strokeWidth={2}
                dot={{ r: 3 }}
                activeDot={{ r: 5 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}

export function MetricBarChart({
  title,
  records,
  unit,
  color = '#0284c7',
  days = 7,
  baselineValue = null,
  emptyMessage = 'No real records in this period.',
}) {
  // Aggregate by date for daily totals (e.g. steps)
  const byDay = {};
  (records || []).forEach((r) => {
    const d = new Date(r.recorded_at);
    const key = Number.isNaN(d.getTime()) ? r.recorded_at : d.toLocaleDateString([], { month: 'short', day: 'numeric' });
    byDay[key] = (byDay[key] || 0) + Number(r.value);
  });
  const data = Object.entries(byDay).map(([day, value]) => ({ day, value: Math.round(value) }));

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-semibold text-slate-800">{title}</h3>
        <span className="text-xs text-slate-500">{data.length} days</span>
      </div>

      {data.length === 0 ? (
        <div className="h-56 flex items-center justify-center text-sm text-slate-500 bg-slate-50 rounded-lg border border-dashed border-slate-200 px-4 text-center">
          {emptyMessage}
        </div>
      ) : (
        <div className="h-56">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data} margin={{ top: 8, right: 12, left: -12, bottom: 4 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="day" tick={{ fontSize: 11, fill: '#64748b' }} />
              <YAxis tick={{ fontSize: 11, fill: '#64748b' }} />
              <Tooltip
                formatter={(val) => [`${val} ${unit || ''}`, title]}
                contentStyle={{ borderRadius: '8px', borderColor: '#cbd5e1', fontSize: '12px' }}
              />
              {baselineValue != null && (
                <ReferenceLine y={baselineValue} stroke="#f59e0b" strokeDasharray="4 4" />
              )}
              <Bar dataKey="value" fill={color} radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}

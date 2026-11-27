import React, { useState } from 'react';
import { Watch, Upload, Cpu, RefreshCw } from 'lucide-react';
import { api } from '../api/client';

export default function DeviceAndSimPanel({ deviceStatus, simulations, onRefresh }) {
  const [csvMetric, setCsvMetric] = useState('heart_rate');
  const [csvFile, setCsvFile] = useState(null);
  const [csvResult, setCsvResult] = useState(null);
  const [csvError, setCsvError] = useState('');

  const [simForm, setSimForm] = useState({
    simulated_hr: '82',
    simulated_steps: '1200',
    wearing_status: 'wearing',
    sos_pressed: false,
    notes: '',
  });
  const [simMsg, setSimMsg] = useState('');

  const handleCsvUpload = async (e) => {
    e.preventDefault();
    if (!csvFile) return;
    setCsvError('');
    setCsvResult(null);
    try {
      const res = await api.importCsv(csvMetric, csvFile);
      setCsvResult(res);
      onRefresh();
    } catch (err) {
      setCsvError(err.message);
    }
  };

  const handleSimulationSubmit = async (e) => {
    e.preventDefault();
    setSimMsg('');
    try {
      const res = await api.postSimulation({
        simulated_hr: simForm.simulated_hr ? Number(simForm.simulated_hr) : null,
        simulated_steps: simForm.simulated_steps ? Number(simForm.simulated_steps) : null,
        wearing_status: simForm.wearing_status,
        sos_pressed: simForm.sos_pressed,
        notes: simForm.notes || null,
      });
      setSimMsg(`Simulated event recorded: LED=${res.led_state}, Buzzer=${res.buzzer_state} (isolated from real smartwatch data)`);
      onRefresh();
    } catch (err) {
      setSimMsg(err.message);
    }
  };

  return (
    <div className="space-y-6">
      {/* Real Smartwatch Chain */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="text-base font-semibold text-slate-900 flex items-center gap-2">
              <Watch className="h-5 w-5 text-teal-600" /> Fire-Boltt Ninja 2 → Health Connect Sync
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Data path: Fire-Boltt Ninja 2 → Da Fit → Google Fit → Health Connect → PulseWatch Android App → FastAPI Backend
            </p>
          </div>
          <button
            type="button"
            onClick={onRefresh}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium hover:bg-slate-50"
          >
            <RefreshCw className="h-3.5 w-3.5" /> Refresh Status
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div className="rounded-lg bg-slate-50 border border-slate-100 p-3">
            <p className="text-xs text-slate-500">Last Synchronization</p>
            <p className="font-semibold text-slate-900 mt-0.5">
              {deviceStatus?.last_sync_at ? new Date(deviceStatus.last_sync_at).toLocaleString() : 'Never synced yet'}
            </p>
          </div>
          <div className="rounded-lg bg-slate-50 border border-slate-100 p-3">
            <p className="text-xs text-slate-500">Data Freshness</p>
            <p className={`font-semibold mt-0.5 ${deviceStatus?.is_stale ? 'text-amber-700' : 'text-emerald-700'}`}>
              {deviceStatus?.is_stale ? 'Stale / Waiting for Android Health Connect Sync' : 'Up to date'}
            </p>
          </div>
        </div>

        {deviceStatus?.recent_syncs?.length > 0 && (
          <div>
            <h4 className="text-xs font-semibold text-slate-500 uppercase mb-2">Recent Sync History</h4>
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="text-slate-500 border-b border-slate-200">
                  <tr>
                    <th className="py-1.5 pr-3">Time</th>
                    <th className="py-1.5 pr-3">Source</th>
                    <th className="py-1.5 pr-3">Inserted</th>
                    <th className="py-1.5 pr-3">Deduped</th>
                    <th className="py-1.5 pr-3">Rejected</th>
                    <th className="py-1.5">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {deviceStatus.recent_syncs.slice(0, 8).map((s) => (
                    <tr key={s.id} className="border-b border-slate-100">
                      <td className="py-1.5 pr-3">{new Date(s.synced_at).toLocaleString()}</td>
                      <td className="py-1.5 pr-3">{s.sync_source}</td>
                      <td className="py-1.5 pr-3">{s.records_inserted}</td>
                      <td className="py-1.5 pr-3">{s.records_deduplicated}</td>
                      <td className="py-1.5 pr-3">{s.records_rejected}</td>
                      <td className="py-1.5 capitalize">{s.status}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>

      {/* CSV Test Import */}
      <form onSubmit={handleCsvUpload} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
        <h3 className="text-base font-semibold text-slate-900 flex items-center gap-2">
          <Upload className="h-4 w-4 text-sky-600" /> CSV Test Data Import (Labeled as Simulated/Test Data)
        </h3>
        <p className="text-xs text-slate-500">
          Imported CSV records are strictly marked as test/simulated data and never mixed with real Fire-Boltt Ninja 2 baseline learning.
        </p>
        <div className="flex flex-wrap gap-3 items-center">
          <select
            value={csvMetric}
            onChange={(e) => setCsvMetric(e.target.value)}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white"
          >
            <option value="heart_rate">Heart Rate (bpm)</option>
            <option value="steps">Steps</option>
            <option value="sleep_duration">Sleep Duration (min)</option>
            <option value="spo2">SpO2 (%)</option>
          </select>
          <input
            type="file"
            accept=".csv"
            onChange={(e) => setCsvFile(e.target.files?.[0] || null)}
            className="text-sm"
          />
          <button type="submit" className="rounded-lg bg-sky-600 hover:bg-sky-700 text-white px-4 py-2 text-sm font-medium">
            Import Test CSV
          </button>
        </div>
        {csvError && <p className="text-xs text-red-600">{csvError}</p>}
        {csvResult && (
          <p className="text-xs text-emerald-700">
            Test CSV processed: {csvResult.records_inserted} inserted, {csvResult.records_deduplicated} deduplicated, {csvResult.records_rejected} rejected.
          </p>
        )}
      </form>

      {/* ESP32 Hardware Simulation */}
      <div className="bg-white rounded-xl border-2 border-dashed border-amber-300 p-5 shadow-sm space-y-4">
        <div>
          <span className="text-xs font-bold uppercase px-2 py-0.5 rounded bg-amber-100 text-amber-800">
            Simulated Hardware Demo Only
          </span>
          <h3 className="text-base font-semibold text-slate-900 mt-2 flex items-center gap-2">
            <Cpu className="h-5 w-5 text-amber-600" /> ESP32 Wearable & SOS Simulation
          </h3>
          <p className="text-xs text-slate-500">
            Demonstrates ESP32 LED/buzzer alerts, wearable removal detection, and hardware SOS button without mixing with real smartwatch readings.
          </p>
        </div>

        <form onSubmit={handleSimulationSubmit} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <input
            type="number"
            min={25}
            max={240}
            value={simForm.simulated_hr}
            onChange={(e) => setSimForm({ ...simForm, simulated_hr: e.target.value })}
            placeholder="Simulated HR (bpm)"
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
          <input
            type="number"
            min={0}
            value={simForm.simulated_steps}
            onChange={(e) => setSimForm({ ...simForm, simulated_steps: e.target.value })}
            placeholder="Simulated Steps"
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
          <select
            value={simForm.wearing_status}
            onChange={(e) => setSimForm({ ...simForm, wearing_status: e.target.value })}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white"
          >
            <option value="wearing">Wearing Watch</option>
            <option value="removed">Watch Removed</option>
          </select>
          <label className="flex items-center gap-2 text-sm text-slate-700 px-2">
            <input
              type="checkbox"
              checked={simForm.sos_pressed}
              onChange={(e) => setSimForm({ ...simForm, sos_pressed: e.target.checked })}
            />
            Hardware SOS Pressed
          </label>
          <button type="submit" className="sm:col-span-2 lg:col-span-4 rounded-lg bg-amber-600 hover:bg-amber-700 text-white py-2 text-sm font-medium">
            Send ESP32 Simulation Event
          </button>
        </form>

        {simMsg && <p className="text-xs font-medium text-amber-800">{simMsg}</p>}

        {simulations?.length > 0 && (
          <div className="space-y-1.5 text-xs">
            {simulations.slice(0, 5).map((sim) => (
              <div key={sim.id} className="flex flex-wrap justify-between bg-amber-50/60 px-3 py-2 rounded border border-amber-100">
                <span>
                  [SIMULATED] HR: {sim.simulated_hr ?? '—'} bpm | Steps: {sim.simulated_steps ?? '—'} | Wearing: {sim.wearing_status} | LED: <strong>{sim.led_state}</strong> | Buzzer: <strong>{sim.buzzer_state}</strong>
                </span>
                <span className="text-slate-400">{new Date(sim.recorded_at).toLocaleString()}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

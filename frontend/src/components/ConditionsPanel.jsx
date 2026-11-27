import React, { useState } from 'react';
import { AlertTriangle, HeartPulse, Wind, PlusCircle } from 'lucide-react';
import { api } from '../api/client';

export default function ConditionsPanel({
  healthProfile,
  symptoms,
  inhalerLogs,
  weather,
  onRefresh,
  emergencyText,
}) {
  const [savingProfile, setSavingProfile] = useState(false);
  const [hasAsthma, setHasAsthma] = useState(Boolean(healthProfile?.has_asthma));
  const [hasHeart, setHasHeart] = useState(Boolean(healthProfile?.has_heart_condition));
  const [actionPlan, setActionPlan] = useState(healthProfile?.asthma_action_plan || '');
  const [heartNotes, setHeartNotes] = useState(healthProfile?.heart_condition_notes || '');
  const [hrHigh, setHrHigh] = useState(healthProfile?.clinician_hr_high_bpm || '');
  const [minSteps, setMinSteps] = useState(healthProfile?.clinician_min_daily_steps || '');

  const [symptomForm, setSymptomForm] = useState({
    condition_type: 'asthma',
    symptom_name: '',
    severity: 'mild',
    wheezing: false,
    coughing: false,
    breathlessness: false,
    chest_discomfort: false,
    dizziness: false,
    palpitations: false,
    triggers: '',
    notes: '',
  });
  const [inhalerForm, setInhalerForm] = useState({ inhaler_type: 'Rescue Inhaler', puffs: 1, reason: '' });
  const [guidanceBanner, setGuidanceBanner] = useState('');
  const [msg, setMsg] = useState('');

  const saveProfile = async (e) => {
    e.preventDefault();
    setSavingProfile(true);
    setMsg('');
    try {
      await api.updateHealthProfile({
        has_asthma: hasAsthma,
        has_heart_condition: hasHeart,
        asthma_action_plan: actionPlan || null,
        heart_condition_notes: heartNotes || null,
        clinician_hr_high_bpm: hrHigh ? Number(hrHigh) : null,
        clinician_min_daily_steps: minSteps ? Number(minSteps) : null,
      });
      setMsg('Condition profile & clinician thresholds saved.');
      onRefresh();
    } catch (err) {
      setMsg(err.message);
    } finally {
      setSavingProfile(false);
    }
  };

  const submitSymptom = async (e) => {
    e.preventDefault();
    setGuidanceBanner('');
    try {
      const res = await api.logSymptom({
        ...symptomForm,
        triggers: symptomForm.triggers
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean),
        weather_temp_c: weather?.available ? weather.temperature_c : null,
        weather_humidity: weather?.available ? weather.humidity_percent : null,
        weather_condition: weather?.available ? weather.condition : null,
      });
      if (res.emergency_guidance) {
        setGuidanceBanner(res.emergency_guidance);
      }
      setSymptomForm({
        condition_type: 'asthma',
        symptom_name: '',
        severity: 'mild',
        wheezing: false,
        coughing: false,
        breathlessness: false,
        chest_discomfort: false,
        dizziness: false,
        palpitations: false,
        triggers: '',
        notes: '',
      });
      onRefresh();
    } catch (err) {
      setMsg(err.message);
    }
  };

  const submitInhaler = async (e) => {
    e.preventDefault();
    try {
      await api.logInhaler({
        inhaler_type: inhalerForm.inhaler_type,
        puffs: Number(inhalerForm.puffs),
        reason: inhalerForm.reason || null,
      });
      setInhalerForm({ inhaler_type: 'Rescue Inhaler', puffs: 1, reason: '' });
      onRefresh();
    } catch (err) {
      setMsg(err.message);
    }
  };

  return (
    <div className="space-y-6">
      <div className="rounded-xl bg-amber-50 border border-amber-200 p-4 flex items-start gap-3 text-sm text-amber-900">
        <AlertTriangle className="h-5 w-5 text-amber-600 shrink-0 mt-0.5" />
        <div>
          <p className="font-semibold">Important Safety Notice</p>
          <p className="mt-0.5">
            The smartwatch cannot detect asthma attacks or heart attacks, and PulseWatch never changes prescribed medication.{' '}
            {emergencyText}
          </p>
        </div>
      </div>

      {guidanceBanner && (
        <div className="rounded-xl bg-red-600 text-white p-4 flex items-start gap-3 shadow-md">
          <AlertTriangle className="h-6 w-6 shrink-0 mt-0.5" />
          <div>
            <p className="font-bold">Seek Emergency Medical Assistance</p>
            <p className="text-sm mt-1">{guidanceBanner}</p>
          </div>
        </div>
      )}

      {msg && <div className="rounded-lg bg-teal-50 border border-teal-200 p-3 text-sm text-teal-800">{msg}</div>}

      {/* Condition Selection & Clinician Thresholds */}
      <form onSubmit={saveProfile} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
        <h3 className="text-base font-semibold text-slate-900">Health Conditions & Clinician-Configured Thresholds</h3>
        <div className="flex flex-wrap gap-6">
          <label className="flex items-center gap-2 text-sm font-medium text-slate-700">
            <input
              type="checkbox"
              checked={hasAsthma}
              onChange={(e) => setHasAsthma(e.target.checked)}
              className="h-4 w-4 text-teal-600 rounded"
            />
            <Wind className="h-4 w-4 text-sky-600" /> Asthma Support Enabled
          </label>
          <label className="flex items-center gap-2 text-sm font-medium text-slate-700">
            <input
              type="checkbox"
              checked={hasHeart}
              onChange={(e) => setHasHeart(e.target.checked)}
              className="h-4 w-4 text-teal-600 rounded"
            />
            <HeartPulse className="h-4 w-4 text-rose-600" /> Heart-Condition Monitoring Enabled
          </label>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Clinician High Heart-Rate Threshold (bpm)</label>
            <input
              type="number"
              min={60}
              max={220}
              value={hrHigh}
              onChange={(e) => setHrHigh(e.target.value)}
              placeholder="e.g. 110"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Clinician Minimum Daily Steps</label>
            <input
              type="number"
              min={100}
              max={50000}
              value={minSteps}
              onChange={(e) => setMinSteps(e.target.value)}
              placeholder="e.g. 2500"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
        </div>

        {hasAsthma && (
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Clinician-Provided Asthma Action Plan</label>
            <textarea
              rows={2}
              value={actionPlan}
              onChange={(e) => setActionPlan(e.target.value)}
              placeholder="Enter your doctor's written asthma action-plan steps..."
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
        )}

        {hasHeart && (
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Heart-Condition Monitoring Notes</label>
            <textarea
              rows={2}
              value={heartNotes}
              onChange={(e) => setHeartNotes(e.target.value)}
              placeholder="Clinician monitoring instructions..."
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
        )}

        <button
          type="submit"
          disabled={savingProfile}
          className="rounded-lg bg-teal-600 hover:bg-teal-700 text-white px-4 py-2 text-sm font-medium"
        >
          {savingProfile ? 'Saving...' : 'Save Condition Settings'}
        </button>
      </form>

      {/* Symptom & Inhaler Logging */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <form onSubmit={submitSymptom} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
          <h3 className="text-base font-semibold text-slate-900 flex items-center gap-2">
            <PlusCircle className="h-4 w-4 text-teal-600" /> Log Symptom
          </h3>
          <div className="grid grid-cols-2 gap-3">
            <select
              value={symptomForm.condition_type}
              onChange={(e) => setSymptomForm({ ...symptomForm, condition_type: e.target.value })}
              className="rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white"
            >
              <option value="asthma">Asthma</option>
              <option value="heart">Heart</option>
              <option value="general">General</option>
            </select>
            <select
              value={symptomForm.severity}
              onChange={(e) => setSymptomForm({ ...symptomForm, severity: e.target.value })}
              className="rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white"
            >
              <option value="mild">Mild</option>
              <option value="moderate">Moderate</option>
              <option value="severe">Severe</option>
            </select>
          </div>

          <input
            type="text"
            required
            value={symptomForm.symptom_name}
            onChange={(e) => setSymptomForm({ ...symptomForm, symptom_name: e.target.value })}
            placeholder="Symptom description (e.g. Shortness of breath)"
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />

          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 text-xs text-slate-700">
            {[
              ['wheezing', 'Wheezing'],
              ['coughing', 'Coughing'],
              ['breathlessness', 'Breathlessness'],
              ['chest_discomfort', 'Chest discomfort'],
              ['dizziness', 'Dizziness'],
              ['palpitations', 'Palpitations'],
            ].map(([key, label]) => (
              <label key={key} className="flex items-center gap-1.5">
                <input
                  type="checkbox"
                  checked={symptomForm[key]}
                  onChange={(e) => setSymptomForm({ ...symptomForm, [key]: e.target.checked })}
                />
                {label}
              </label>
            ))}
          </div>

          <input
            type="text"
            value={symptomForm.triggers}
            onChange={(e) => setSymptomForm({ ...symptomForm, triggers: e.target.value })}
            placeholder="Possible triggers (comma-separated: dust, smoke, cold air)"
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />

          <button type="submit" className="w-full rounded-lg bg-slate-900 hover:bg-slate-800 text-white py-2 text-sm font-medium">
            Save Symptom Record
          </button>
        </form>

        <form onSubmit={submitInhaler} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
          <h3 className="text-base font-semibold text-slate-900">Inhaler-Use Log (Asthma)</h3>
          <div className="grid grid-cols-2 gap-3">
            <input
              type="text"
              required
              value={inhalerForm.inhaler_type}
              onChange={(e) => setInhalerForm({ ...inhalerForm, inhaler_type: e.target.value })}
              placeholder="Inhaler name/type"
              className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
            <input
              type="number"
              min={1}
              max={20}
              required
              value={inhalerForm.puffs}
              onChange={(e) => setInhalerForm({ ...inhalerForm, puffs: e.target.value })}
              className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <input
            type="text"
            value={inhalerForm.reason}
            onChange={(e) => setInhalerForm({ ...inhalerForm, reason: e.target.value })}
            placeholder="Reason / context (optional)"
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
          <button type="submit" className="w-full rounded-lg bg-sky-600 hover:bg-sky-700 text-white py-2 text-sm font-medium">
            Log Inhaler Use
          </button>

          <div className="pt-3 border-t border-slate-100">
            <h4 className="text-xs font-semibold text-slate-500 uppercase mb-2">Recent Inhaler Logs</h4>
            {inhalerLogs.length === 0 ? (
              <p className="text-xs text-slate-400">No inhaler logs recorded yet.</p>
            ) : (
              <ul className="space-y-1.5 max-h-36 overflow-y-auto text-xs">
                {inhalerLogs.slice(0, 6).map((l) => (
                  <li key={l.id} className="flex justify-between bg-slate-50 px-2.5 py-1.5 rounded">
                    <span>
                      <strong>{l.inhaler_type}</strong> ({l.puffs} puffs) {l.reason ? `— ${l.reason}` : ''}
                    </span>
                    <span className="text-slate-400">{new Date(l.recorded_at).toLocaleString()}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </form>
      </div>

      {/* Symptom History */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
        <h3 className="text-base font-semibold text-slate-900 mb-3">Symptom History (with Environmental Snapshot)</h3>
        {symptoms.length === 0 ? (
          <p className="text-sm text-slate-500">No symptoms logged yet.</p>
        ) : (
          <div className="space-y-2">
            {symptoms.map((s) => (
              <div key={s.id} className="border border-slate-100 rounded-lg p-3 bg-slate-50 text-sm flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
                <div>
                  <span className="font-semibold text-slate-900">{s.symptom_name}</span>{' '}
                  <span className="text-xs uppercase px-2 py-0.5 rounded bg-slate-200 text-slate-700">{s.condition_type}</span>{' '}
                  <span
                    className={`text-xs uppercase px-2 py-0.5 rounded ${
                      s.severity === 'severe'
                        ? 'bg-red-100 text-red-700'
                        : s.severity === 'moderate'
                          ? 'bg-amber-100 text-amber-700'
                          : 'bg-emerald-100 text-emerald-700'
                    }`}
                  >
                    {s.severity}
                  </span>
                  {s.triggers?.length > 0 && (
                    <p className="text-xs text-slate-600 mt-1">Triggers: {s.triggers.join(', ')}</p>
                  )}
                  {s.weather_condition && (
                    <p className="text-xs text-slate-500 mt-0.5">
                      Weather context at log time: {s.weather_condition}, {s.weather_temp_c}°C, {s.weather_humidity}% humidity
                    </p>
                  )}
                </div>
                <span className="text-xs text-slate-400">{new Date(s.recorded_at).toLocaleString()}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

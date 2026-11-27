import React, { useState } from 'react';
import { Calendar as CalendarIcon, CheckCircle2, Trash2, Edit3 } from 'lucide-react';
import { api } from '../api/client';

export default function CalendarPanel({ events, alerts, symptoms, onRefresh }) {
  const [view, setView] = useState('weekly');
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState({
    event_type: 'medication',
    title: '',
    description: '',
    start_at: new Date().toISOString().slice(0, 16),
    recurrence: 'none',
  });
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const payload = {
        ...form,
        start_at: new Date(form.start_at).toISOString(),
        timezone_name: Intl.DateTimeFormat().resolvedOptions().timeZone || 'Asia/Kolkata',
      };
      if (editingId) {
        await api.updateCalendarEvent(editingId, payload);
        setEditingId(null);
      } else {
        await api.createCalendarEvent(payload);
      }
      setForm({
        event_type: 'medication',
        title: '',
        description: '',
        start_at: new Date().toISOString().slice(0, 16),
        recurrence: 'none',
      });
      onRefresh();
    } catch (err) {
      setError(err.message);
    }
  };

  const startEdit = (ev) => {
    setEditingId(ev.id);
    setForm({
      event_type: ev.event_type,
      title: ev.title,
      description: ev.description || '',
      start_at: new Date(ev.start_at).toISOString().slice(0, 16),
      recurrence: ev.recurrence || 'none',
    });
  };

  const toggleComplete = async (ev) => {
    await api.updateCalendarEvent(ev.id, {
      event_type: ev.event_type,
      title: ev.title,
      description: ev.description,
      start_at: ev.start_at,
      end_at: ev.end_at,
      timezone_name: ev.timezone_name,
      reminder_minutes_before: ev.reminder_minutes_before,
      recurrence: ev.recurrence,
      completed: !ev.completed,
    });
    onRefresh();
  };

  const now = new Date();
  const windowDays = view === 'daily' ? 1 : view === 'weekly' ? 7 : 30;
  const maxDate = new Date(now.getTime() + windowDays * 86400000);
  const filteredEvents = (events || []).filter((ev) => new Date(ev.start_at) <= maxDate);

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <h3 className="text-base font-semibold text-slate-900 flex items-center gap-2">
            <CalendarIcon className="h-5 w-5 text-teal-600" /> Patient Calendar & Reminders
          </h3>
          <div className="flex rounded-lg bg-slate-100 p-1 text-xs font-medium">
            {['daily', 'weekly', 'monthly'].map((v) => (
              <button
                key={v}
                type="button"
                onClick={() => setView(v)}
                className={`px-3 py-1 rounded-md capitalize ${view === v ? 'bg-white text-teal-700 shadow-sm' : 'text-slate-600'}`}
              >
                {v}
              </button>
            ))}
          </div>
        </div>

        <p className="text-xs text-slate-500 mb-4">
          Reminders are for your personal tracking only and never alter or prescribe medication schedules.
        </p>

        {error && <div className="mb-3 text-sm text-red-600">{error}</div>}

        <form onSubmit={handleSubmit} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 mb-6">
          <select
            value={form.event_type}
            onChange={(e) => setForm({ ...form, event_type: e.target.value })}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white"
          >
            <option value="medication">Medication Reminder</option>
            <option value="appointment">Doctor Appointment</option>
            <option value="checkin">Health Check-in</option>
            <option value="sleep">Sleep Schedule</option>
            <option value="followup">Follow-up</option>
          </select>
          <input
            type="text"
            required
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
            placeholder="Reminder title"
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
          <input
            type="datetime-local"
            required
            value={form.start_at}
            onChange={(e) => setForm({ ...form, start_at: e.target.value })}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
          <select
            value={form.recurrence}
            onChange={(e) => setForm({ ...form, recurrence: e.target.value })}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white"
          >
            <option value="none">One-time</option>
            <option value="daily">Daily</option>
            <option value="weekly">Weekly</option>
            <option value="monthly">Monthly</option>
          </select>
          <button type="submit" className="rounded-lg bg-teal-600 hover:bg-teal-700 text-white px-4 py-2 text-sm font-medium">
            {editingId ? 'Update Event' : 'Add Event'}
          </button>
        </form>

        {filteredEvents.length === 0 ? (
          <p className="text-sm text-slate-500">No reminders in this {view} window.</p>
        ) : (
          <div className="space-y-2">
            {filteredEvents.map((ev) => (
              <div
                key={ev.id}
                className="flex items-center justify-between gap-3 p-3 rounded-lg border border-slate-100 bg-slate-50"
              >
                <div className="flex items-center gap-3">
                  <button
                    type="button"
                    onClick={() => toggleComplete(ev)}
                    className={`p-1 rounded-full ${ev.completed ? 'text-emerald-600' : 'text-slate-400 hover:text-teal-600'}`}
                    title="Toggle completed"
                  >
                    <CheckCircle2 className="h-5 w-5" />
                  </button>
                  <div>
                    <p className={`text-sm font-medium ${ev.completed ? 'line-through text-slate-400' : 'text-slate-900'}`}>
                      {ev.title}
                    </p>
                    <p className="text-xs text-slate-500">
                      <span className="uppercase font-semibold">{ev.event_type}</span> •{' '}
                      {new Date(ev.start_at).toLocaleString()} ({ev.recurrence})
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button type="button" onClick={() => startEdit(ev)} className="text-slate-500 hover:text-teal-700 p-1">
                    <Edit3 className="h-4 w-4" />
                  </button>
                  <button
                    type="button"
                    onClick={async () => {
                      await api.deleteCalendarEvent(ev.id);
                      onRefresh();
                    }}
                    className="text-slate-500 hover:text-red-600 p-1"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Historical Alert & Symptom Dates */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
          <h4 className="text-sm font-semibold text-slate-800 mb-2">Historical Alert Dates</h4>
          {alerts.length === 0 ? (
            <p className="text-xs text-slate-500">No historical alerts.</p>
          ) : (
            <ul className="space-y-1.5 text-xs">
              {alerts.slice(0, 8).map((a) => (
                <li key={a.id} className="flex justify-between py-1 border-b border-slate-100">
                  <span className="font-medium text-slate-700">{a.title}</span>
                  <span className="text-slate-400">{new Date(a.created_at).toLocaleDateString()}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
          <h4 className="text-sm font-semibold text-slate-800 mb-2">Symptom Logging Dates</h4>
          {symptoms.length === 0 ? (
            <p className="text-xs text-slate-500">No symptoms logged.</p>
          ) : (
            <ul className="space-y-1.5 text-xs">
              {symptoms.slice(0, 8).map((s) => (
                <li key={s.id} className="flex justify-between py-1 border-b border-slate-100">
                  <span className="font-medium text-slate-700">{s.symptom_name} ({s.severity})</span>
                  <span className="text-slate-400">{new Date(s.recorded_at).toLocaleDateString()}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}

import React, { useState } from 'react';
import { PhoneCall, AlertOctagon, Trash2, UserPlus, CheckCircle, XCircle } from 'lucide-react';
import { api } from '../api/client';

export default function EmergencyPanel({ contacts, sosHistory, onRefresh, sosConfirmText }) {
  const [form, setForm] = useState({ name: '', relationship_label: '', phone_number: '', is_primary: false });
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [sosNote, setSosNote] = useState('');
  const [sosResult, setSosResult] = useState(null);
  const [sosError, setSosError] = useState('');
  const [sendingSos, setSendingSos] = useState(false);

  const addContact = async (e) => {
    e.preventDefault();
    await api.addEmergencyContact(form);
    setForm({ name: '', relationship_label: '', phone_number: '', is_primary: false });
    onRefresh();
  };

  const handleConfirmSos = async () => {
    setSendingSos(true);
    setSosError('');
    setSosResult(null);
    try {
      const res = await api.triggerSos({ source: 'web_dashboard', note: sosNote || 'Patient triggered SOS' });
      setSosResult(res);
      setConfirmOpen(false);
      setSosNote('');
      onRefresh();
    } catch (err) {
      setSosError(err.message || 'Failed to record SOS event. Check your internet connection.');
    } finally {
      setSendingSos(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Prominent SOS Card */}
      <div className="bg-red-50 border-2 border-red-300 rounded-2xl p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h3 className="text-lg font-bold text-red-900 flex items-center gap-2">
            <AlertOctagon className="h-6 w-6 text-red-600" /> Emergency SOS
          </h3>
          <p className="text-sm text-red-800 mt-1">
            Records an urgent SOS event in the backend, sends a Telegram alert to your configured caretaker, and displays your emergency contacts for immediate calling.
          </p>
        </div>
        <button
          type="button"
          onClick={() => setConfirmOpen(true)}
          className="rounded-xl bg-red-600 hover:bg-red-700 text-white font-bold px-6 py-3.5 text-base shadow-md transition shrink-0"
        >
          Trigger SOS Alert
        </button>
      </div>

      {confirmOpen && (
        <div className="bg-white border-2 border-red-400 rounded-xl p-5 shadow-lg space-y-3">
          <p className="font-semibold text-red-900">{sosConfirmText}</p>
          <input
            type="text"
            value={sosNote}
            onChange={(e) => setSosNote(e.target.value)}
            placeholder="Optional note (e.g. Feeling dizzy, please call me)"
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
          {sosError && <p className="text-sm text-red-600 font-medium">{sosError}</p>}
          <div className="flex gap-3">
            <button
              type="button"
              disabled={sendingSos}
              onClick={handleConfirmSos}
              className="rounded-lg bg-red-600 hover:bg-red-700 text-white px-4 py-2 text-sm font-semibold"
            >
              {sendingSos ? 'Sending SOS...' : 'Confirm & Send SOS'}
            </button>
            <button
              type="button"
              onClick={() => setConfirmOpen(false)}
              className="rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 px-4 py-2 text-sm font-medium"
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      {sosResult && (
        <div
          className={`rounded-xl border p-4 flex items-start gap-3 ${
            sosResult.telegram_sent ? 'bg-emerald-50 border-emerald-300 text-emerald-900' : 'bg-amber-50 border-amber-300 text-amber-900'
          }`}
        >
          {sosResult.telegram_sent ? <CheckCircle className="h-5 w-5 text-emerald-600 shrink-0" /> : <XCircle className="h-5 w-5 text-amber-600 shrink-0" />}
          <div className="text-sm">
            <p className="font-semibold">SOS Event Recorded (#{sosResult.id})</p>
            <p>
              Telegram notification status: <strong>{sosResult.telegram_sent ? 'Delivered' : 'Not Delivered'}</strong> — {sosResult.telegram_status}
            </p>
          </div>
        </div>
      )}

      {/* Contacts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
          <h3 className="text-base font-semibold text-slate-900">Saved Emergency Contacts</h3>
          {contacts.length === 0 ? (
            <p className="text-sm text-slate-500">No emergency contacts saved yet.</p>
          ) : (
            <div className="space-y-2.5">
              {contacts.map((c) => (
                <div key={c.id} className="flex items-center justify-between p-3 rounded-lg bg-slate-50 border border-slate-100">
                  <div>
                    <p className="text-sm font-semibold text-slate-900">
                      {c.name} {c.is_primary && <span className="text-xs bg-teal-100 text-teal-800 px-2 py-0.5 rounded ml-1">Primary</span>}
                    </p>
                    <p className="text-xs text-slate-500">
                      {c.relationship_label} • {c.phone_number}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <a
                      href={`tel:${c.phone_number}`}
                      className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white px-3 py-1.5 text-xs font-medium"
                    >
                      <PhoneCall className="h-3.5 w-3.5" /> Call
                    </a>
                    <button
                      type="button"
                      onClick={async () => {
                        await api.deleteEmergencyContact(c.id);
                        onRefresh();
                      }}
                      className="text-slate-400 hover:text-red-600 p-1"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <form onSubmit={addContact} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
          <h3 className="text-base font-semibold text-slate-900 flex items-center gap-2">
            <UserPlus className="h-4 w-4 text-teal-600" /> Add Emergency Contact
          </h3>
          <input
            type="text"
            required
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            placeholder="Contact full name"
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
          <input
            type="text"
            required
            value={form.relationship_label}
            onChange={(e) => setForm({ ...form, relationship_label: e.target.value })}
            placeholder="Relationship (e.g. Spouse, Parent, Sibling)"
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
          <input
            type="tel"
            required
            value={form.phone_number}
            onChange={(e) => setForm({ ...form, phone_number: e.target.value })}
            placeholder="Phone number (e.g. +919876543210)"
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
          <label className="flex items-center gap-2 text-sm text-slate-700">
            <input
              type="checkbox"
              checked={form.is_primary}
              onChange={(e) => setForm({ ...form, is_primary: e.target.checked })}
            />
            Set as Primary Contact
          </label>
          <button type="submit" className="w-full rounded-lg bg-teal-600 hover:bg-teal-700 text-white py-2 text-sm font-medium">
            Save Emergency Contact
          </button>
        </form>
      </div>

      {/* SOS History */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
        <h3 className="text-base font-semibold text-slate-900 mb-3">SOS Event History</h3>
        {sosHistory.length === 0 ? (
          <p className="text-sm text-slate-500">No SOS events recorded.</p>
        ) : (
          <div className="space-y-2 text-xs">
            {sosHistory.map((ev) => (
              <div key={ev.id} className="flex flex-wrap justify-between gap-2 p-2.5 rounded bg-slate-50 border border-slate-100">
                <span>
                  <strong>{new Date(ev.triggered_at).toLocaleString()}</strong> ({ev.source}) — {ev.note || 'SOS triggered'}
                </span>
                <span className={ev.telegram_sent ? 'text-emerald-700 font-medium' : 'text-amber-700'}>
                  {ev.telegram_status}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

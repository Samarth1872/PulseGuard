import React, { useCallback, useEffect, useState } from 'react';
import {
  Activity,
  AlertTriangle,
  Bell,
  Calendar,
  CloudSun,
  Cpu,
  FileBarChart2,
  Footprints,
  HeartPulse,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  PhoneCall,
  RefreshCw,
  ShieldAlert,
  TrendingUp,
  User,
  Volume2,
  VolumeX,
  Wind,
  X,
} from 'lucide-react';
import { api } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { useVoiceAssistant } from '../hooks/useVoiceAssistant';
import { LANGUAGES, tFor } from '../i18n/translations';
import { MetricBarChart, MetricLineChart } from '../components/MetricCharts';
import ConditionsPanel from '../components/ConditionsPanel';
import CalendarPanel from '../components/CalendarPanel';
import EmergencyPanel from '../components/EmergencyPanel';
import DeviceAndSimPanel from '../components/DeviceAndSimPanel';

const NAV_ITEMS = [
  { id: 'overview', icon: LayoutDashboard },
  { id: 'heart_rate', icon: HeartPulse },
  { id: 'steps', icon: Footprints },
  { id: 'sleep', icon: Moon },
  { id: 'spo2', icon: Wind },
  { id: 'baseline', icon: TrendingUp },
  { id: 'patterns', icon: Activity },
  { id: 'alerts', icon: Bell },
  { id: 'conditions', icon: ShieldAlert },
  { id: 'calendar', icon: Calendar },
  { id: 'reports', icon: FileBarChart2 },
  { id: 'voice', icon: Volume2 },
  { id: 'emergency', icon: PhoneCall },
  { id: 'profile', icon: User },
  { id: 'device', icon: Cpu },
];

function MetricCard({ title, metric, icon: Icon, accent = 'teal', notAvailableLabel }) {
  const colors = {
    teal: 'text-teal-600 bg-teal-50',
    sky: 'text-sky-600 bg-sky-50',
    indigo: 'text-indigo-600 bg-indigo-50',
    rose: 'text-rose-600 bg-rose-50',
  };
  return (
    <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-slate-500">{title}</span>
        <span className={`p-2 rounded-lg ${colors[accent] || colors.teal}`}>
          <Icon className="h-4 w-4" />
        </span>
      </div>
      {metric?.available ? (
        <div className="mt-2">
          <p className="text-2xl font-bold text-slate-900">
            {Math.round(metric.value)} <span className="text-sm font-normal text-slate-500">{metric.unit}</span>
          </p>
          <p className="text-[11px] text-slate-400 mt-1 truncate">
            Source: {metric.source_device || metric.source_package} •{' '}
            {metric.recorded_at ? new Date(metric.recorded_at).toLocaleString() : ''}
          </p>
        </div>
      ) : (
        <div className="mt-2">
          <p className="text-lg font-semibold text-slate-400">{notAvailableLabel}</p>
          <p className="text-[11px] text-slate-400 mt-1">{metric?.note || 'Waiting for Health Connect sync'}</p>
        </div>
      )}
    </div>
  );
}

export default function DashboardPage() {
  const { patient, logout, updateProfile } = useAuth();
  const lang = patient?.preferred_language || 'en';
  const tr = tFor(lang);

  const [section, setSection] = useState('overview');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [daysFilter, setDaysFilter] = useState(7);
  const [online, setOnline] = useState(typeof navigator !== 'undefined' ? navigator.onLine : true);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [latest, setLatest] = useState(null);
  const [hrHistory, setHrHistory] = useState([]);
  const [stepsHistory, setStepsHistory] = useState([]);
  const [sleepHistory, setSleepHistory] = useState([]);
  const [spo2History, setSpo2History] = useState([]);
  const [baseline, setBaseline] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [deviceStatus, setDeviceStatus] = useState(null);
  const [calendarEvents, setCalendarEvents] = useState([]);
  const [contacts, setContacts] = useState([]);
  const [sosHistory, setSosHistory] = useState([]);
  const [healthProfile, setHealthProfile] = useState(null);
  const [symptoms, setSymptoms] = useState([]);
  const [inhalerLogs, setInhalerLogs] = useState([]);
  const [telegramCfg, setTelegramCfg] = useState(null);
  const [weather, setWeather] = useState(null);
  const [simulations, setSimulations] = useState([]);

  // Profile & Telegram forms
  const [profileForm, setProfileForm] = useState({
    full_name: patient?.full_name || '',
    display_name: patient?.display_name || '',
    age: patient?.age || '',
    phone: patient?.phone || '',
    city: patient?.city || '',
    preferred_language: patient?.preferred_language || 'en',
  });
  const [tgForm, setTgForm] = useState({
    caretaker_name: '',
    chat_id: '',
    enabled: false,
    notify_on_high_hr: true,
    notify_on_irregular_sleep: true,
    notify_on_sos: true,
    notify_on_sync_stale: false,
    notify_on_pattern_alerts: true,
  });
  const [profileMsg, setProfileMsg] = useState('');
  const [tgTestResult, setTgTestResult] = useState('');

  const voice = useVoiceAssistant(lang);

  useEffect(() => {
    const onOnline = () => setOnline(true);
    const onOffline = () => setOnline(false);
    window.addEventListener('online', onOnline);
    window.addEventListener('offline', onOffline);
    return () => {
      window.removeEventListener('online', onOnline);
      window.removeEventListener('offline', onOffline);
    };
  }, []);

  const loadAllData = useCallback(async () => {
    setError('');
    try {
      const [
        latestRes,
        hrRes,
        stepsRes,
        sleepRes,
        spo2Res,
        baseRes,
        alertsRes,
        devRes,
        calRes,
        contactsRes,
        sosRes,
        hpRes,
        symRes,
        inhRes,
        tgRes,
        weatherRes,
        simRes,
      ] = await Promise.all([
        api.getLatestHealth(),
        api.getHealthHistory({ metric_type: 'heart_rate', days: daysFilter }),
        api.getHealthHistory({ metric_type: 'steps', days: daysFilter }),
        api.getHealthHistory({ metric_type: 'sleep_duration', days: daysFilter }),
        api.getHealthHistory({ metric_type: 'spo2', days: daysFilter }),
        api.getBaseline(),
        api.getAlerts(),
        api.getDeviceStatus(),
        api.getCalendar(),
        api.getEmergencyContacts(),
        api.getSosHistory(),
        api.getHealthProfile(),
        api.getSymptoms(),
        api.getInhalerLogs(),
        api.getTelegramConfig(),
        api.getWeather(),
        api.getSimulations(),
      ]);

      setLatest(latestRes);
      setHrHistory(hrRes);
      setStepsHistory(stepsRes);
      setSleepHistory(sleepRes);
      setSpo2History(spo2Res);
      setBaseline(baseRes);
      setAlerts(alertsRes);
      setDeviceStatus(devRes);
      setCalendarEvents(calRes);
      setContacts(contactsRes);
      setSosHistory(sosRes);
      setHealthProfile(hpRes);
      setSymptoms(symRes);
      setInhalerLogs(inhRes);
      setTelegramCfg(tgRes);
      setTgForm({
        caretaker_name: tgRes.caretaker_name || '',
        chat_id: tgRes.chat_id || '',
        enabled: tgRes.enabled,
        notify_on_high_hr: tgRes.notify_on_high_hr,
        notify_on_irregular_sleep: tgRes.notify_on_irregular_sleep,
        notify_on_sos: tgRes.notify_on_sos,
        notify_on_sync_stale: tgRes.notify_on_sync_stale,
        notify_on_pattern_alerts: tgRes.notify_on_pattern_alerts,
      });
      setWeather(weatherRes);
      setSimulations(simRes);
    } catch (err) {
      setError(err.message || 'Failed to load dashboard data.');
    } finally {
      setLoading(false);
    }
  }, [daysFilter]);

  useEffect(() => {
    loadAllData();
  }, [loadAllData]);

  const handleTalkToPulseWatch = () => {
    if (voice.speaking) {
      voice.stop();
      return;
    }
    const summary = voice.buildDailySummary(latest, alerts, baseline);
    voice.speakText(summary);
  };

  const handleLanguageChange = async (newLang) => {
    setProfileForm((p) => ({ ...p, preferred_language: newLang }));
    await updateProfile({ preferred_language: newLang });
  };

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    setProfileMsg('');
    await updateProfile({
      full_name: profileForm.full_name,
      display_name: profileForm.display_name,
      age: profileForm.age ? Number(profileForm.age) : null,
      phone: profileForm.phone || null,
      city: profileForm.city || null,
      preferred_language: profileForm.preferred_language,
    });
    setProfileMsg('Patient profile saved.');
    loadAllData();
  };

  const handleSaveTelegram = async (e) => {
    e.preventDefault();
    setTgTestResult('');
    await api.updateTelegramConfig(tgForm);
    setTgTestResult('Telegram caretaker settings saved.');
    loadAllData();
  };

  const requestPreciseLocationWeather = () => {
    if (!navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        await updateProfile({ latitude: pos.coords.latitude, longitude: pos.coords.longitude });
        const w = await api.getWeather({ lat: pos.coords.latitude, lon: pos.coords.longitude });
        setWeather(w);
      },
      () => {},
    );
  };

  const activeAlertsCount = alerts.filter((a) => !a.is_resolved).length;

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      {/* Top Bar */}
      <header className="sticky top-0 z-30 bg-white border-b border-slate-200 px-4 py-3 flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="lg:hidden p-2 rounded-lg text-slate-600 hover:bg-slate-100"
            aria-label="Toggle Menu"
          >
            {mobileMenuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
          <div className="flex items-center gap-2.5">
            <div className="h-9 w-9 rounded-lg bg-teal-600 text-white flex items-center justify-center">
              <Activity className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-base font-bold text-slate-900 leading-tight">{tr.appTitle}</h1>
              <p className="text-[11px] text-slate-500">
                {patient?.display_name} • {tr.lastSync}:{' '}
                {latest?.last_sync_at ? new Date(latest.last_sync_at).toLocaleString() : tr.notAvailable}
              </p>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2 flex-wrap justify-end">
          <select
            value={lang}
            onChange={(e) => handleLanguageChange(e.target.value)}
            aria-label="Select Language"
            className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs bg-white font-medium"
          >
            {LANGUAGES.map((l) => (
              <option key={l.code} value={l.code}>
                {l.label}
              </option>
            ))}
          </select>

          <button
            type="button"
            onClick={handleTalkToPulseWatch}
            className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
              voice.speaking ? 'bg-amber-500 text-white' : 'bg-teal-600 hover:bg-teal-700 text-white'
            }`}
          >
            {voice.speaking ? <VolumeX className="h-4 w-4" /> : <Volume2 className="h-4 w-4" />}
            <span className="hidden sm:inline">{voice.speaking ? tr.stopSpeaking : tr.talkToPulseWatch}</span>
          </button>

          <button
            type="button"
            onClick={() => setSection('emergency')}
            className="inline-flex items-center gap-1.5 rounded-lg bg-red-600 hover:bg-red-700 text-white px-3 py-1.5 text-xs font-bold shadow-sm"
          >
            <PhoneCall className="h-4 w-4" />
            <span>{tr.sosButton}</span>
          </button>

          <button
            type="button"
            onClick={logout}
            className="p-2 rounded-lg text-slate-500 hover:bg-slate-100 hover:text-slate-900"
            title="Logout"
          >
            <LogOut className="h-4 w-4" />
          </button>
        </div>
      </header>

      {!online && (
        <div className="bg-amber-600 text-white text-xs font-medium px-4 py-2 text-center">
          {tr.offlineBanner}
        </div>
      )}

      <div className="flex flex-1 max-w-7xl w-full mx-auto">
        {/* Sidebar */}
        <aside
          className={`${
            mobileMenuOpen ? 'block fixed inset-y-0 left-0 z-20 pt-16 bg-white shadow-xl w-64' : 'hidden'
          } lg:block lg:w-64 shrink-0 border-r border-slate-200 bg-white p-3 space-y-1`}
        >
          {NAV_ITEMS.map(({ id, icon: Icon }) => (
            <button
              key={id}
              type="button"
              onClick={() => {
                setSection(id);
                setMobileMenuOpen(false);
              }}
              className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-sm font-medium transition ${
                section === id ? 'bg-teal-50 text-teal-800' : 'text-slate-600 hover:bg-slate-50'
              }`}
            >
              <span className="flex items-center gap-2.5">
                <Icon className="h-4 w-4" />
                {tr.nav[id] || id}
              </span>
              {id === 'alerts' && activeAlertsCount > 0 && (
                <span className="text-[11px] font-bold bg-red-600 text-white px-1.5 py-0.5 rounded-full">
                  {activeAlertsCount}
                </span>
              )}
            </button>
          ))}
        </aside>

        {/* Main Content */}
        <main className="flex-1 p-4 sm:p-6 space-y-6 overflow-x-hidden">
          {/* Disclaimer & Range Filter */}
          <div className="flex flex-wrap items-center justify-between gap-3 bg-white rounded-xl border border-slate-200 px-4 py-3 text-xs text-slate-600">
            <span>{tr.disclaimer}</span>
            <div className="flex items-center gap-2">
              <span className="text-slate-500">Range:</span>
              {[
                [1, 'Daily'],
                [7, 'Weekly'],
                [30, 'Monthly'],
              ].map(([d, label]) => (
                <button
                  key={d}
                  type="button"
                  onClick={() => setDaysFilter(d)}
                  className={`px-2.5 py-1 rounded-md font-medium ${
                    daysFilter === d ? 'bg-teal-600 text-white' : 'bg-slate-100 text-slate-700'
                  }`}
                >
                  {label}
                </button>
              ))}
              <button
                type="button"
                onClick={loadAllData}
                className="p-1.5 rounded-md bg-slate-100 hover:bg-slate-200 text-slate-700"
                title="Refresh"
              >
                <RefreshCw className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>

          {error && (
            <div className="rounded-xl bg-red-50 border border-red-200 p-4 text-sm text-red-700">{error}</div>
          )}

          {loading ? (
            <div className="bg-white rounded-xl border border-slate-200 p-10 text-center text-sm text-slate-500">
              Loading your PulseWatch health data...
            </div>
          ) : (
            <>
              {/* 1. OVERVIEW */}
              {section === 'overview' && (
                <div className="space-y-6">
                  <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
                    <MetricCard title={tr.nav.heart_rate} metric={latest?.heart_rate} icon={HeartPulse} accent="rose" notAvailableLabel={tr.notAvailable} />
                    <MetricCard title={tr.nav.steps} metric={latest?.steps_today} icon={Footprints} accent="sky" notAvailableLabel={tr.notAvailable} />
                    <MetricCard title={tr.nav.sleep} metric={latest?.sleep_last} icon={Moon} accent="indigo" notAvailableLabel={tr.notAvailable} />
                    <MetricCard title={tr.nav.spo2} metric={latest?.spo2} icon={Wind} accent="teal" notAvailableLabel={tr.notAvailable} />
                  </div>

                  {/* Weather & Baseline Summary */}
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                    <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                      <div className="flex items-center justify-between mb-2">
                        <h3 className="text-sm font-semibold text-slate-800 flex items-center gap-2">
                          <CloudSun className="h-4 w-4 text-amber-500" /> Environmental Weather Context
                        </h3>
                        <button
                          type="button"
                          onClick={requestPreciseLocationWeather}
                          className="text-xs text-teal-700 hover:underline font-medium"
                        >
                          Use Browser Location
                        </button>
                      </div>
                      {weather?.available ? (
                        <div className="text-sm text-slate-700 space-y-1">
                          <p className="font-semibold">
                            {weather.location}: {weather.temperature_c}°C • {weather.humidity_percent}% humidity • {weather.condition}
                          </p>
                          <p className="text-xs text-slate-500">{weather.environmental_note}</p>
                        </div>
                      ) : (
                        <p className="text-xs text-slate-500">{weather?.environmental_note}</p>
                      )}
                    </div>

                    <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
                      <h3 className="text-sm font-semibold text-slate-800 mb-1">Personal Health Baseline</h3>
                      <p className="text-xs text-slate-600">
                        Status:{' '}
                        <strong className={baseline?.status === 'ready' ? 'text-emerald-700' : 'text-amber-700'}>
                          {baseline?.status === 'ready' ? 'Learned & Active' : `Collecting (${baseline?.days_collected || 0}/${baseline?.required_min_days || 7} days)`}
                        </strong>
                      </p>
                      <p className="text-xs text-slate-500 mt-1">{baseline?.explanation}</p>
                    </div>
                  </div>

                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    <MetricLineChart
                      title="Heart Rate Trend (Real Smartwatch Data)"
                      records={hrHistory}
                      unit="bpm"
                      color="#e11d48"
                      days={daysFilter}
                      baselineValue={baseline?.hr_mean}
                      baselineLabel="Baseline Mean"
                    />
                    <MetricBarChart
                      title="Daily Steps (Real Smartwatch Data)"
                      records={stepsHistory}
                      unit="steps"
                      color="#0284c7"
                      days={daysFilter}
                      baselineValue={baseline?.daily_steps_mean}
                    />
                  </div>
                </div>
              )}

              {/* 2. HEART RATE */}
              {section === 'heart_rate' && (
                <div className="space-y-4">
                  <MetricCard title={tr.nav.heart_rate} metric={latest?.heart_rate} icon={HeartPulse} accent="rose" notAvailableLabel={tr.notAvailable} />
                  <MetricLineChart
                    title="Heart Rate History"
                    records={hrHistory}
                    unit="bpm"
                    color="#e11d48"
                    days={daysFilter}
                    baselineValue={baseline?.hr_mean}
                    baselineLabel="Baseline Mean"
                  />
                </div>
              )}

              {/* 3. STEPS */}
              {section === 'steps' && (
                <div className="space-y-4">
                  <MetricCard title={tr.nav.steps} metric={latest?.steps_today} icon={Footprints} accent="sky" notAvailableLabel={tr.notAvailable} />
                  <MetricBarChart
                    title="Activity & Steps History"
                    records={stepsHistory}
                    unit="steps"
                    color="#0284c7"
                    days={daysFilter}
                    baselineValue={baseline?.daily_steps_mean}
                  />
                </div>
              )}

              {/* 4. SLEEP */}
              {section === 'sleep' && (
                <div className="space-y-4">
                  <MetricCard title={tr.nav.sleep} metric={latest?.sleep_last} icon={Moon} accent="indigo" notAvailableLabel={tr.notAvailable} />
                  <MetricLineChart
                    title="Sleep Duration History (Actual Health Connect Sleep Records Only)"
                    records={sleepHistory}
                    unit="min"
                    color="#4f46e5"
                    days={daysFilter}
                    baselineValue={baseline?.avg_sleep_duration_min}
                    baselineLabel="Baseline Sleep"
                    emptyMessage="No Health Connect sleep records synced. PulseWatch never fabricates sleep records."
                  />
                </div>
              )}

              {/* 5. SPO2 */}
              {section === 'spo2' && (
                <div className="space-y-4">
                  <MetricCard title={tr.nav.spo2} metric={latest?.spo2} icon={Wind} accent="teal" notAvailableLabel={tr.notAvailable} />
                  <MetricLineChart
                    title="SpO2 History (Actual Health Connect Records Only)"
                    records={spo2History}
                    unit="%"
                    color="#0d9488"
                    days={daysFilter}
                    emptyMessage="SpO2 records are not available from Health Connect."
                  />
                </div>
              )}

              {/* 6. PERSONAL BASELINE */}
              {section === 'baseline' && (
                <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <h2 className="text-lg font-bold text-slate-900">{tr.nav.baseline}</h2>
                      <p className="text-sm text-slate-600 mt-0.5">{baseline?.explanation}</p>
                    </div>
                    <button
                      type="button"
                      onClick={async () => {
                        await api.recalculateBaseline();
                        loadAllData();
                      }}
                      className="rounded-lg bg-teal-600 hover:bg-teal-700 text-white px-4 py-2 text-sm font-medium"
                    >
                      Recalculate Baseline
                    </button>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 text-sm">
                    <div className="p-4 rounded-lg bg-slate-50 border border-slate-100">
                      <p className="text-xs text-slate-500">Resting HR Mean</p>
                      <p className="text-xl font-bold text-slate-900 mt-1">
                        {baseline?.resting_hr_mean != null ? `${baseline.resting_hr_mean} bpm` : tr.notAvailable}
                      </p>
                    </div>
                    <div className="p-4 rounded-lg bg-slate-50 border border-slate-100">
                      <p className="text-xs text-slate-500">Overall HR Mean / P95</p>
                      <p className="text-xl font-bold text-slate-900 mt-1">
                        {baseline?.hr_mean != null ? `${baseline.hr_mean} / ${baseline.hr_p95} bpm` : tr.notAvailable}
                      </p>
                    </div>
                    <div className="p-4 rounded-lg bg-slate-50 border border-slate-100">
                      <p className="text-xs text-slate-500">Daily Steps Mean</p>
                      <p className="text-xl font-bold text-slate-900 mt-1">
                        {baseline?.daily_steps_mean != null ? `${Math.round(baseline.daily_steps_mean)}` : tr.notAvailable}
                      </p>
                    </div>
                    <div className="p-4 rounded-lg bg-slate-50 border border-slate-100">
                      <p className="text-xs text-slate-500">Average Sleep Duration</p>
                      <p className="text-xl font-bold text-slate-900 mt-1">
                        {baseline?.avg_sleep_duration_min != null ? `${Math.round(baseline.avg_sleep_duration_min)} min` : tr.notAvailable}
                      </p>
                    </div>
                  </div>
                </div>
              )}

              {/* 7. PATTERN DETECTION & 8. ALERTS */}
              {(section === 'patterns' || section === 'alerts') && (
                <div className="space-y-4">
                  <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <h2 className="text-lg font-bold text-slate-900">{tr.nav[section]}</h2>
                      <p className="text-xs text-slate-500">
                        Rule-based early-warning engine comparing recent Fire-Boltt Ninja 2 records against your personal baseline and clinician thresholds.
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={async () => {
                        await api.evaluatePatterns();
                        loadAllData();
                      }}
                      className="rounded-lg bg-teal-600 hover:bg-teal-700 text-white px-4 py-2 text-sm font-medium"
                    >
                      Run Pattern Check Now
                    </button>
                  </div>

                  {alerts.length === 0 ? (
                    <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-500">
                      No unusual patterns or alerts detected.
                    </div>
                  ) : (
                    <div className="space-y-3">
                      {alerts.map((a) => (
                        <div
                          key={a.id}
                          className={`rounded-xl border p-4 bg-white shadow-sm ${
                            a.is_resolved ? 'border-slate-200 opacity-70' : a.severity === 'high' ? 'border-red-300' : 'border-amber-300'
                          }`}
                        >
                          <div className="flex flex-wrap items-start justify-between gap-2">
                            <div>
                              <span
                                className={`text-[11px] uppercase font-bold px-2 py-0.5 rounded ${
                                  a.severity === 'high'
                                    ? 'bg-red-100 text-red-700'
                                    : a.severity === 'warning'
                                      ? 'bg-amber-100 text-amber-800'
                                      : 'bg-sky-100 text-sky-800'
                                }`}
                              >
                                {a.severity}
                              </span>{' '}
                              <span className="font-semibold text-slate-900 ml-1">{a.title}</span>
                              <p className="text-xs text-slate-500 mt-1">{new Date(a.created_at).toLocaleString()}</p>
                            </div>
                            {!a.is_resolved && (
                              <button
                                type="button"
                                onClick={async () => {
                                  await api.resolveAlert(a.id);
                                  loadAllData();
                                }}
                                className="rounded-lg border border-slate-300 px-3 py-1 text-xs font-medium hover:bg-slate-50"
                              >
                                Mark Resolved
                              </button>
                            )}
                          </div>
                          <div className="mt-3 grid grid-cols-1 md:grid-cols-2 gap-2 text-xs text-slate-700">
                            <p><strong>Observed:</strong> {a.observed_value}</p>
                            <p><strong>Baseline/Threshold:</strong> {a.baseline_or_threshold}</p>
                            <p className="md:col-span-2"><strong>Reason:</strong> {a.reason}</p>
                            <p className="md:col-span-2"><strong>Next Step:</strong> {a.recommended_next_step}</p>
                            {a.ai_rewritten_message && (
                              <p className="md:col-span-2 text-teal-800 bg-teal-50 p-2 rounded">
                                <strong>Plain-Language Summary:</strong> {a.ai_rewritten_message}
                              </p>
                            )}
                            <p className="md:col-span-2 text-slate-500">
                              Caretaker Telegram: {a.caretaker_notified ? 'Sent' : 'Not sent'} ({a.caretaker_notification_status})
                            </p>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {/* 9. ASTHMA & HEART SUPPORT */}
              {section === 'conditions' && (
                <ConditionsPanel
                  healthProfile={healthProfile}
                  symptoms={symptoms}
                  inhalerLogs={inhalerLogs}
                  weather={weather}
                  onRefresh={loadAllData}
                  emergencyText={tr.criticalWarnings.emergencySeekHelp}
                />
              )}

              {/* 10. CALENDAR */}
              {section === 'calendar' && (
                <CalendarPanel events={calendarEvents} alerts={alerts} symptoms={symptoms} onRefresh={loadAllData} />
              )}

              {/* 11. GRAPHS & REPORTS */}
              {section === 'reports' && (
                <div className="space-y-6">
                  <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                    <h2 className="text-lg font-bold text-slate-900">Patient Health Report</h2>
                    <p className="text-xs text-slate-500 mt-1">
                      Summary for {patient?.full_name} • Period: Last {daysFilter} day(s) • Generated {new Date().toLocaleString()}
                    </p>
                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-4 text-sm">
                      <div className="p-3 bg-slate-50 rounded-lg">
                        <p className="text-xs text-slate-500">HR Samples</p>
                        <p className="font-bold text-slate-900">{hrHistory.length}</p>
                      </div>
                      <div className="p-3 bg-slate-50 rounded-lg">
                        <p className="text-xs text-slate-500">Step Records</p>
                        <p className="font-bold text-slate-900">{stepsHistory.length}</p>
                      </div>
                      <div className="p-3 bg-slate-50 rounded-lg">
                        <p className="text-xs text-slate-500">Alerts Logged</p>
                        <p className="font-bold text-slate-900">{alerts.length}</p>
                      </div>
                      <div className="p-3 bg-slate-50 rounded-lg">
                        <p className="text-xs text-slate-500">Symptoms Logged</p>
                        <p className="font-bold text-slate-900">{symptoms.length}</p>
                      </div>
                    </div>
                  </div>
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    <MetricLineChart title="Heart Rate History" records={hrHistory} unit="bpm" color="#e11d48" days={daysFilter} baselineValue={baseline?.hr_mean} />
                    <MetricBarChart title="Steps History" records={stepsHistory} unit="steps" color="#0284c7" days={daysFilter} baselineValue={baseline?.daily_steps_mean} />
                    <MetricLineChart title="Sleep Duration History" records={sleepHistory} unit="min" color="#4f46e5" days={daysFilter} baselineValue={baseline?.avg_sleep_duration_min} />
                    <MetricLineChart title="SpO2 History" records={spo2History} unit="%" color="#0d9488" days={daysFilter} />
                  </div>
                </div>
              )}

              {/* 12. VOICE ASSISTANT */}
              {section === 'voice' && (
                <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
                  <h2 className="text-lg font-bold text-slate-900">{tr.nav.voice}</h2>
                  <p className="text-sm text-slate-600">
                    Local browser Text-to-Speech in English, Kannada, Hindi, and Marathi. No patient voice recordings are uploaded.
                  </p>
                  <div className="flex flex-wrap gap-3">
                    <button
                      type="button"
                      onClick={handleTalkToPulseWatch}
                      className="inline-flex items-center gap-2 rounded-xl bg-teal-600 hover:bg-teal-700 text-white px-5 py-3 text-sm font-semibold"
                    >
                      <Volume2 className="h-5 w-5" />
                      {voice.speaking ? tr.stopSpeaking : tr.talkToPulseWatch}
                    </button>
                    <button
                      type="button"
                      onClick={() => voice.speakText(tr.criticalWarnings.emergencySeekHelp)}
                      className="rounded-xl border border-amber-300 bg-amber-50 hover:bg-amber-100 text-amber-900 px-4 py-3 text-sm font-medium"
                    >
                      Read Safety Guidance Aloud
                    </button>
                  </div>
                  {!voice.speechSupported && (
                    <p className="text-xs text-amber-700">{tr.voiceNoSpeech}</p>
                  )}
                  <div className="rounded-lg bg-slate-50 border border-slate-200 p-4 text-sm text-slate-800">
                    <p className="text-xs font-semibold text-slate-500 uppercase mb-1">Text Transcript Fallback</p>
                    <p>{voice.lastSpokenText || voice.buildDailySummary(latest, alerts, baseline)}</p>
                  </div>
                </div>
              )}

              {/* 13. EMERGENCY & SOS */}
              {section === 'emergency' && (
                <EmergencyPanel
                  contacts={contacts}
                  sosHistory={sosHistory}
                  onRefresh={loadAllData}
                  sosConfirmText={tr.criticalWarnings.sosConfirm}
                />
              )}

              {/* 14. PROFILE & TELEGRAM */}
              {section === 'profile' && (
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  <form onSubmit={handleSaveProfile} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
                    <h3 className="text-base font-semibold text-slate-900">Patient Profile & Language</h3>
                    {profileMsg && <p className="text-xs text-emerald-700 font-medium">{profileMsg}</p>}
                    <input
                      type="text"
                      required
                      value={profileForm.full_name}
                      onChange={(e) => setProfileForm({ ...profileForm, full_name: e.target.value })}
                      placeholder="Full Name"
                      className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                    />
                    <input
                      type="text"
                      required
                      value={profileForm.display_name}
                      onChange={(e) => setProfileForm({ ...profileForm, display_name: e.target.value })}
                      placeholder="Display Name"
                      className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                    />
                    <div className="grid grid-cols-2 gap-3">
                      <input
                        type="number"
                        value={profileForm.age}
                        onChange={(e) => setProfileForm({ ...profileForm, age: e.target.value })}
                        placeholder="Age"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
                      />
                      <input
                        type="text"
                        value={profileForm.city}
                        onChange={(e) => setProfileForm({ ...profileForm, city: e.target.value })}
                        placeholder="City (for weather)"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
                      />
                    </div>
                    <select
                      value={profileForm.preferred_language}
                      onChange={(e) => setProfileForm({ ...profileForm, preferred_language: e.target.value })}
                      className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white"
                    >
                      {LANGUAGES.map((l) => (
                        <option key={l.code} value={l.code}>
                          {l.label}
                        </option>
                      ))}
                    </select>
                    <button type="submit" className="w-full rounded-lg bg-teal-600 hover:bg-teal-700 text-white py-2 text-sm font-medium">
                      Save Profile
                    </button>
                  </form>

                  <form onSubmit={handleSaveTelegram} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
                    <h3 className="text-base font-semibold text-slate-900">Telegram Caretaker Notifications</h3>
                    <p className="text-xs text-slate-500">
                      Bot Token Status: <strong>{telegramCfg?.bot_configured ? 'Configured on server' : 'Not configured in backend .env'}</strong>
                    </p>
                    {tgTestResult && <p className="text-xs text-teal-800 bg-teal-50 p-2 rounded">{tgTestResult}</p>}
                    <input
                      type="text"
                      value={tgForm.caretaker_name}
                      onChange={(e) => setTgForm({ ...tgForm, caretaker_name: e.target.value })}
                      placeholder="Caretaker Name"
                      className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                    />
                    <input
                      type="text"
                      value={tgForm.chat_id}
                      onChange={(e) => setTgForm({ ...tgForm, chat_id: e.target.value })}
                      placeholder="Telegram Chat ID"
                      className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                    />
                    <div className="space-y-1.5 text-xs text-slate-700">
                      {[
                        ['enabled', 'Enable Telegram caretaker notifications'],
                        ['notify_on_sos', 'Notify on SOS emergency'],
                        ['notify_on_high_hr', 'Notify on repeatedly elevated heart rate'],
                        ['notify_on_irregular_sleep', 'Notify on multi-day irregular sleep'],
                        ['notify_on_pattern_alerts', 'Notify on other pattern alerts'],
                        ['notify_on_sync_stale', 'Notify when device sync is stale'],
                      ].map(([key, label]) => (
                        <label key={key} className="flex items-center gap-2">
                          <input
                            type="checkbox"
                            checked={tgForm[key]}
                            onChange={(e) => setTgForm({ ...tgForm, [key]: e.target.checked })}
                          />
                          {label}
                        </label>
                      ))}
                    </div>
                    <div className="flex gap-2">
                      <button type="submit" className="flex-1 rounded-lg bg-teal-600 hover:bg-teal-700 text-white py-2 text-sm font-medium">
                        Save Telegram Settings
                      </button>
                      <button
                        type="button"
                        onClick={async () => {
                          const r = await api.testTelegram();
                          setTgTestResult(r.status);
                        }}
                        className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-medium hover:bg-slate-50"
                      >
                        Send Test
                      </button>
                    </div>
                  </form>
                </div>
              )}

              {/* 15. DEVICE, CSV & ESP32 SIMULATION */}
              {section === 'device' && (
                <DeviceAndSimPanel deviceStatus={deviceStatus} simulations={simulations} onRefresh={loadAllData} />
              )}
            </>
          )}
        </main>
      </div>
    </div>
  );
}

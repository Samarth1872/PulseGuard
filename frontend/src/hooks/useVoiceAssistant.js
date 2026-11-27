import { useCallback, useEffect, useState } from 'react';
import { LANGUAGES, tFor } from '../i18n/translations';

export function useVoiceAssistant(lang = 'en') {
  const [speaking, setSpeaking] = useState(false);
  const [lastSpokenText, setLastSpokenText] = useState('');
  const [speechSupported, setSpeechSupported] = useState(false);

  useEffect(() => {
    setSpeechSupported(typeof window !== 'undefined' && 'speechSynthesis' in window);
  }, []);

  const stop = useCallback(() => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setSpeaking(false);
  }, []);

  const speakText = useCallback(
    (text) => {
      setLastSpokenText(text);
      if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
        setSpeaking(false);
        return false;
      }
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      const langMeta = LANGUAGES.find((l) => l.code === lang) || LANGUAGES[0];
      utterance.lang = langMeta.speechLang;
      utterance.rate = 0.95;
      utterance.onstart = () => setSpeaking(true);
      utterance.onend = () => setSpeaking(false);
      utterance.onerror = () => setSpeaking(false);
      window.speechSynthesis.speak(utterance);
      return true;
    },
    [lang],
  );

  const buildDailySummary = useCallback(
    (latest, alerts, baseline) => {
      const tr = tFor(lang);
      const parts = [tr.voiceIntro];

      if (latest?.heart_rate?.available) {
        parts.push(`Latest heart rate is ${Math.round(latest.heart_rate.value)} beats per minute.`);
      } else {
        parts.push('Heart rate data is not available yet.');
      }

      if (latest?.steps_today?.available) {
        parts.push(`Steps recorded today: ${Math.round(latest.steps_today.value)}.`);
      } else {
        parts.push('Step count for today is not available.');
      }

      if (latest?.sleep_last?.available) {
        parts.push(`Last recorded sleep duration was ${Math.round(latest.sleep_last.value)} minutes.`);
      }

      if (baseline?.status === 'ready') {
        parts.push('Your personal baseline is active.');
      } else {
        parts.push(
          `Personal baseline is still collecting data (${baseline?.days_collected || 0} of ${baseline?.required_min_days || 7} days).`,
        );
      }

      const activeAlerts = (alerts || []).filter((a) => !a.is_resolved);
      if (activeAlerts.length > 0) {
        parts.push(`You have ${activeAlerts.length} active health alert. ${activeAlerts[0].title}. ${activeAlerts[0].recommended_next_step}`);
      } else {
        parts.push('There are no unresolved pattern alerts right now.');
      }

      return parts.join(' ');
    },
    [lang],
  );

  return {
    speaking,
    speechSupported,
    lastSpokenText,
    speakText,
    stop,
    buildDailySummary,
  };
}

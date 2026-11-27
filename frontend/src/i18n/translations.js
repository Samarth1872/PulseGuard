export const LANGUAGES = [
  { code: 'en', label: 'English', speechLang: 'en-IN' },
  { code: 'kn', label: 'ಕನ್ನಡ (Kannada)', speechLang: 'kn-IN' },
  { code: 'hi', label: 'हिन्दी (Hindi)', speechLang: 'hi-IN' },
  { code: 'mr', label: 'मराठी (Marathi)', speechLang: 'mr-IN' },
];

export const TRANSLATIONS = {
  en: {
    appTitle: 'PulseWatch',
    patientPortal: 'Patient Health Portal',
    disclaimer: 'Early-warning wellness prototype only — not a medical diagnosis or emergency replacement.',
    talkToPulseWatch: 'Talk to PulseWatch',
    stopSpeaking: 'Stop Voice',
    sosButton: 'SOS Emergency',
    notAvailable: 'Not available',
    lastSync: 'Last Sync',
    offlineBanner: 'You appear to be offline. Live sync and SOS delivery require internet access.',
    nav: {
      overview: 'Overview',
      heart_rate: 'Heart Rate',
      steps: 'Activity & Steps',
      sleep: 'Sleep',
      spo2: 'SpO2',
      baseline: 'Personal Baseline',
      patterns: 'Pattern Detection',
      alerts: 'Health Alerts',
      conditions: 'Asthma & Heart',
      calendar: 'Calendar & Reminders',
      reports: 'Graphs & Reports',
      voice: 'Voice Assistant',
      emergency: 'Emergency & SOS',
      profile: 'Patient Profile',
      device: 'Device & Sync',
    },
    criticalWarnings: {
      emergencySeekHelp:
        'If you experience severe breathing difficulty, chest pain, or dizziness, seek emergency medical help immediately.',
      sosConfirm:
        'Are you sure you want to trigger an Emergency SOS alert? This will record an SOS event and notify your Telegram caretaker if configured.',
      elevatedHrNotice:
        'Multiple heart-rate readings are higher than your usual range. Please sit, rest, and contact a doctor if you feel unwell.',
      irregularSleepNotice:
        'Your sleep timing or duration has been irregular over recent days. Review your sleep schedule and mention persistent changes to your clinician.',
      staleDataNotice:
        'No recent smartwatch data was received. Open Da Fit, Google Fit, and the PulseWatch app to sync.',
    },
    voiceIntro: 'Hello. Here is your PulseWatch summary.',
    voiceNoSpeech: 'Browser speech synthesis is unavailable on this device. Reading summary as text below.',
  },
  kn: {
    appTitle: 'ಪಲ್ಸ್‌ವಾಚ್ (PulseWatch)',
    patientPortal: 'ರೋಗಿಯ ಆರೋಗ್ಯ ಪೋರ್ಟಲ್',
    disclaimer: 'ಇದು ಆರಂಭಿಕ ಎಚ್ಚರಿಕೆ ಪ್ರೋಟೋಟೈಪ್ ಮಾತ್ರ — ವೈದ್ಯಕೀಯ ರೋಗನಿರ್ಣಯಕ್ಕೆ ಪರ್ಯಾಯವಲ್ಲ.',
    talkToPulseWatch: 'ಪಲ್ಸ್‌ವಾಚ್ ಜೊತೆ ಮಾತನಾಡಿ',
    stopSpeaking: 'ಧ್ವನಿ ನಿಲ್ಲಿಸಿ',
    sosButton: 'SOS ತುರ್ತು',
    notAvailable: 'ಲಭ್ಯವಿಲ್ಲ',
    lastSync: 'ಕೊನೆಯ ಸಿಂಕ್',
    offlineBanner: 'ನೀವು ಆಫ್‌ಲೈನ್‌ನಲ್ಲಿದ್ದೀರಿ. ಲೈವ್ ಸಿಂಕ್ ಮತ್ತು SOS ಸಂದೇಶಕ್ಕೆ ಇಂಟರ್ನೆಟ್ ಅಗತ್ಯವಿದೆ.',
    nav: {
      overview: 'ಅವಲೋಕನ',
      heart_rate: 'ಹೃದಯ ಬಡಿತ',
      steps: 'ಚಟುವಟಿಕೆ ಮತ್ತು ಹೆಜ್ಜೆಗಳು',
      sleep: 'ನಿದ್ರೆ',
      spo2: 'SpO2',
      baseline: 'ವೈಯಕ್ತಿಕ ಬೇಸ್‌ಲೈನ್',
      patterns: 'ಪ್ಯಾಟರ್ನ್ ಪತ್ತೆ',
      alerts: 'ಆರೋಗ್ಯ ಎಚ್ಚರಿಕೆಗಳು',
      conditions: 'ಅಸ್ತಮಾ ಮತ್ತು ಹೃದಯ',
      calendar: 'ಕ್ಯಾಲೆಂಡರ್ ಮತ್ತು ಜ್ಞಾಪನೆಗಳು',
      reports: 'ಗ್ರಾಫ್ ಮತ್ತು ವರದಿಗಳು',
      voice: 'ಧ್ವನಿ ಸಹಾಯಕ',
      emergency: 'ತುರ್ತು ಮತ್ತು SOS',
      profile: 'ರೋಗಿಯ ಪ್ರೊಫೈಲ್',
      device: 'ಸಾಧನ ಮತ್ತು ಸಿಂಕ್',
    },
    criticalWarnings: {
      emergencySeekHelp:
        'ನಿಮಗೆ ತೀವ್ರ ಉಸಿರಾಟದ ತೊಂದರೆ, ಎದೆ ನೋವು ಅಥವಾ ತಲೆತಿರುಗುವಿಕೆ ಕಂಡುಬಂದರೆ, ತಕ್ಷಣವೇ ತುರ್ತು ವೈದ್ಯಕೀಯ ಸಹಾಯ ಪಡೆಯಿರಿ.',
      sosConfirm:
        'ನೀವು ಖಚಿತವಾಗಿ ತುರ್ತು SOS ಎಚ್ಚರಿಕೆಯನ್ನು ಕಳುಹಿಸಲು ಬಯಸುವಿರಾ? ಇದು SOS ಘಟನೆಯನ್ನು ದಾಖಲಿಸುತ್ತದೆ ಮತ್ತು ನಿಮ್ಮ ಟೆಲಿಗ್ರಾಮ್ ಆರೈಕೆದಾರರಿಗೆ ತಿಳಿಸುತ್ತದೆ.',
      elevatedHrNotice:
        'ನಿಮ್ಮ ಹೃದಯ ಬಡಿತದ ಹಲವು ರೀಡಿಂಗ್‌ಗಳು ಸಾಮಾನ್ಯಕ್ಕಿಂತ ಹೆಚ್ಚಾಗಿವೆ. ದಯವಿಟ್ಟು ವಿಶ್ರಾಂತಿ ಪಡೆಯಿರಿ ಮತ್ತು ಅಸ್ವಸ್ಥತೆ ಇದ್ದರೆ ವೈದ್ಯರನ್ನು ಸಂಪರ್ಕಿಸಿ.',
      irregularSleepNotice:
        'ಕಳೆದ ಕೆಲವು ದಿನಗಳಿಂದ ನಿಮ್ಮ ನಿದ್ರೆಯ ಸಮಯದಲ್ಲಿ ಏರುಪೇರು ಕಂಡುಬಂದಿದೆ. ನಿಮ್ಮ ನಿದ್ರೆಯ ವೇಳಾಪಟ್ಟಿಯನ್ನು ಪರಿಶೀಲಿಸಿ.',
      staleDataNotice:
        'ಇತ್ತೀಚಿನ ಸ್ಮಾರ್ಟ್‌ವಾಚ್ ಡೇಟಾ ಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು Da Fit, Google Fit ಮತ್ತು PulseWatch ಆ್ಯಪ್ ತೆರೆದು ಸಿಂಕ್ ಮಾಡಿ.',
    },
    voiceIntro: 'ನಮಸ್ಕಾರ. ನಿಮ್ಮ ಪಲ್ಸ್‌ವಾಚ್ ಆರೋಗ್ಯ ಸಾರಾಂಶ ಇಲ್ಲಿದೆ.',
    voiceNoSpeech: 'ಈ ಸಾಧನದಲ್ಲಿ ಧ್ವನಿ ಸೌಲಭ್ಯ ಲಭ್ಯವಿಲ್ಲ. ಕೆಳಗಿನ ಪಠ್ಯ ಸಾರಾಂಶವನ್ನು ಓದಿ.',
  },
  hi: {
    appTitle: 'पल्सवॉच (PulseWatch)',
    patientPortal: 'रोगी स्वास्थ्य पोर्टल',
    disclaimer: 'यह केवल एक प्रारंभिक चेतावनी प्रोटोटाइप है — चिकित्सा निदान का विकल्प नहीं है।',
    talkToPulseWatch: 'PulseWatch से बात करें',
    stopSpeaking: 'आवाज़ रोकें',
    sosButton: 'SOS आपातकाल',
    notAvailable: 'उपलब्ध नहीं',
    lastSync: 'अंतिम सिंक',
    offlineBanner: 'आप ऑफ़लाइन प्रतीत होते हैं। लाइव सिंक और SOS भेजने के लिए इंटरनेट आवश्यक है।',
    nav: {
      overview: 'सारांश',
      heart_rate: 'हृदय गति',
      steps: 'गतिविधि और कदम',
      sleep: 'नींद',
      spo2: 'SpO2',
      baseline: 'व्यक्तिगत बेसलाइन',
      patterns: 'पैटर्न पहचान',
      alerts: 'स्वास्थ्य अलर्ट',
      conditions: 'अस्थमा और हृदय',
      calendar: 'कैलेंडर और रिमाइंडर',
      reports: 'ग्राफ़ और रिपोर्ट',
      voice: 'वॉइस असिस्टेंट',
      emergency: 'आपातकाल और SOS',
      profile: 'रोगी प्रोफ़ाइल',
      device: 'डिवाइस और सिंक',
    },
    criticalWarnings: {
      emergencySeekHelp:
        'यदि आपको गंभीर सांस लेने में कठिनाई, सीने में दर्द या चक्कर आ रहे हैं, तो तुरंत आपातकालीन चिकित्सा सहायता लें।',
      sosConfirm:
        'क्या आप वाकई आपातकालीन SOS अलर्ट भेजना चाहते हैं? यह घटना दर्ज होगी और आपके Telegram देखभालकर्ता को सूचित किया जाएगा।',
      elevatedHrNotice:
        'आपकी हृदय गति के कई रीडिंग सामान्य से अधिक हैं। कृपया आराम करें और असहज महसूस होने पर डॉक्टर से संपर्क करें।',
      irregularSleepNotice:
        'पिछले कुछ दिनों से आपकी नींद के समय में अनियमितता देखी गई है। अपनी नींद की दिनचर्या की समीक्षा करें।',
      staleDataNotice:
        'हाल का स्मार्टवॉच डेटा प्राप्त नहीं हुआ है। कृपया Da Fit, Google Fit और PulseWatch ऐप खोलकर सिंक करें।',
    },
    voiceIntro: 'नमस्ते। यहाँ आपका पल्सवॉच स्वास्थ्य सारांश है।',
    voiceNoSpeech: 'इस डिवाइस पर स्पीच सिंथेसिस उपलब्ध नहीं है। नीचे टेक्स्ट सारांश पढ़ें।',
  },
  mr: {
    appTitle: 'पल्सवॉच (PulseWatch)',
    patientPortal: 'रुग्ण आरोग्य पोर्टल',
    disclaimer: 'हा फक्त प्रारंभिक सूचना देणारा नमुना आहे — वैद्यकीय निदानाचा पर्याय नाही.',
    talkToPulseWatch: 'PulseWatch शी बोला',
    stopSpeaking: 'आवाज थांबवा',
    sosButton: 'SOS आणीबाणी',
    notAvailable: 'उपलब्ध नाही',
    lastSync: 'शेवटचा सिंक',
    offlineBanner: 'तुम्ही ऑफलाइन आहात असे दिसते. सिंक आणि SOS पाठवण्यासाठी इंटरनेट आवश्यक आहे.',
    nav: {
      overview: 'आढावा',
      heart_rate: 'हृदयाचे ठोके',
      steps: 'हालचाल आणि पावले',
      sleep: 'झोप',
      spo2: 'SpO2',
      baseline: 'वैयक्तिक बेसलाइन',
      patterns: 'पॅटर्न शोध',
      alerts: 'आरोग्य सूचना',
      conditions: 'दमा आणि हृदय',
      calendar: 'दिनदर्शिका आणि स्मरणपत्रे',
      reports: 'आलेख आणि अहवाल',
      voice: 'व्हॉइस सहाय्यक',
      emergency: 'आणीबाणी आणि SOS',
      profile: 'रुग्ण प्रोफाइल',
      device: 'डिव्हाइस आणि सिंक',
    },
    criticalWarnings: {
      emergencySeekHelp:
        'जर तुम्हाला श्वास घेण्यास तीव्र त्रास, छातीत दुखणे किंवा चक्कर येत असेल, तर तात्काळ वैद्यकीय मदत घ्या.',
      sosConfirm:
        'तुम्हाला खरोखर आणीबाणीचा SOS अलर्ट पाठवायचा आहे का? यामुळे SOS नोंदवला जाईल आणि तुमच्या Telegram काळजीवाहकाला कळवले जाईल.',
      elevatedHrNotice:
        'तुमच्या हृदयाच्या ठोक्यांच्या अनेक नोंदी नेहमीपेक्षा जास्त आहेत. कृपया विश्रांती घ्या आणि अस्वस्थ वाटल्यास डॉक्टरांचा सल्ला घ्या.',
      irregularSleepNotice:
        'गेल्या काही दिवसांत तुमच्या झोपेच्या वेळेत अनियमितता आढळली आहे. तुमच्या झोपेचे वेळापत्रक तपासा.',
      staleDataNotice:
        'अलीकडील स्मार्टवॉच डेटा मिळालेला नाही. कृपया Da Fit, Google Fit आणि PulseWatch अ‍ॅप उघडून सिंक करा.',
    },
    voiceIntro: 'नमस्कार. तुमचा पल्सवॉच आरोग्य सारांश येथे आहे.',
    voiceNoSpeech: 'या डिव्हाइसवर आवाज सुविधा उपलब्ध नाही. खालील मजकूर सारांश वाचा.',
  },
};

export function tFor(lang) {
  return TRANSLATIONS[lang] || TRANSLATIONS.en;
}

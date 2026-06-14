/* =========================================
   AI Health Assistant — script.js
   Handles: auth state, navigation, forms,
   symptom analysis, results rendering
   ========================================= */

// ─── STORAGE HELPERS ────────────────────────────────────────────────────────

const Storage = {
  getProfile: () => JSON.parse(localStorage.getItem('aha_profile') || 'null'),
  setProfile: (data) => localStorage.setItem('aha_profile', JSON.stringify(data)),
  getSymptoms: () => JSON.parse(localStorage.getItem('aha_symptoms') || 'null'),
  setSymptoms: (data) => localStorage.setItem('aha_symptoms', JSON.stringify(data)),
  clear: () => { localStorage.removeItem('aha_profile'); localStorage.removeItem('aha_symptoms'); }
};

// ─── TOAST NOTIFICATION ──────────────────────────────────────────────────────

function showToast(message) {
  let toast = document.getElementById('toast');
  if (!toast) {
    toast = document.createElement('div');
    toast.id = 'toast';
    toast.className = 'toast';
    document.body.appendChild(toast);
  }
  toast.textContent = message;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), 3200);
}

// ─── MOBILE HAMBURGER MENU ───────────────────────────────────────────────────

function initHamburger() {
  const btn = document.getElementById('hamburger');
  const menu = document.getElementById('mobile-menu');
  if (!btn || !menu) return;
  btn.addEventListener('click', () => {
    const open = menu.classList.toggle('open');
    btn.setAttribute('aria-expanded', open);
  });
}

// ─── LOGOUT ─────────────────────────────────────────────────────────────────

function handleLogout() {
  Storage.clear();
  showToast('You have been signed out.');
  setTimeout(() => window.location.href = 'index.html', 1000);
}

// ─── HOMEPAGE ────────────────────────────────────────────────────────────────

function initHomepage() {
  const profile = Storage.getProfile();
  const loginBtn   = document.getElementById('login-btn');
  const loginBtnMobile = document.getElementById('login-btn-mobile');
  const heroBtn    = document.getElementById('hero-cta-btn');
  const welcomeEl  = document.getElementById('nav-welcome');
  const logoutBtns = document.querySelectorAll('.logout-btn');

  if (profile) {
    // Returning user — swap Login button for Start Symptom Analysis
    if (loginBtn) {
      loginBtn.textContent = 'Start Analysis';
      loginBtn.href = 'symptoms.html';
    }
    if (loginBtnMobile) {
      loginBtnMobile.textContent = 'Start Analysis';
      loginBtnMobile.href = 'symptoms.html';
    }
    if (heroBtn) {
      heroBtn.textContent = '▶  Continue My Analysis';
      heroBtn.href = 'symptoms.html';
    }
    if (welcomeEl) {
      welcomeEl.textContent = `Welcome back, ${profile.fullName.split(' ')[0]} 👋`;
      welcomeEl.style.display = 'inline-flex';
    }
    // Show logout buttons
    logoutBtns.forEach(btn => { btn.style.display = 'inline-flex'; });
  } else {
    if (welcomeEl) welcomeEl.style.display = 'none';
    logoutBtns.forEach(btn => { btn.style.display = 'none'; });
  }

  // Wire up logout buttons
  logoutBtns.forEach(btn => btn.addEventListener('click', handleLogout));
}

// ─── LOGIN / REGISTER PAGE ───────────────────────────────────────────────────

// Calculate age from a date string (YYYY-MM-DD)
function calcAgeFromDob(dobValue) {
  if (!dobValue) return '';
  const today = new Date();
  const birth = new Date(dobValue);
  let age = today.getFullYear() - birth.getFullYear();
  const m = today.getMonth() - birth.getMonth();
  if (m < 0 || (m === 0 && today.getDate() < birth.getDate())) age--;
  return age >= 0 ? age : 0;
}

function initLoginPage() {
  const form = document.getElementById('profile-form');
  if (!form) return;

  const dobInput = form.elements['dob'];
  const ageInput = form.elements['age'];

  // Auto-calculate age whenever DOB changes
  if (dobInput && ageInput) {
    dobInput.addEventListener('change', () => {
      ageInput.value = calcAgeFromDob(dobInput.value);
    });
  }

  // Pre-fill if profile exists
  const existing = Storage.getProfile();
  if (existing) {
    Object.keys(existing).forEach(key => {
      const el = form.elements[key];
      if (el) el.value = existing[key];
    });
    const heading = document.getElementById('form-heading');
    if (heading) heading.textContent = 'Update Your Profile';
  }

  form.addEventListener('submit', (e) => {
    e.preventDefault();

    // Validate required fields (age is auto-calculated from DOB)
    const required = ['fullName', 'dob', 'gender'];
    for (const field of required) {
      if (!form.elements[field] || !form.elements[field].value.trim()) {
        showToast(`Please fill in your ${field === 'dob' ? 'date of birth' : field}.`);
        form.elements[field] && form.elements[field].focus();
        return;
      }
    }

    // Compute age from DOB at submit time (source of truth)
    const computedAge = calcAgeFromDob(form.elements['dob'].value);

    const profile = {
      fullName:    form.elements['fullName'].value.trim(),
      dob:         form.elements['dob'].value,
      age:         computedAge,
      gender:      form.elements['gender'].value,
      conditions:  form.elements['conditions'].value.trim(),
      allergies:   form.elements['allergies'].value.trim(),
      medications: form.elements['medications'].value.trim(),
      createdAt:   new Date().toISOString()
    };

    Storage.setProfile(profile);
    showToast('Profile saved! Redirecting…');
    setTimeout(() => window.location.href = 'symptoms.html', 1200);
  });
}

// ─── SYMPTOMS PAGE ───────────────────────────────────────────────────────────

function initSymptomsPage() {
  const profile = Storage.getProfile();

  // Redirect if no profile
  if (!profile) {
    window.location.href = 'login.html';
    return;
  }

  // Populate profile banner
  const nameEl = document.getElementById('banner-name');
  const ageGender = document.getElementById('banner-age-gender');
  const condEl = document.getElementById('banner-conditions');
  const allergyEl = document.getElementById('banner-allergies');
  const avatar = document.getElementById('banner-avatar');

  if (nameEl) nameEl.textContent = profile.fullName;
  if (ageGender) ageGender.textContent = `${profile.age} yrs • ${profile.gender}`;
  if (avatar) avatar.textContent = profile.fullName.charAt(0).toUpperCase();

  if (condEl) {
    if (profile.conditions) {
      const pills = profile.conditions.split(',').map(c => c.trim()).filter(Boolean);
      condEl.innerHTML = pills.map(c => `<span class="condition-pill">${c}</span>`).join('');
    } else {
      condEl.innerHTML = '<span class="condition-pill">None reported</span>';
    }
  }

  if (allergyEl) {
    allergyEl.textContent = profile.allergies || 'None';
  }

  // Logout
  const logoutBtn = document.getElementById('logout-btn');
  if (logoutBtn) logoutBtn.addEventListener('click', handleLogout);

  // Symptom form
  const form = document.getElementById('symptom-form');
  if (!form) return;

  form.addEventListener('submit', (e) => {
    e.preventDefault();

    const symptoms = form.elements['symptoms'].value.trim();
    const duration = form.elements['duration'].value.trim();
    const severity = document.querySelector('input[name="severity"]:checked');
    const notes    = form.elements['notes'].value.trim();

    if (!symptoms) { showToast('Please describe your symptoms.'); return; }
    if (!duration) { showToast('Please enter the duration.'); return; }
    if (!severity) { showToast('Please select a severity level.'); return; }

    const analyzeBtn = document.getElementById('analyze-btn');
    if (analyzeBtn) {
      analyzeBtn.textContent = '⏳  Analyzing…';
      analyzeBtn.disabled = true;
    }

    Storage.setSymptoms({
      symptoms, duration,
      severity: severity.value,
      notes,
      timestamp: new Date().toISOString()
    });

    // Simulate a brief analysis delay
    setTimeout(() => window.location.href = 'results.html', 1600);
  });
}

// ─── RESULTS PAGE ────────────────────────────────────────────────────────────

/* Mock AI logic: maps symptom keywords → possible conditions */
const CONDITION_MAP = [
  {
    keywords: ['headache','migraine','head pain','throbbing','head'],
    conditions: [
      { name: 'Tension Headache', prob: '72%', desc: 'Most common headache type; often stress-related.' },
      { name: 'Migraine', prob: '18%', desc: 'Intense, often one-sided pain with possible nausea.' },
      { name: 'Sinusitis', prob: '10%', desc: 'Inflamed sinuses causing pressure around eyes/forehead.' }
    ],
    risk: 'low', confidence: 74,
    actions: [
      'Rest in a quiet, dark room and stay well hydrated.',
      'Try an over-the-counter pain reliever (e.g. ibuprofen or paracetamol) if not contraindicated.',
      'Track headache frequency — if occurring more than 15 days/month, consult a GP.',
      'Seek urgent care if headache is sudden and extremely severe ("thunderclap").'
    ]
  },
  {
    keywords: ['fever','temperature','chills','sweating','hot'],
    conditions: [
      { name: 'Viral Infection (URTI)', prob: '60%', desc: 'Common cold/flu-like illness causing elevated temperature.' },
      { name: 'Influenza (Flu)', prob: '25%', desc: 'Respiratory illness with fever, body aches, fatigue.' },
      { name: 'Bacterial Infection', prob: '15%', desc: 'May require antibiotic treatment; needs GP assessment.' }
    ],
    risk: 'medium', confidence: 68,
    actions: [
      'Rest and drink plenty of fluids to stay hydrated.',
      'Monitor temperature every 4–6 hours.',
      'Use paracetamol or ibuprofen to manage fever if above 38.5°C.',
      'Consult a doctor if fever persists more than 3 days or exceeds 39.5°C.'
    ]
  },
  {
    keywords: ['cough','throat','sore','swallow','tonsil'],
    conditions: [
      { name: 'Pharyngitis (Sore Throat)', prob: '55%', desc: 'Inflammation of the pharynx, often viral.' },
      { name: 'Tonsillitis', prob: '28%', desc: 'Inflammation of the tonsils; can be bacterial or viral.' },
      { name: 'Laryngitis', prob: '17%', desc: 'Inflammation of the voice box, causing hoarseness.' }
    ],
    risk: 'low', confidence: 71,
    actions: [
      'Gargle with warm salt water 3–4 times daily for relief.',
      'Stay hydrated and rest your voice if hoarse.',
      'Throat lozenges may soothe discomfort.',
      'See a GP if symptoms last more than 7 days or you develop difficulty swallowing/breathing.'
    ]
  },
  {
    keywords: ['chest','breath','breathing','palpitation','heart','tight'],
    conditions: [
      { name: 'Anxiety / Panic Attack', prob: '40%', desc: 'Chest tightness and breathlessness often linked to stress.' },
      { name: 'Costochondritis', prob: '30%', desc: 'Inflammation of rib cartilage causing sharp chest pain.' },
      { name: 'Cardiac Event (Urgent)', prob: '30%', desc: 'Must be ruled out immediately in acute chest pain.' }
    ],
    risk: 'high', confidence: 58,
    actions: [
      '⚠️  Seek emergency medical care immediately if pain is crushing, radiates to arm/jaw, or is accompanied by sweating.',
      'Call emergency services (112 / 999 / 911) without delay for sudden severe chest pain.',
      'If anxiety-related: practise slow, diaphragmatic breathing.',
      'Do not self-diagnose chest pain — always get a medical evaluation.'
    ]
  },
  {
    keywords: ['stomach','nausea','vomit','diarrhea','diarrhoea','abdomen','gut','bowel'],
    conditions: [
      { name: 'Gastroenteritis', prob: '50%', desc: 'Stomach flu — viral or bacterial gut infection.' },
      { name: 'Irritable Bowel Syndrome', prob: '30%', desc: 'Chronic condition causing cramping and altered bowel habits.' },
      { name: 'Food Poisoning', prob: '20%', desc: 'Rapid onset of nausea/vomiting after eating contaminated food.' }
    ],
    risk: 'medium', confidence: 66,
    actions: [
      'Rest your gut — start with clear fluids, then bland foods (BRAT diet).',
      'Use oral rehydration salts to replace electrolytes.',
      'Avoid dairy, fatty, or spicy foods until symptoms resolve.',
      'See a doctor if symptoms include blood in stool, severe pain, or dehydration signs.'
    ]
  },
  {
    keywords: ['rash','skin','itch','itchy','hive','swelling','red','blister'],
    conditions: [
      { name: 'Contact Dermatitis', prob: '45%', desc: 'Skin reaction to an irritant or allergen.' },
      { name: 'Urticaria (Hives)', prob: '35%', desc: 'Raised, itchy welts; often allergic in origin.' },
      { name: 'Eczema Flare', prob: '20%', desc: 'Chronic inflammatory skin condition with itchy patches.' }
    ],
    risk: 'low', confidence: 70,
    actions: [
      'Avoid the suspected trigger and apply a fragrance-free moisturiser.',
      'A cool compress can relieve itching.',
      'Over-the-counter antihistamines may reduce allergic reactions.',
      'See a GP if the rash spreads rapidly, blisters, or is accompanied by facial swelling or difficulty breathing (anaphylaxis — call emergency services).'
    ]
  }
];

const DEFAULT_RESULT = {
  conditions: [
    { name: 'General Systemic Illness', prob: '45%', desc: 'Non-specific symptoms may indicate a viral or stress-related condition.' },
    { name: 'Fatigue Syndrome', prob: '35%', desc: 'Persistent tiredness affecting daily function.' },
    { name: 'Dehydration', prob: '20%', desc: 'Inadequate fluid intake causing systemic symptoms.' }
  ],
  risk: 'low', confidence: 60,
  actions: [
    'Maintain adequate hydration — aim for 8 glasses of water daily.',
    'Ensure 7–9 hours of quality sleep per night.',
    'Track your symptoms for 48–72 hours and note any changes.',
    'Schedule a GP appointment if symptoms persist or worsen.'
  ]
};

function getAnalysis(symptomText, severity) {
  const lower = symptomText.toLowerCase();
  for (const entry of CONDITION_MAP) {
    if (entry.keywords.some(kw => lower.includes(kw))) {
      // Adjust risk upward if high severity
      let risk = entry.risk;
      if (severity === 'high' && risk === 'low') risk = 'medium';
      if (severity === 'high' && risk === 'medium') risk = 'high';
      return { ...entry, risk };
    }
  }
  return DEFAULT_RESULT;
}

function riskBadge(risk) {
  const map = { low: '🟢 Low Risk', medium: '🟡 Medium Risk', high: '🔴 High Risk' };
  const cls = { low: 'risk-low', medium: 'risk-medium', high: 'risk-high' };
  return `<span class="risk-badge ${cls[risk]}">${map[risk]}</span>`;
}

function formatDate(iso) {
  if (!iso) return '—';
  return new Date(iso).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' });
}

function initResultsPage() {
  const profile  = Storage.getProfile();
  const symptoms = Storage.getSymptoms();

  // Guard — must have both
  if (!profile || !symptoms) {
    window.location.href = 'index.html';
    return;
  }

  const analysis = getAnalysis(symptoms.symptoms, symptoms.severity);

  /* --- Symptom Summary --- */
  const summaryEl = document.getElementById('symptom-summary');
  if (summaryEl) {
    summaryEl.innerHTML = `
      <div class="summary-row"><span class="summary-key">Symptoms</span><span class="summary-val">${symptoms.symptoms}</span></div>
      <div class="summary-row"><span class="summary-key">Duration</span><span class="summary-val">${symptoms.duration}</span></div>
      <div class="summary-row"><span class="summary-key">Severity</span><span class="summary-val" style="text-transform:capitalize">${symptoms.severity}</span></div>
      ${symptoms.notes ? `<div class="summary-row"><span class="summary-key">Notes</span><span class="summary-val">${symptoms.notes}</span></div>` : ''}
      <div class="summary-row"><span class="summary-key">Analysed</span><span class="summary-val">${formatDate(symptoms.timestamp)}</span></div>
    `;
  }

  /* --- Risk Level --- */
  const riskEl = document.getElementById('risk-level');
  if (riskEl) riskEl.innerHTML = riskBadge(analysis.risk);

  /* --- Confidence Score --- */
  const confNumEl    = document.getElementById('confidence-num');
  const confFillEl   = document.getElementById('confidence-fill');
  if (confNumEl) confNumEl.textContent = `${analysis.confidence}%`;
  if (confFillEl) {
    confFillEl.style.width = '0%';
    setTimeout(() => { confFillEl.style.width = `${analysis.confidence}%`; }, 300);
  }

  /* --- Possible Conditions --- */
  const condListEl = document.getElementById('conditions-list');
  if (condListEl) {
    condListEl.innerHTML = analysis.conditions.map(c => `
      <div class="condition-item">
        <div>
          <div class="condition-item-name">${c.name}</div>
          <div class="condition-item-desc">${c.desc}</div>
        </div>
        <div class="condition-item-prob">${c.prob}</div>
      </div>
    `).join('');
  }

  /* --- Recommended Actions --- */
  const actionsEl = document.getElementById('action-steps');
  if (actionsEl) {
    actionsEl.innerHTML = analysis.actions.map((a, i) => `
      <div class="action-step">
        <div class="action-step-num">${i + 1}</div>
        <div class="action-step-text">${a}</div>
      </div>
    `).join('');
  }

  /* --- Patient info in header --- */
  const patientEl = document.getElementById('results-patient');
  if (patientEl) {
    patientEl.textContent = `${profile.fullName} · ${profile.age} yrs · ${profile.gender}`;
  }

  /* --- Logout --- */
  const logoutBtn = document.getElementById('logout-btn');
  if (logoutBtn) logoutBtn.addEventListener('click', handleLogout);

  /* --- New Analysis button --- */
  const newBtn = document.getElementById('new-analysis-btn');
  if (newBtn) newBtn.addEventListener('click', () => window.location.href = 'symptoms.html');
}

// ─── PAGE ROUTER ─────────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
  initHamburger();

  const page = document.body.dataset.page;
  if (page === 'home')     initHomepage();
  if (page === 'login')    initLoginPage();
  if (page === 'symptoms') initSymptomsPage();
  if (page === 'results')  initResultsPage();
});

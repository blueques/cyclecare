(function () {
  const root = document.getElementById('app-root');
  if (!root) return;

  const csrfToken = root.getAttribute('data-csrf') || '';
  const authPanel = document.getElementById('auth-panel');
  const dashboardPanel = document.getElementById('dashboard-panel');
  const authMessage = document.getElementById('auth-message');
  const dashboardMessage = document.getElementById('dashboard-message');
  const symptomEmojis = {
    'Cramps': '😣',
    'Headache': '🤕',
    'Bloating': '🎈',
    'Fatigue': '😴',
    'Nausea': '🤢',
    'Tender breasts': '🌸',
    'Acne': '🫧',
    'Cravings': '🍫',
    'Mood changes': '🎭',
  };

  function getCsrfToken() {
    const cookie = document.cookie.split('; ').find(function (entry) {
      return entry.indexOf('csrftoken=') === 0;
    });
    return cookie ? decodeURIComponent(cookie.slice('csrftoken='.length)) : csrfToken;
  }

  async function api(url, method, body) {
    const response = await fetch(url, {
      method: method || 'GET',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': getCsrfToken(),
      },
      body: body ? JSON.stringify(body) : undefined,
    });
    const contentType = response.headers.get('Content-Type') || '';
    if (!contentType.includes('application/json')) {
      const error = new Error(
        'The server returned a page instead of JSON for ' + url +
          ' (HTTP ' + response.status + '). Restart Django and refresh the page.'
      );
      error.status = response.status;
      throw error;
    }
    const data = await response.json();
    if (!response.ok) {
      const error = new Error(data.error || 'The request could not be completed.');
      error.status = response.status;
      throw error;
    }
    return data;
  }

  function showAuth(message) {
    dashboardPanel.hidden = true;
    authPanel.hidden = false;
    authMessage.textContent = message || '';
  }

  function addTextItem(list, text) {
    const item = document.createElement('li');
    item.textContent = text;
    list.appendChild(item);
  }

  function formatDate(value) {
    if (!value) return '';
    return new Intl.DateTimeFormat(undefined, {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    }).format(new Date(value + 'T12:00:00'));
  }

  function formatSymptom(value) {
    return (symptomEmojis[value] || '✨') + ' ' + value;
  }

  function renderDashboard(data) {
    authPanel.hidden = true;
    dashboardPanel.hidden = false;
    dashboardMessage.textContent = '';
    document.getElementById('welcome').textContent = 'Welcome, ' + data.user.name;

    const prediction = data.prediction;
    let summary = prediction.average_cycle_length + '-day average cycle';
    if (prediction.current_phase) {
      summary += ' · ' + prediction.current_phase + ' phase';
    }
    document.getElementById('summary').textContent = summary;

    const lastPeriod = data.periods[data.periods.length - 1];
    document.getElementById('last-period-date').textContent = lastPeriod
      ? formatDate(lastPeriod.startDate) +
        (lastPeriod.endDate ? ' – ' + formatDate(lastPeriod.endDate) : ' (end date not recorded)')
      : 'No period logged';
    document.getElementById('ovulation-date').textContent = prediction.estimated_ovulation
      ? formatDate(prediction.estimated_ovulation)
      : 'Log a period to see an estimate';
    document.getElementById('next-period-date').textContent = prediction.predicted_next_start
      ? formatDate(prediction.predicted_next_start) +
        (prediction.predicted_next_end ? ' – ' + formatDate(prediction.predicted_next_end) : '')
      : 'Log a period to see a prediction';

    const insights = document.getElementById('insights');
    insights.replaceChildren();
    data.insights.forEach(function (insight) {
      addTextItem(insights, insight.title + ': ' + insight.summary);
    });

    const periods = document.getElementById('period-list');
    periods.replaceChildren();
    data.periods.forEach(function (period) {
      addTextItem(
        periods,
        formatDate(period.startDate) +
          (period.endDate ? ' – ' + formatDate(period.endDate) : ' (end date not recorded)') +
          ' — ' + period.flowIntensity + (period.notes ? ' — ' + period.notes : '')
      );
    });
    if (!data.periods.length) addTextItem(periods, 'No periods logged yet.');

    const symptoms = document.getElementById('symptom-list');
    symptoms.replaceChildren();
    data.symptoms.forEach(function (symptom) {
      const details = [
        symptom.logDate,
        'Pain ' + symptom.painLevel + '/5',
        'Energy ' + symptom.energyLevel + '/5',
        symptom.mood,
      ];
      if (symptom.symptoms.length) {
        details.push(symptom.symptoms.map(formatSymptom).join(', '));
      }
      if (symptom.notes) details.push(symptom.notes);
      addTextItem(symptoms, details.join(' — '));
    });
    if (!data.symptoms.length) addTextItem(symptoms, 'No symptoms logged yet.');
  }

  async function refreshDashboard() {
    renderDashboard(await api('/api/dashboard/'));
  }

  document.getElementById('show-register').addEventListener('click', function () {
    document.getElementById('login-form').hidden = true;
    this.hidden = true;
    document.getElementById('register-form').hidden = false;
    document.getElementById('show-login').hidden = false;
    authMessage.textContent = '';
  });

  document.getElementById('show-login').addEventListener('click', function () {
    document.getElementById('register-form').hidden = true;
    this.hidden = true;
    document.getElementById('login-form').hidden = false;
    document.getElementById('show-register').hidden = false;
    authMessage.textContent = '';
  });

  document.getElementById('login-form').addEventListener('submit', async function (event) {
    event.preventDefault();
    const form = new FormData(this);
    try {
      await api('/api/auth/login/', 'POST', {
        email: form.get('email'),
        password: form.get('password'),
      });
      await refreshDashboard();
    } catch (error) {
      authMessage.textContent = error.message;
    }
  });

  document.getElementById('register-form').addEventListener('submit', async function (event) {
    event.preventDefault();
    const form = new FormData(this);
    try {
      await api('/api/auth/register/', 'POST', {
        name: form.get('name'),
        email: form.get('email'),
        password: form.get('password'),
        baselineCycleLength: form.get('baselineCycleLength'),
        baselinePeriodLength: form.get('baselinePeriodLength'),
      });
      await refreshDashboard();
    } catch (error) {
      authMessage.textContent = error.message;
    }
  });

  document.getElementById('logout-button').addEventListener('click', async function () {
    try {
      await api('/api/auth/logout/', 'POST', {});
      showAuth('You have signed out.');
    } catch (error) {
      dashboardMessage.textContent = error.message;
    }
  });

  document.getElementById('period-form').addEventListener('submit', async function (event) {
    event.preventDefault();
    const form = new FormData(this);
    try {
      const data = await api('/api/periods/', 'POST', {
        startDate: form.get('startDate'),
        endDate: form.get('endDate'),
        flowIntensity: form.get('flowIntensity'),
        notes: form.get('notes'),
      });
      this.reset();
      renderDashboard(data);
      dashboardMessage.textContent = 'Period saved.';
    } catch (error) {
      dashboardMessage.textContent = error.message;
    }
  });

  document.getElementById('symptom-form').addEventListener('submit', async function (event) {
    event.preventDefault();
    const form = new FormData(this);
    try {
      const data = await api('/api/symptoms/', 'POST', {
        logDate: form.get('logDate'),
        flowLevel: form.get('flowLevel'),
        painLevel: form.get('painLevel'),
        energyLevel: form.get('energyLevel'),
        mood: form.get('mood'),
        symptoms: form.getAll('symptoms').concat(String(form.get('otherSymptoms') || '')
          .split(',')
          .map(function (symptom) { return symptom.trim(); })
          .filter(Boolean)),
        notes: form.get('notes'),
      });
      this.reset();
      renderDashboard(data);
      dashboardMessage.textContent = 'Symptoms saved.';
    } catch (error) {
      dashboardMessage.textContent = error.message;
    }
  });

  refreshDashboard().catch(function (error) {
    if (error.status === 401) {
      showAuth();
    } else {
      showAuth(error.message || 'Unable to load your tracker. Please refresh and try again.');
    }
  });
})();

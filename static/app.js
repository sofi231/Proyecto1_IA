const form = document.getElementById('ticket-form');
const resultEmpty = document.getElementById('result-empty');
const resultBox = document.getElementById('result-box');
const errorBox = document.getElementById('error-box');
const ticketId = document.getElementById('ticket-id');
const predictedClass = document.getElementById('predicted-class');
const probabilityBars = document.getElementById('probability-bars');

function resetState() {
  errorBox.classList.add('hidden');
  errorBox.textContent = '';
}

function renderProbabilities(probabilities) {
  probabilityBars.innerHTML = '';

  const entries = Object.entries(probabilities).sort((a, b) => b[1] - a[1]);
  for (const [label, value] of entries) {
    const row = document.createElement('div');
    row.className = 'bar-row';

    const labelEl = document.createElement('span');
    labelEl.className = 'bar-label';
    labelEl.textContent = label;

    const barWrap = document.createElement('div');
    barWrap.className = 'bar-wrap';

    const barFill = document.createElement('div');
    barFill.className = 'bar-fill';
    barFill.style.width = `${(value * 100).toFixed(2)}%`;

    const score = document.createElement('span');
    score.className = 'bar-score';
    score.textContent = `${(value * 100).toFixed(2)}%`;

    barWrap.appendChild(barFill);
    row.appendChild(labelEl);
    row.appendChild(barWrap);
    row.appendChild(score);

    probabilityBars.appendChild(row);
  }
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  resetState();

  const payload = {
    subject: document.getElementById('subject').value.trim(),
    description: document.getElementById('description').value.trim(),
  };

  try {
    const response = await fetch('/api/classify', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || 'Error desconocido al clasificar');
    }

    ticketId.textContent = data.ticket_id;
    predictedClass.textContent = data.predicted_class;
    renderProbabilities(data.probabilities || {});

    resultEmpty.classList.add('hidden');
    resultBox.classList.remove('hidden');
  } catch (error) {
    resultBox.classList.add('hidden');
    resultEmpty.classList.remove('hidden');
    errorBox.textContent = error.message;
    errorBox.classList.remove('hidden');
  }
});

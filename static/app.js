/* ── Elementos del DOM ───────────────────────────────────── */
const form            = document.getElementById('ticket-form');
const submitBtn       = document.getElementById('submit-btn');
const resultEmpty     = document.getElementById('result-empty');
const resultBox       = document.getElementById('result-box');
const errorBox        = document.getElementById('error-box');
const errorText       = document.getElementById('error-text');
const ticketIdBadge   = document.getElementById('ticket-id-badge');
const predictedClass  = document.getElementById('predicted-class');
const probabilityBars = document.getElementById('probability-bars');

/* ── Estilos por categoría ──────────────────────────────── */
const CATEGORY_STYLES = {
  'soporte tecnico':  { cls: 'cat-soporte',  color: '#3b82f6', bg: 'rgba(59,130,246,0.12)',  border: 'rgba(59,130,246,0.3)'  },
  'facturacion':      { cls: 'cat-factura',  color: '#f59e0b', bg: 'rgba(245,158,11,0.12)',  border: 'rgba(245,158,11,0.3)'  },
  'facturación':      { cls: 'cat-factura',  color: '#f59e0b', bg: 'rgba(245,158,11,0.12)',  border: 'rgba(245,158,11,0.3)'  },
  'consulta general': { cls: 'cat-consulta', color: '#a855f7', bg: 'rgba(168,85,247,0.12)',  border: 'rgba(168,85,247,0.3)'  },
  'queja':            { cls: 'cat-queja',    color: '#ef4444', bg: 'rgba(239,68,68,0.12)',   border: 'rgba(239,68,68,0.3)'   },
  'cancelacion':      { cls: 'cat-cancel',   color: '#64748b', bg: 'rgba(100,116,139,0.12)', border: 'rgba(100,116,139,0.3)' },
  'cancelación':      { cls: 'cat-cancel',   color: '#64748b', bg: 'rgba(100,116,139,0.12)', border: 'rgba(100,116,139,0.3)' },
};

function getCategoryStyle(name) {
  return CATEGORY_STYLES[name.toLowerCase()] ??
    { cls: 'cat-default', color: '#22c55e', bg: 'rgba(34,197,94,0.12)', border: 'rgba(34,197,94,0.3)' };
}

/* ── Clasificador ───────────────────────────────────────── */
function setLoading(btn, active) {
  btn.disabled = active;
  btn.classList.toggle('loading', active);
}

function showError(msg) {
  errorText.textContent = msg;
  errorBox.classList.remove('hidden');
  resultBox.classList.add('hidden');
  resultEmpty.classList.remove('hidden');
}

function hideError() {
  errorBox.classList.add('hidden');
  errorText.textContent = '';
}

function renderProbabilities(probabilities, winnerClass) {
  probabilityBars.innerHTML = '';
  const winner  = winnerClass.toLowerCase();
  const entries = Object.entries(probabilities).sort((a, b) => b[1] - a[1]);

  for (const [label, value] of entries) {
    const style   = getCategoryStyle(label);
    const isWinner = label.toLowerCase() === winner;
    const pct     = (value * 100).toFixed(1);

    const row = document.createElement('div');
    row.className = `bar-row${isWinner ? ' is-winner' : ''}`;

    const labelEl = document.createElement('span');
    labelEl.className = 'bar-label';
    labelEl.textContent = label;

    const track = document.createElement('div');
    track.className = 'bar-track';

    const fill = document.createElement('div');
    fill.className = `bar-fill ${style.cls}`;
    fill.style.width = '0%';

    const score = document.createElement('span');
    score.className = 'bar-score';
    score.textContent = `${pct}%`;

    track.appendChild(fill);
    row.appendChild(labelEl);
    row.appendChild(track);
    row.appendChild(score);
    probabilityBars.appendChild(row);

    requestAnimationFrame(() => requestAnimationFrame(() => { fill.style.width = `${pct}%`; }));
  }
}

function renderResult(data) {
  const style = getCategoryStyle(data.predicted_class);
  ticketIdBadge.textContent = data.ticket_id;
  predictedClass.textContent = data.predicted_class;
  predictedClass.style.color      = style.color;
  predictedClass.style.background = style.bg;
  predictedClass.style.border     = `1px solid ${style.border}`;
  renderProbabilities(data.probabilities || {}, data.predicted_class);
  resultEmpty.classList.add('hidden');
  resultBox.classList.remove('hidden');
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  hideError();

  const subject     = document.getElementById('subject').value.trim();
  const description = document.getElementById('description').value.trim();

  if (!subject && !description) {
    showError('Debes ingresar al menos el asunto o la descripción del ticket.');
    return;
  }

  setLoading(submitBtn, true);
  try {
    const res  = await fetch('/api/classify', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ subject, description }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Error desconocido.');
    renderResult(data);
  } catch (err) {
    showError(err.message);
  } finally {
    setLoading(submitBtn, false);
  }
});

/* ── Modales ────────────────────────────────────────────── */
function openModal(id)  { document.getElementById(id).classList.remove('hidden'); }
function closeModal(id) { document.getElementById(id).classList.add('hidden'); }

// Cerrar al hacer clic en el overlay
document.querySelectorAll('.modal-overlay').forEach(overlay => {
  overlay.addEventListener('click', (e) => {
    if (e.target === overlay) closeModal(overlay.id);
  });
});

// Botones de cierre
document.querySelectorAll('.modal-close').forEach(btn => {
  btn.addEventListener('click', () => closeModal(btn.dataset.close));
});

// Cerrar con Escape
document.addEventListener('keydown', (e) => {
  if (e.key !== 'Escape') return;
  document.querySelectorAll('.modal-overlay:not(.hidden)').forEach(m => closeModal(m.id));
});

/* ── Historial ──────────────────────────────────────────── */
document.getElementById('btn-history').addEventListener('click', async () => {
  openModal('modal-history');

  const loading  = document.getElementById('history-loading');
  const empty    = document.getElementById('history-empty');
  const list     = document.getElementById('history-list');

  loading.classList.remove('hidden');
  empty.classList.add('hidden');
  list.classList.add('hidden');
  list.innerHTML = '';

  try {
    const res     = await fetch('/api/history');
    const history = await res.json();

    loading.classList.add('hidden');

    if (!Array.isArray(history) || history.length === 0) {
      empty.classList.remove('hidden');
      return;
    }

    for (const item of history) {
      const style = getCategoryStyle(item.predicted_class);
      const date  = item.timestamp
        ? new Date(item.timestamp).toLocaleString('es-GT', { dateStyle: 'short', timeStyle: 'short' })
        : '—';

      const card = document.createElement('div');
      card.className = 'history-card';
      card.innerHTML = `
        <div class="history-card-top">
          <span class="history-id">${item.ticket_id ?? '—'}</span>
          <span class="history-date">${date}</span>
        </div>
        <span class="history-category" style="color:${style.color};background:${style.bg};border:1px solid ${style.border};">
          ${item.predicted_class}
        </span>
        <p class="history-subject">${item.subject || '(sin asunto)'}</p>
        <p class="history-desc">${item.description || '(sin descripción)'}</p>
      `;
      list.appendChild(card);
    }

    list.classList.remove('hidden');
  } catch {
    loading.textContent = 'Error al cargar el historial.';
  }
});

/* ── Reporte K-Fold ─────────────────────────────────────── */
document.getElementById('btn-report').addEventListener('click', async () => {
  openModal('modal-report');

  const loading = document.getElementById('report-loading');
  const errEl   = document.getElementById('report-error');
  const content = document.getElementById('report-content');

  loading.classList.remove('hidden');
  errEl.classList.add('hidden');
  content.classList.add('hidden');
  content.innerHTML = '';

  try {
    const res    = await fetch('/api/report');
    const report = await res.json();

    loading.classList.add('hidden');

    if (!res.ok) {
      errEl.textContent = report.error || 'No se pudo cargar el reporte.';
      errEl.classList.remove('hidden');
      return;
    }

    renderReport(report, content);
    content.classList.remove('hidden');
  } catch {
    loading.classList.add('hidden');
    errEl.textContent = 'Error de red al cargar el reporte.';
    errEl.classList.remove('hidden');
  }
});

function renderReport(report, container) {
  const accuracy = report.mean_accuracy != null ? (report.mean_accuracy * 100).toFixed(2) : '—';
  const f1       = report.macro_f1       != null ? (report.macro_f1       * 100).toFixed(2) : '—';
  const k        = report.k ?? '—';

  // ── Resumen ──
  const summary = document.createElement('div');
  summary.innerHTML = `
    <p class="report-section-title">Resumen global</p>
    <div class="report-summary">
      <div class="stat-card"><div class="stat-value">${accuracy}%</div><div class="stat-label">Accuracy media</div></div>
      <div class="stat-card"><div class="stat-value">${f1}%</div><div class="stat-label">Macro F1</div></div>
      <div class="stat-card"><div class="stat-value">${k}</div><div class="stat-label">Folds</div></div>
    </div>`;
  container.appendChild(summary);

  // ── Por fold ──
  if (Array.isArray(report.folds) && report.folds.length > 0) {
    const sec = document.createElement('div');
    const rows = report.folds.map((f, i) => `
      <tr>
        <td>Fold ${i + 1}</td>
        <td>${f.accuracy != null ? (f.accuracy * 100).toFixed(2) + '%' : '—'}</td>
        <td>${f.macro_f1 != null ? (f.macro_f1 * 100).toFixed(2) + '%' : '—'}</td>
        <td>${f.train_size ?? '—'}</td>
        <td>${f.test_size  ?? '—'}</td>
      </tr>`).join('');

    sec.innerHTML = `
      <p class="report-section-title">Resultados por fold</p>
      <table class="fold-table">
        <thead><tr><th>Fold</th><th>Accuracy</th><th>Macro F1</th><th>Train</th><th>Test</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>`;
    container.appendChild(sec);
  }

  // ── Por clase ──
  const perClass = report.per_class_metrics ?? report.class_metrics;
  if (perClass && typeof perClass === 'object') {
    const sec = document.createElement('div');
    const cards = Object.entries(perClass).map(([cls, m]) => {
      const style = getCategoryStyle(cls);
      return `
        <div class="class-card">
          <div class="class-card-name" style="color:${style.color}">${cls}</div>
          <div class="class-metrics">
            <div class="class-metric"><span class="class-metric-val">${m.precision != null ? (m.precision*100).toFixed(1)+'%' : '—'}</span><span class="class-metric-key">prec</span></div>
            <div class="class-metric"><span class="class-metric-val">${m.recall    != null ? (m.recall*100).toFixed(1)+'%'    : '—'}</span><span class="class-metric-key">rec</span></div>
            <div class="class-metric"><span class="class-metric-val">${m.f1        != null ? (m.f1*100).toFixed(1)+'%'        : '—'}</span><span class="class-metric-key">F1</span></div>
          </div>
        </div>`;
    }).join('');

    sec.innerHTML = `<p class="report-section-title">Métricas por clase</p><div class="per-class-grid">${cards}</div>`;
    container.appendChild(sec);
  }
}

/* ── Reentrenar ─────────────────────────────────────────── */
document.getElementById('btn-retrain').addEventListener('click', () => {
  openModal('modal-retrain');
  const status = document.getElementById('retrain-status');
  status.className = 'retrain-status hidden';
  status.textContent = '';
});

document.getElementById('btn-retrain-confirm').addEventListener('click', async () => {
  const btn         = document.getElementById('btn-retrain-confirm');
  const status      = document.getElementById('retrain-status');
  const datasetPath = document.getElementById('retrain-dataset').value.trim();
  const k           = parseInt(document.getElementById('retrain-k').value, 10) || 5;
  const alpha       = parseFloat(document.getElementById('retrain-alpha').value) || 1.0;

  status.className = 'retrain-status hidden';
  status.textContent = '';
  setLoading(btn, true);

  try {
    const res  = await fetch('/api/retrain', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ dataset_path: datasetPath, k, alpha }),
    });
    const data = await res.json();

    if (!res.ok) throw new Error(data.error || 'Error durante el reentrenamiento.');

    const acc = data.kfold_summary?.mean_accuracy != null
      ? ` · Accuracy: ${(data.kfold_summary.mean_accuracy * 100).toFixed(2)}%`
      : '';
    const f1  = data.kfold_summary?.macro_f1 != null
      ? ` · F1: ${(data.kfold_summary.macro_f1 * 100).toFixed(2)}%`
      : '';

    status.textContent = `Reentrenamiento completado con ${data.samples} muestras.${acc}${f1}`;
    status.className = 'retrain-status success';
  } catch (err) {
    status.textContent = err.message;
    status.className = 'retrain-status error';
  } finally {
    setLoading(btn, false);
  }
});

/**
 * main.js — NumericalSolver
 * Maneja la UI, las llamadas a la API Flask y el renderizado de resultados.
 */

'use strict';

// Estado global de la última ejecución
let lastPlotB64 = '';
let lastConvB64 = '';
let currentMethod = 'newton';

// ============================================================
// UI helpers
// ============================================================
const $ = id => document.getElementById(id);
const f8 = n => Number(n).toFixed(8);
const fs = n => Number(n).toPrecision(7);

function setPlaceholder(v) {
  $('placeholder').style.display = v ? 'flex' : 'none';
}

function showError(msg) {
  setPlaceholder(false);
  const eb = $('error-box');
  eb.textContent = '⚠ ' + msg;
  eb.classList.add('visible');
}

function clearError() {
  $('error-box').classList.remove('visible');
}

function setLoading(v) {
  const lb = $('loading-box');
  lb.classList.toggle('visible', v);
}

function toggleStep(header) {
  header.parentElement.classList.toggle('open');
}

// ============================================================
// Navegación entre métodos
// ============================================================
function switchMethod(method) {
  currentMethod = method;
  document.querySelectorAll('.tab-btn').forEach(b =>
    b.classList.toggle('active', b.dataset.method === method)
  );
  document.querySelectorAll('.method-section').forEach(s =>
    s.classList.toggle('active', s.id === `section-${method}`)
  );
  clearResults();
}

function clearResults() {
  clearError();
  setPlaceholder(true);
  $('result-summary').style.display  = 'none';
  $('charts-row').style.display      = 'none';
  $('steps-wrapper').style.display   = 'none';
  $('steps-body').innerHTML          = '';
  $('conv-fill').style.width         = '0%';
  lastPlotB64 = '';
  lastConvB64 = '';
  setView('steps');
}

// ============================================================
// Cargar preset en los campos del formulario
// ============================================================
function loadPreset(preset, method) {
  if (method === 'newton') {
    $('nr-fx').value      = preset.fx;
    $('nr-dfx').value     = preset.dfx;
    $('nr-x0').value      = preset.x0;
    $('nr-tol').value     = preset.tolerance;
    $('nr-maxiter').value = preset.max_iter;
  } else if (method === 'secant') {
    $('sec-fx').value      = preset.fx;
    $('sec-x0').value      = preset.x0;
    $('sec-x1').value      = preset.x1;
    $('sec-tol').value     = preset.tolerance;
    $('sec-maxiter').value = preset.max_iter;
  } else {
    $('fp-gx').value      = preset.gx;
    $('fp-fx').value      = preset.fx;
    $('fp-x0').value      = preset.x0;
    $('fp-tol').value     = preset.tolerance;
    $('fp-maxiter').value = preset.max_iter;
  }
  runMethod(method);
}

// ============================================================
// Ejecutar método — llama a la API Flask
// ============================================================
async function runMethod(method) {
  clearResults();
  setPlaceholder(false);
  setLoading(true);

  let payload = {};
  if (method === 'newton') {
    payload = {
      fx: $('nr-fx').value.trim(),
      dfx: $('nr-dfx').value.trim(),
      x0: parseFloat($('nr-x0').value),
      tolerance: parseFloat($('nr-tol').value),
      max_iter: parseInt($('nr-maxiter').value),
    };
  } else if (method === 'secant') {
    payload = {
      fx: $('sec-fx').value.trim(),
      x0: parseFloat($('sec-x0').value),
      x1: parseFloat($('sec-x1').value),
      tolerance: parseFloat($('sec-tol').value),
      max_iter: parseInt($('sec-maxiter').value),
    };
  } else {
    payload = {
      gx: $('fp-gx').value.trim(),
      fx: $('fp-fx').value.trim(),
      x0: parseFloat($('fp-x0').value),
      tolerance: parseFloat($('fp-tol').value),
      max_iter: parseInt($('fp-maxiter').value),
    };
  }

  try {
    const res  = await fetch(`/api/solve/${method}`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify(payload),
    });
    const data = await res.json();
    setLoading(false);

    if (!data.ok) {
      showError(data.error || 'Error desconocido del servidor.');
      return;
    }

    lastPlotB64 = data.plot || '';
    lastConvB64 = data.convergence_plot || '';

    renderSummary(data.result);
    renderCharts(data.plot, data.convergence_plot);
    renderSteps(data.result, method);
    renderTable(data.result, method);

  } catch (e) {
    setLoading(false);
    showError('Error de conexión con el servidor: ' + e.message);
  }
}

// ============================================================
// Renderizar resumen
// ============================================================
function renderSummary(result) {
  $('stat-root').textContent  = f8(result.root);
  $('stat-froot').textContent = Number(result.f_root).toExponential(4);
  $('stat-iters').textContent = result.iterations.length;

  const s = $('stat-status');
  if (result.converged) {
    s.textContent = 'Convergió ✓';
    s.className   = 'stat-value converged';
  } else {
    s.textContent = 'Máx. iter.';
    s.className   = 'stat-value diverged';
  }

  $('result-summary').style.display = 'block';
  setTimeout(() => {
    $('conv-fill').style.width = (result.converged ? 100 : 55) + '%';
  }, 60);
}

// ============================================================
// Renderizar gráficas
// ============================================================
function renderCharts(plotB64, convB64) {
  const row = $('charts-row');
  if (!plotB64 && !convB64) { row.style.display = 'none'; return; }
  if (plotB64) $('plot-img').src = 'data:image/png;base64,' + plotB64;
  if (convB64) $('conv-img').src = 'data:image/png;base64,' + convB64;
  row.style.display = 'grid';
}

// ============================================================
// Vista: paso a paso vs tabla
// ============================================================
function setView(v) {
  $('btn-steps').classList.toggle('active', v === 'steps');
  $('btn-table').classList.toggle('active', v === 'table');
  $('steps-body').style.display = v === 'steps' ? 'flex' : 'none';
  $('table-body').style.display = v === 'table' ? 'block' : 'none';
}

// ============================================================
// Renderizar paso a paso
// ============================================================
function pillClass(err) {
  return err < 1e-4 ? 'pill-low' : err < 0.05 ? 'pill-mid' : 'pill-high';
}

function renderSteps(result, method) {
  const body = $('steps-body');
  body.innerHTML = '';

  const tol  = result.tolerance;
  const iters = result.iterations;

  iters.forEach((step, idx) => {
    const isLast   = idx === iters.length - 1;
    const converged = step.error < tol;
    const numClass  = `step-num-${method === 'newton' ? 'newton' : method === 'secant' ? 'secant' : 'fixed'}`;

    const card = document.createElement('div');
    card.className = 'step-card';
    card.style.animationDelay = `${idx * 30}ms`;

    let summaryTitle, summarySub, detailHTML;

    if (method === 'newton') {
      summaryTitle = `Iteración ${step.iteration} — x = ${fs(step.x)}`;
      summarySub   = `f(x) = ${fs(step.fx)} · f′(x) = ${fs(step.dfx)}`;
      const ratio  = step.fx / step.dfx;
      detailHTML = `
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">📌</div><div class="fs-tag">Entrada</div></div>
          <div class="fs-content"><span class="eq">x actual = <span class="vn">${f8(step.x)}</span></span></div>
        </div>
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">①</div><div class="fs-tag">Calcular f(x)</div></div>
          <div class="fs-content">
            <span class="eq">f(${f8(step.x)}) = <span class="vn">${f8(step.fx)}</span></span>
          </div>
        </div>
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">②</div><div class="fs-tag">Calcular f′(x)</div></div>
          <div class="fs-content">
            <span class="eq">f′(${f8(step.x)}) = <span class="vn">${f8(step.dfx)}</span></span>
          </div>
        </div>
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">③</div><div class="fs-tag">Cociente f/f′</div></div>
          <div class="fs-content">
            <span class="eq">${f8(step.fx)} / ${f8(step.dfx)} = <span class="ve">${f8(ratio)}</span></span>
          </div>
        </div>
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">④</div><div class="fs-tag">x_nuevo</div></div>
          <div class="fs-content">
            <span class="eq">x_nuevo = ${f8(step.x)} − (${f8(ratio)})</span>
            <span class="eq">x_nuevo = <span class="result">${f8(step.x_new)}</span></span>
          </div>
        </div>
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">⑤</div><div class="fs-tag">Error</div></div>
          <div class="fs-content">
            <span class="eq">ε = |${f8(step.x_new)} − ${f8(step.x)}| = <span class="ve">${f8(step.error)}</span></span>
            <span class="sub">${converged
              ? '<span class="ok">✓ ε < tol → Convergió</span>'
              : '<span class="no">✗ ε ≥ tol → Continuar</span>'}</span>
          </div>
        </div>`;

    } else if (method === 'secant') {
      summaryTitle = `Iteración ${step.iteration} — x₀=${fs(step.x0)} · x₁=${fs(step.x1)}`;
      summarySub   = `f(x₀) = ${fs(step.fx0)} · f(x₁) = ${fs(step.fx1)}`;
      const num = step.fx1 * (step.x1 - step.x0);
      const den = step.fx1 - step.fx0;
      detailHTML = `
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">📌</div><div class="fs-tag">Puntos actuales</div></div>
          <div class="fs-content">
            <span class="eq">x₀ = <span class="vs">${f8(step.x0)}</span></span>
            <span class="eq">x₁ = <span class="vs">${f8(step.x1)}</span></span>
          </div>
        </div>
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">①</div><div class="fs-tag">Evaluar f</div></div>
          <div class="fs-content">
            <span class="eq">f(x₀) = <span class="vs">${f8(step.fx0)}</span></span>
            <span class="eq">f(x₁) = <span class="vs">${f8(step.fx1)}</span></span>
          </div>
        </div>
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">②</div><div class="fs-tag">Numerador</div></div>
          <div class="fs-content">
            <span class="eq">f(x₁)·(x₁−x₀) = ${f8(step.fx1)} · ${f8(step.x1 - step.x0)}</span>
            <span class="eq">= <span class="ve">${f8(num)}</span></span>
          </div>
        </div>
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">③</div><div class="fs-tag">Denominador</div></div>
          <div class="fs-content">
            <span class="eq">f(x₁)−f(x₀) = ${f8(step.fx1)} − (${f8(step.fx0)})</span>
            <span class="eq">= <span class="ve">${f8(den)}</span></span>
          </div>
        </div>
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">④</div><div class="fs-tag">x_nuevo</div></div>
          <div class="fs-content">
            <span class="eq">x_nuevo = ${f8(step.x1)} − (${f8(num)}) / (${f8(den)})</span>
            <span class="eq">x_nuevo = <span class="result">${f8(step.x_new)}</span></span>
          </div>
        </div>
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">⑤</div><div class="fs-tag">Error</div></div>
          <div class="fs-content">
            <span class="eq">ε = <span class="ve">${f8(step.error)}</span></span>
            <span class="sub">${converged
              ? '<span class="ok">✓ Convergió</span>'
              : '<span class="no">✗ Continuar: x_nuevo → x₁, x₁ → x₀</span>'}</span>
          </div>
        </div>`;

    } else { // fixed_point
      summaryTitle = `Iteración ${step.iteration} — x = ${fs(step.x)}`;
      summarySub   = `g(x) = ${fs(step.gx)} · f(x) = ${fs(step.fx)}`;
      detailHTML = `
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">📌</div><div class="fs-tag">Entrada</div></div>
          <div class="fs-content"><span class="eq">x = <span class="vg">${f8(step.x)}</span></span></div>
        </div>
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">①</div><div class="fs-tag">Evaluar f(x)</div></div>
          <div class="fs-content">
            <span class="eq">f(${f8(step.x)}) = <span class="ve">${f8(step.fx)}</span></span>
          </div>
        </div>
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">②</div><div class="fs-tag">Aplicar g(x)</div></div>
          <div class="fs-content">
            <span class="eq">x_nuevo = g(${f8(step.x)}) = <span class="result">${f8(step.gx)}</span></span>
          </div>
        </div>
        <div class="formula-step">
          <div class="fs-label"><div class="fs-num">③</div><div class="fs-tag">Error</div></div>
          <div class="fs-content">
            <span class="eq">ε = |${f8(step.x_new)} − ${f8(step.x)}| = <span class="ve">${f8(step.error)}</span></span>
            <span class="sub">${converged
              ? '<span class="ok">✓ Punto fijo encontrado</span>'
              : '<span class="no">✗ x_nuevo pasa a ser el nuevo x</span>'}</span>
          </div>
        </div>`;
    }

    card.innerHTML = `
      <div class="step-card-header" onclick="toggleStep(this)">
        <div class="step-num ${numClass}">${step.iteration}</div>
        <div class="step-summary">
          <div class="step-title">${summaryTitle}</div>
          <div class="step-sub">${summarySub}</div>
        </div>
        <span class="step-pill ${pillClass(step.error)}">ε = ${f8(step.error)}</span>
        <span class="step-chevron">▼</span>
      </div>
      <div class="step-detail">
        <div class="formula-block">${detailHTML}</div>
        ${isLast && converged
          ? `<div class="converged-banner">🎯 Raíz encontrada: x ≈ ${f8(step.x_new)} con ε = ${f8(step.error)} < ${tol}</div>`
          : ''}
      </div>`;

    body.appendChild(card);
    if (idx === 0) card.classList.add('open');
  });

  $('iter-count').textContent = `${iters.length} iteraciones`;
  $('steps-wrapper').style.display = 'block';
}

// ============================================================
// Renderizar tabla
// ============================================================
function ecls(e) { return e < 1e-4 ? 'el' : e < 0.05 ? 'em' : 'eh'; }

function renderTable(result, method) {
  const thead = $('t-head'), tbody = $('t-body');
  const iters = result.iterations;

  if (method === 'newton') {
    thead.innerHTML = `<tr><th>Iter.</th><th>x</th><th>f(x)</th><th>f'(x)</th><th>x_nuevo</th><th>Error ε</th></tr>`;
    tbody.innerHTML = iters.map((s, i) => `<tr class="${i === iters.length - 1 ? 'last-row' : ''}">
      <td>${s.iteration}</td><td class="xv">${f8(s.x)}</td>
      <td class="fv">${Number(s.fx).toExponential(4)}</td>
      <td>${Number(s.dfx).toExponential(4)}</td>
      <td class="xv">${f8(s.x_new)}</td>
      <td class="${ecls(s.error)}">${f8(s.error)}</td></tr>`).join('');
  } else if (method === 'secant') {
    thead.innerHTML = `<tr><th>Iter.</th><th>x₀</th><th>x₁</th><th>f(x₀)</th><th>f(x₁)</th><th>x_nuevo</th><th>Error ε</th></tr>`;
    tbody.innerHTML = iters.map((s, i) => `<tr class="${i === iters.length - 1 ? 'last-row' : ''}">
      <td>${s.iteration}</td><td>${f8(s.x0)}</td><td>${f8(s.x1)}</td>
      <td class="fv">${Number(s.fx0).toExponential(4)}</td>
      <td class="fv">${Number(s.fx1).toExponential(4)}</td>
      <td class="xv">${f8(s.x_new)}</td>
      <td class="${ecls(s.error)}">${f8(s.error)}</td></tr>`).join('');
  } else {
    thead.innerHTML = `<tr><th>Iter.</th><th>x</th><th>f(x)</th><th>g(x)</th><th>x_nuevo</th><th>Error ε</th></tr>`;
    tbody.innerHTML = iters.map((s, i) => `<tr class="${i === iters.length - 1 ? 'last-row' : ''}">
      <td>${s.iteration}</td><td class="xv">${f8(s.x)}</td>
      <td class="fv">${Number(s.fx).toExponential(4)}</td>
      <td class="xv">${f8(s.gx)}</td>
      <td class="xv">${f8(s.x_new)}</td>
      <td class="${ecls(s.error)}">${f8(s.error)}</td></tr>`).join('');
  }
}

// ============================================================
// Exportar PDF
// ============================================================
async function exportPDF() {
  try {
    const res = await fetch('/api/export/pdf', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ plot: lastPlotB64, convergence_plot: lastConvB64 }),
    });
    if (!res.ok) { const d = await res.json(); alert('Error: ' + d.error); return; }
    const blob = await res.blob();
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement('a');
    a.href = url; a.download = 'reporte_numericos.pdf'; a.click();
    URL.revokeObjectURL(url);
  } catch (e) { alert('Error al exportar PDF: ' + e.message); }
}

// ============================================================
// Exportar Excel
// ============================================================
async function exportExcel() {
  try {
    const res = await fetch('/api/export/excel', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({}),
    });
    if (!res.ok) { const d = await res.json(); alert('Error: ' + d.error); return; }
    const blob = await res.blob();
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement('a');
    a.href = url; a.download = 'resultados_numericos.xlsx'; a.click();
    URL.revokeObjectURL(url);
  } catch (e) { alert('Error al exportar Excel: ' + e.message); }
}

// Inicializar
setPlaceholder(true);

// vs-explore.js — figures the reader can change, drawn by scripts/docs_figures.
// The script pre-draws every state as its own panel (a wide and a phone SVG); this
// component only shows and hides them, so every drawing comes from one place.
//
//   figure.vs-explore
//     .vs-controls[hidden]          rows of buttons, shown once this script runs
//       .vs-row[data-vs-key][data-vs-when]   one setting; a hidden row gives its key no value
//         button[data-vs-value][data-vs-when][data-vs-default][aria-pressed]
//       .vs-card[data-vs-set="k=v;…"][data-vs-marks="…"]   a takeaway: sets the rows, lights marks
//     .vs-stage[data-vs-show="{key}"][data-vs-compare="{key}"]
//       .vs-panel[data-vs-panel][hidden]   one state; the default one carries no `hidden`
//   .vs-plot[data-vs-guide]          a line plot: its .vs-pts circles and a hidden .vs-guide
//   .vs-hl[data-vs-mark]             a ring a takeaway card shows
//
// Without JavaScript the controls stay hidden and the default panel shows. The
// component never moves focus, and scrolls only to bring a figure into view
// when its takeaway card is pressed.
(() => {
  const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const holds = (cond, state) => {
    if (!cond) return true;
    const m = cond.match(/^([\w-]+)(!?=)(.*)$/);
    if (!m) return true;
    return m[2] === '=' ? state[m[1]] === m[3] : state[m[1]] !== m[3];
  };

  function setup(fig) {
    const controls = fig.querySelector('[data-vs-controls]');
    const stage = fig.querySelector('[data-vs-stage]');
    if (!controls || !stage) return;
    const rows = [...controls.querySelectorAll('.vs-row[data-vs-key]')];
    const cards = [...controls.querySelectorAll('.vs-card')];
    const status = controls.querySelector('.vs-status');
    const panels = new Map([...stage.querySelectorAll(':scope > [data-vs-panel]')].map((p) => [p.dataset.vsPanel, p]));
    const state = {};
    for (const row of rows) {
      const on = row.querySelector('button[aria-pressed="true"]');
      state[row.dataset.vsKey] = on ? on.dataset.vsValue : '';
    }

    function render() {
      const live = {};
      for (const row of rows) {
        const key = row.dataset.vsKey;
        row.hidden = !holds(row.dataset.vsWhen, state);
        const buttons = [...row.querySelectorAll('button[data-vs-value]')];
        for (const b of buttons) b.hidden = !holds(b.dataset.vsWhen, state);
        const shown = buttons.filter((b) => !b.hidden);
        if (!shown.some((b) => b.dataset.vsValue === state[key])) {
          const pick = shown.find((b) => b.hasAttribute('data-vs-default')) || shown[0];
          state[key] = pick ? pick.dataset.vsValue : '';
        }
        for (const b of buttons) b.setAttribute('aria-pressed', String(b.dataset.vsValue === state[key]));
        if (!row.hidden) live[key] = state[key];
      }
      const fill = (tpl) => (tpl || '').replace(/\{([\w-]+)\}/g, (_, k) => live[k] ?? '');
      const main = fill(stage.dataset.vsShow);
      const other = fill(stage.dataset.vsCompare);
      const second = other && other !== main && panels.has(other) ? other : null;
      for (const [id, panel] of panels) {
        panel.hidden = id !== main && id !== second;
        panel.style.order = id === second ? '1' : '';
      }
      stage.classList.toggle('is-compare', Boolean(second));
      if (status) {
        const names = [main, second].filter(Boolean).map((id) => panels.get(id)?.dataset.vsTitle).filter(Boolean);
        status.textContent = names.length ? `Showing ${names.join(' beside ')}` : '';
      }
    }

    function light(marks) {
      for (const el of fig.querySelectorAll('.vs-hl.is-on')) el.classList.remove('is-on');
      for (const mark of marks) {
        for (const el of stage.querySelectorAll(`.vs-panel:not([hidden]) .vs-hl[data-vs-mark~="${CSS.escape(mark)}"]`)) {
          el.classList.add('is-on');
        }
      }
    }

    for (const row of rows) {
      row.addEventListener('click', (event) => {
        const b = event.target.closest('button[data-vs-value]');
        if (!b || b.hidden || !row.contains(b)) return;
        state[row.dataset.vsKey] = b.dataset.vsValue;
        for (const c of cards) c.setAttribute('aria-pressed', 'false');
        light([]);
        render();
      });
    }
    for (const card of cards) {
      card.addEventListener('click', () => {
        for (const part of (card.dataset.vsSet || '').split(';')) {
          const at = part.indexOf('=');
          if (at > 0) state[part.slice(0, at)] = part.slice(at + 1);
        }
        render();
        for (const c of cards) c.setAttribute('aria-pressed', String(c === card));
        light((card.dataset.vsMarks || '').split(/\s+/).filter(Boolean));
        stage.scrollIntoView({block: 'nearest', inline: 'nearest', behavior: reduced() ? 'auto' : 'smooth'});
      });
    }
    for (const plot of stage.querySelectorAll('[data-vs-guide]')) guide(plot);
    controls.hidden = false;
    render();
  }

  // A line plot's guide: a dashed line and a readout of the point nearest the pointer.
  function guide(plot) {
    const svg = plot.ownerSVGElement;
    const g = plot.querySelector('.vs-guide');
    if (!svg || !g) return;
    const [rule, dot, box, label] = [g.querySelector('path'), g.querySelector('circle'), g.querySelector('rect'), g.querySelector('text')];
    const area = plot.querySelector(':scope > rect').getBBox();
    let points = null;
    const show = (event) => {
      const matrix = svg.getScreenCTM();
      if (!matrix) return;
      points ??= [...plot.querySelectorAll('.vs-pts > circle')].map((c) => ({
        x: +c.getAttribute('cx'), y: +c.getAttribute('cy'), text: c.querySelector('title')?.textContent ?? '',
      }));
      if (!points.length) return;
      const at = new DOMPoint(event.clientX, event.clientY).matrixTransform(matrix.inverse());
      let lo = 0, hi = points.length - 1;
      while (lo < hi) { const mid = (lo + hi) >> 1; if (points[mid].x < at.x) lo = mid + 1; else hi = mid; }
      const p = lo > 0 && Math.abs(points[lo - 1].x - at.x) < Math.abs(points[lo].x - at.x) ? points[lo - 1] : points[lo];
      rule.setAttribute('d', `M${p.x} ${area.y}L${p.x} ${area.y + area.height}`);
      dot.setAttribute('cx', p.x);
      dot.setAttribute('cy', p.y);
      label.textContent = p.text;
      const right = p.x < area.x + area.width / 2;
      label.setAttribute('text-anchor', right ? 'start' : 'end');
      label.setAttribute('x', p.x + (right ? 14 : -14));
      g.setAttribute('visibility', 'visible');
      const b = label.getBBox();
      box.setAttribute('x', b.x - 8);
      box.setAttribute('y', b.y - 5);
      box.setAttribute('width', b.width + 16);
      box.setAttribute('height', b.height + 10);
    };
    plot.addEventListener('pointermove', show);
    plot.addEventListener('pointerdown', show);
    plot.addEventListener('pointerleave', () => g.setAttribute('visibility', 'hidden'));
  }

  const start = () => {
    document.querySelectorAll('figure.vs-explore').forEach(setup);
    // A figure that does not change still gets its plots' guides.
    document.querySelectorAll('figure.vs-fig:not(.vs-explore) [data-vs-guide]').forEach(guide);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();

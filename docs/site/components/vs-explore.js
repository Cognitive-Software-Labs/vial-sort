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
//       .vs-row[data-vs-multi]      on/off buttons instead: each shows or hides its layers
//   .vs-plot[data-vs-guide]          a line plot: its .vs-pts circles and a hidden .vs-guide
//   .vs-hl[data-vs-mark]             a ring a takeaway card shows
//   [data-vs-layer="key=value"]      marks shown while that value is on (an on/off row) or
//                                    picked (any other row); .vs-layer-off without JavaScript
//   .vs-pick[data-vs-set]            a mark the reader can click or press Enter on; it sets
//                                    the rows as a takeaway card does
//
// Without JavaScript the controls stay hidden and the default panel shows. The
// component never moves focus, and scrolls only to bring a figure into view
// when its takeaway card is pressed.
(() => {
  const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const has = (v, want) => (v instanceof Set ? v.has(want) : v === want);
  const holds = (cond, state) => {
    if (!cond) return true;
    const m = cond.match(/^([\w-]+)(!?=)(.*)$/);
    if (!m) return true;
    return m[2] === '=' ? has(state[m[1]], m[3]) : !has(state[m[1]], m[3]);
  };

  function setup(fig) {
    const controls = fig.querySelector('[data-vs-controls]');
    const stage = fig.querySelector('[data-vs-stage]');
    if (!controls || !stage) return;
    const rows = [...controls.querySelectorAll('.vs-row[data-vs-key]')];
    const cards = [...controls.querySelectorAll('.vs-card')];
    const status = controls.querySelector('.vs-status');
    const panels = new Map([...stage.querySelectorAll(':scope > [data-vs-panel]')].map((p) => [p.dataset.vsPanel, p]));
    const layers = [...stage.querySelectorAll('[data-vs-layer]')].map((el) => {
      const at = el.dataset.vsLayer.indexOf('=');
      return {el, key: el.dataset.vsLayer.slice(0, at), value: el.dataset.vsLayer.slice(at + 1)};
    });
    const picks = [...stage.querySelectorAll('.vs-pick[data-vs-set]')];
    const multi = new Set(rows.filter((r) => r.hasAttribute('data-vs-multi')).map((r) => r.dataset.vsKey));
    const state = {};
    for (const row of rows) {
      const on = [...row.querySelectorAll('button[aria-pressed="true"]')];
      state[row.dataset.vsKey] = multi.has(row.dataset.vsKey)
        ? new Set(on.map((b) => b.dataset.vsValue)) : (on[0] ? on[0].dataset.vsValue : '');
    }
    const assign = (sets) => {
      for (const part of (sets || '').split(';')) {
        const at = part.indexOf('=');
        if (at <= 0) continue;
        const key = part.slice(0, at), value = part.slice(at + 1);
        state[key] = multi.has(key) ? new Set(value.split(/\s+/).filter(Boolean)) : value;
      }
    };

    function render() {
      const live = {};
      for (const row of rows) {
        const key = row.dataset.vsKey;
        row.hidden = !holds(row.dataset.vsWhen, state);
        const buttons = [...row.querySelectorAll('button[data-vs-value]')];
        if (multi.has(key)) {
          for (const b of buttons) b.setAttribute('aria-pressed', String(state[key].has(b.dataset.vsValue)));
          continue;
        }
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
      for (const {el, key, value} of layers) el.classList.toggle('vs-layer-off', !has(state[key], value));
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
        const key = row.dataset.vsKey, value = b.dataset.vsValue;
        if (multi.has(key)) {
          if (state[key].has(value)) state[key].delete(value); else state[key].add(value);
        } else state[key] = value;
        for (const c of cards) c.setAttribute('aria-pressed', 'false');
        light([]);
        render();
        if (multi.has(key) && status) status.textContent = `${b.textContent.trim()} ${state[key].has(value) ? 'shown' : 'hidden'}`;
      });
    }
    for (const pick of picks) {
      const go = () => {
        assign(pick.dataset.vsSet);
        for (const c of cards) c.setAttribute('aria-pressed', 'false');
        light([]);
        render();
        // A pick that hid its own panel would leave focus nowhere: move it to the same pick
        // in the panel now shown, or else to the button the pick pressed.
        if (!pick.getClientRects().length) {
          const same = picks.find((p) => p !== pick && p.dataset.vsSet === pick.dataset.vsSet && p.getClientRects().length);
          const first = (pick.dataset.vsSet || '').split(';')[0].split('=')[0];
          const row = rows.find((r) => r.dataset.vsKey === first && !r.hidden);
          (same || row?.querySelector('button[aria-pressed="true"]'))?.focus({preventScroll: true});
        }
      };
      pick.addEventListener('click', go);
      pick.addEventListener('keydown', (event) => {
        if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); go(); }
      });
    }
    for (const card of cards) {
      card.addEventListener('click', () => {
        assign(card.dataset.vsSet);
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

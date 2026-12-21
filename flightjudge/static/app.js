/* FlightJudge UI — vanilla JS, no dependencies, no network beyond 127.0.0.1. */
'use strict';

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
const store = {
  get(k, d) { try { const v = localStorage.getItem('fj.' + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem('fj.' + k, JSON.stringify(v)); } catch (e) { /* quota */ } },
};
const VERDICT = {
  AC: 'Accepted', WA: 'Wrong Answer', TLE: 'Time Limit Exceeded', RE: 'Runtime Error', CE: 'Compilation Error',
  OLE: 'Output Limit Exceeded', MLE: 'Memory Limit Exceeded', SKIP: 'Skipped', CANCELLED: 'Cancelled',
  IE: 'Internal Error', OK: 'Finished',
};

const state = {
  problems: [],
  current: null,        // detail of the open problem
  jobs: {},             // slug -> job id in flight
  results: {},          // slug -> last finished job (this session)
  reveals: {},          // submission id -> reveal payload
};

/* ------------------------------------------------------------------ utilities */
function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
async function api(path, body) {
  const opts = body === undefined ? {} : {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-FlightJudge': '1' },
    body: JSON.stringify(body),
  };
  const r = await fetch(path, opts);
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.error || ('HTTP ' + r.status));
  return data;
}
let toastTimer = null;
function toast(msg) {
  const t = $('#toast');
  t.textContent = msg; t.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { t.hidden = true; }, 2400);
}
function ago(ts) {
  const s = Date.now() / 1000 - ts;
  if (s < 45) return 'just now';
  if (s < 3600) return Math.round(s / 60) + ' min ago';
  if (s < 86400) return Math.round(s / 3600) + ' h ago';
  if (s < 86400 * 7) return Math.round(s / 86400) + ' d ago';
  return new Date(ts * 1000).toLocaleDateString();
}
function fmtBytes(n) {
  if (n < 1024) return n + ' B';
  if (n < 1024 * 1024) return (n / 1024).toFixed(1) + ' KB';
  return (n / 1048576).toFixed(1) + ' MB';
}
function fmtMem(kb) { return kb >= 1024 ? (kb / 1024).toFixed(kb >= 10240 ? 0 : 1) + ' MB' : kb + ' KB'; }
function pill(v) { return `<span class="pill v-${esc(v)}" title="${esc(VERDICT[v] || v)}">${esc(v)}</span>`; }
async function copyText(text) {
  try { await navigator.clipboard.writeText(text); toast('Copied'); }
  catch (e) {
    const ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta); ta.select();
    document.execCommand('copy'); ta.remove(); toast('Copied');
  }
}

/* ------------------------------------------------------------------ markdown (statements) */
function inlineMd(text) {
  // $...$ is TeX math (rendered to MathML); everything else is Markdown text.
  const parts = text.split(/(\$[^$]+\$)/g);
  return parts.map(part => (part.length > 2 && part.startsWith('$') && part.endsWith('$'))
    ? texToMathML(part.slice(1, -1), false) : inlineText(part)).join('');
}
function formatBox(lines) {
  // Input/output layout: one row per line, whitespace-separated items typeset as math.
  return '<div class="format-box">' + lines.map(ln => '<div class="format-line">' +
    ln.trim().split(/\s+/).filter(Boolean).map(t => texToMathML(t, false)).join('') + '</div>').join('') + '</div>';
}
function inlineText(text) {
  let s = esc(text);
  s = s.replace(/`([^`]+)`/g, '<code>$1</code>');
  s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
  // Exponents: 10^9, A^(X−1)
  s = s.replace(/([\w)\]])\^\(([^)]{1,20})\)/g, '$1<sup>$2</sup>');
  s = s.replace(/([\w)\]])\^([−\-]?\w+)/g, '$1<sup>$2</sup>');
  return s;
}
function renderMarkdown(md) {
  const lines = String(md || '').replace(/\r/g, '').split('\n');
  let html = '', para = [], list = null, i = 0;
  const flush = () => {
    if (para.length) { html += '<p>' + inlineMd(para.join(' ')) + '</p>'; para = []; }
    if (list) { html += '<ul>' + list.map(x => '<li>' + inlineMd(x) + '</li>').join('') + '</ul>'; list = null; }
  };
  while (i < lines.length) {
    const ln = lines[i];
    if (/^```/.test(ln)) {
      flush();
      const lang = ln.slice(3).trim();
      const buf = []; i++;
      while (i < lines.length && !/^```/.test(lines[i])) buf.push(lines[i++]);
      html += lang === 'format' ? formatBox(buf) : '<pre>' + esc(buf.join('\n')) + '</pre>';
    } else if (/^\s*\$\$/.test(ln)) {
      flush();
      let buf = ln.trim().slice(2);
      while (!/\$\$\s*$/.test(buf) && i + 1 < lines.length) buf += '\n' + lines[++i];
      html += texToMathML(buf.replace(/\$\$\s*$/, ''), true);
    } else if (/^#{1,4} /.test(ln)) {
      flush();
      const level = Math.min(4, ln.match(/^#+/)[0].length + 1);
      html += `<h${level}>${inlineMd(ln.replace(/^#+ /, ''))}</h${level}>`;
    } else if (/^\s*[-*] /.test(ln)) {
      if (para.length) { const l = list; list = null; flush(); list = l; }
      (list = list || []).push(ln.replace(/^\s*[-*] /, ''));
    } else if (!ln.trim()) {
      flush();
    } else {
      if (list) flush();
      para.push(ln.trim());
    }
    i++;
  }
  flush();
  return html;
}

/* ------------------------------------------------------------------ C++ highlighting */
const KW = new Set(('alignas alignof and asm auto break case catch class const constexpr const_cast continue decltype default ' +
  'delete do dynamic_cast else enum explicit export extern false for friend goto if inline mutable namespace new noexcept ' +
  'not nullptr operator or private protected public register reinterpret_cast return sizeof static static_assert ' +
  'static_cast struct switch template this thread_local throw true try typedef typeid typename union using virtual ' +
  'volatile while xor co_await co_return co_yield concept requires').split(' '));
const TYPES = new Set(('int long short char bool double float void signed unsigned size_t string vector map set ' +
  'unordered_map unordered_set pair tuple array deque queue stack priority_queue bitset multiset multimap ll ull ld ' +
  'int64_t uint64_t int32_t uint32_t __int128 i64 u64 pii pll vi vll std cin cout cerr endl').split(' '));
const TOKEN_RE = /(\/\/[^\n]*|\/\*[\s\S]*?(?:\*\/|$))|("(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?)|(^[ \t]*#[^\n]*)|(\b(?:0[xX][\da-fA-F']+|0[bB][01']+|\d[\d']*(?:\.\d*)?(?:[eE][+-]?\d+)?)[uUlLfF]*)|([A-Za-z_]\w*)/gm;
function highlight(code) {
  let out = '', last = 0, m;
  TOKEN_RE.lastIndex = 0;
  while ((m = TOKEN_RE.exec(code))) {
    if (m.index > last) out += esc(code.slice(last, m.index));
    const t = m[0];
    let cls = null;
    if (m[1]) cls = 'com';
    else if (m[2]) cls = 'str';
    else if (m[3]) cls = 'pre';
    else if (m[4]) cls = 'num';
    else if (KW.has(t)) cls = 'kw';
    else if (TYPES.has(t)) cls = 'type';
    out += cls ? `<span class="tok-${cls}">${esc(t)}</span>` : esc(t);
    last = m.index + t.length;
    if (t.length === 0) TOKEN_RE.lastIndex++;
  }
  return out + esc(code.slice(last));
}

/* ------------------------------------------------------------------ editor */
const editor = {
  ta: null, hl: null, lines: null, lineCount: 0, saveTimer: null, filename: 'main.cpp',
  init() {
    this.ta = $('#code'); this.hl = $('#ed-hl'); this.lines = $('#ed-lines');
    const ta = this.ta;
    ta.addEventListener('input', () => { this.refresh(); this.scheduleSave(); });
    ta.addEventListener('scroll', () => this.syncScroll());
    ta.addEventListener('keydown', e => this.onKey(e));
    const ed = $('#editor');
    ed.addEventListener('dragover', e => { e.preventDefault(); ed.classList.add('dragover'); });
    ed.addEventListener('dragleave', e => { if (!ed.contains(e.relatedTarget)) ed.classList.remove('dragover'); });
    ed.addEventListener('drop', e => {
      e.preventDefault(); ed.classList.remove('dragover');
      const f = e.dataTransfer.files && e.dataTransfer.files[0];
      if (f) this.loadFile(f);
    });
    $('#file-input').addEventListener('change', e => {
      const f = e.target.files[0];
      if (f) this.loadFile(f);
      e.target.value = '';
    });
    $('#clear-btn').addEventListener('click', () => {
      if (!this.ta.value || confirm('Clear the editor? Your saved submissions are not affected.')) {
        this.set('', 'main.cpp'); this.ta.focus();
      }
    });
  },
  get value() { return this.ta.value; },
  set(text, filename) {
    this.ta.value = text;
    if (filename) this.setFilename(filename);
    this.refresh(); this.save(); this.ta.scrollTop = 0;
  },
  setFilename(name) { this.filename = name; $('#fname').textContent = name; },
  refresh() {
    const v = this.ta.value;
    this.hl.innerHTML = highlight(v) + (v.endsWith('\n') || !v ? ' ' : '');
    const n = (v.match(/\n/g) || []).length + 1;
    if (n !== this.lineCount) {
      this.lineCount = n;
      let s = '';
      for (let i = 1; i <= n; i++) s += i + '\n';
      this.lines.textContent = s;
    }
    this.syncScroll();
  },
  syncScroll() {
    this.hl.parentElement.scrollTop = this.ta.scrollTop;
    this.hl.parentElement.scrollLeft = this.ta.scrollLeft;
    this.lines.scrollTop = this.ta.scrollTop;
  },
  key() { return state.current ? 'draft.' + state.current.slug : null; },
  scheduleSave() {
    $('#draft-state').textContent = 'editing…';
    clearTimeout(this.saveTimer);
    this.saveTimer = setTimeout(() => this.save(), 400);
  },
  save() {
    const k = this.key();
    if (!k) return;
    store.set(k, { source: this.ta.value, filename: this.filename, saved: Date.now() });
    $('#draft-state').textContent = this.ta.value ? 'draft saved' : '';
  },
  loadDraft() {
    const d = store.get(this.key(), null);
    this.ta.value = d ? d.source : '';
    this.setFilename(d && d.filename ? d.filename : 'main.cpp');
    this.lineCount = 0;
    this.refresh();
    this.ta.scrollTop = 0;
    $('#draft-state').textContent = d && d.source ? 'draft restored' : '';
  },
  loadFile(f) {
    if (f.size > 512 * 1024) { toast('File is larger than 512 KB'); return; }
    if (!/\.(cpp|cc|cxx|c\+\+|h|hpp|txt)$/i.test(f.name)) { toast('Expected a .cpp file'); return; }
    const r = new FileReader();
    r.onload = () => { this.set(String(r.result).replace(/\r\n/g, '\n'), f.name); toast('Loaded ' + f.name); };
    r.readAsText(f);
  },
  insert(text) {
    this.ta.focus();
    if (!document.execCommand('insertText', false, text)) {
      this.ta.setRangeText(text, this.ta.selectionStart, this.ta.selectionEnd, 'end');
      this.ta.dispatchEvent(new Event('input'));
    }
  },
  onKey(e) {
    const ta = this.ta, mod = e.metaKey || e.ctrlKey;
    if (mod && e.key === 'Enter') { e.preventDefault(); doSubmit(); return; }
    if (mod && e.key === "'") { e.preventDefault(); doSamples(); return; }
    if (mod && e.key === 's') { e.preventDefault(); this.save(); toast('Draft saved'); return; }
    if (e.key === 'Tab' && !mod && !e.altKey) {
      e.preventDefault();
      const { selectionStart: a, selectionEnd: b, value: v } = ta;
      if (a !== b && v.slice(a, b).includes('\n') || e.shiftKey) {
        const start = v.lastIndexOf('\n', a - 1) + 1;
        const end = b > a && v[b - 1] === '\n' ? b - 1 : b;
        const block = v.slice(start, end);
        const out = e.shiftKey ? block.replace(/^( {1,4}|\t)/gm, '') : block.replace(/^/gm, '    ');
        ta.setSelectionRange(start, end);
        this.insert(out);
        ta.setSelectionRange(start, start + out.length);
      } else {
        this.insert('    ');
      }
      return;
    }
    if (e.key === 'Enter' && !mod && !e.shiftKey && !e.altKey) {
      const { selectionStart: a, value: v } = ta;
      const lineStart = v.lastIndexOf('\n', a - 1) + 1;
      const line = v.slice(lineStart, a);
      let indent = line.match(/^[ \t]*/)[0];
      const prev = line.trimEnd();
      const next = v.slice(a, a + 1);
      if (/[{(\[]$/.test(prev)) {
        e.preventDefault();
        if ((prev.endsWith('{') && next === '}') || (prev.endsWith('(') && next === ')') || (prev.endsWith('[') && next === ']')) {
          this.insert('\n' + indent + '    ' + '\n' + indent);
          const pos = ta.selectionStart - 1 - indent.length;
          ta.setSelectionRange(pos, pos);
        } else {
          this.insert('\n' + indent + '    ');
        }
        return;
      }
      e.preventDefault();
      this.insert('\n' + indent);
      return;
    }
    if (e.key === '}' && !mod) {
      const { selectionStart: a, selectionEnd: b, value: v } = ta;
      const lineStart = v.lastIndexOf('\n', a - 1) + 1;
      const before = v.slice(lineStart, a);
      if (a === b && /^ {4,}$/.test(before)) {
        e.preventDefault();
        ta.setSelectionRange(a - 4, a);
        this.insert('}');
      }
    }
  },
};

/* ------------------------------------------------------------------ problems & sidebar */
async function loadProblems() {
  state.problems = await api('/api/problems');
  renderSidebar(); renderHome(); updateProgress(); fillHistoryFilter();
}
function statusDot(st) {
  if (st && st.solved) return '<span class="status-dot solved" title="Accepted">✓</span>';
  if (st && st.attempts) return `<span class="status-dot tried" title="${st.attempts} attempt(s), not accepted">•</span>`;
  return '<span class="status-dot none" title="Not attempted"></span>';
}
function renderSidebar() {
  const q = $('#filter').value.trim().toLowerCase();
  const cur = state.current && state.current.index;
  $('#plist').innerHTML = state.problems
    .filter(p => !q || (p.index + ' ' + p.title + ' ' + p.id).toLowerCase().includes(q))
    .map(p => `<li><a href="#/p/${p.index}" class="${p.index === cur ? 'active' : ''}" title="${esc(p.id)}">
        <span class="num">${String(p.index).padStart(2, '0')}</span><span class="t">${esc(p.title)}</span>${statusDot(p.status)}</a></li>`)
    .join('');
}
function updateProgress() {
  const total = state.problems.length;
  const solved = state.problems.filter(p => p.status && p.status.solved).length;
  $('#progress-fill').style.width = total ? (100 * solved / total) + '%' : '0';
  $('#progress-text').textContent = `${solved} / ${total} solved`;
  $('#ring-fg').style.strokeDasharray = `${total ? 100 * solved / total : 0} 100`;
  $('#ring-label').textContent = `${solved}/${total}`;
}
function renderHome() {
  $('#home-grid').innerHTML = state.problems.map(p => {
    const st = p.status || {};
    const tag = st.solved ? pill('AC') : st.attempts ? `<span class="badge">${st.attempts} tries</span>` : '';
    return `<a class="card ${st.solved ? 'solved' : ''}" href="#/p/${p.index}">
      <div class="card-top"><span class="num">${String(p.index).padStart(2, '0')} · ${esc(p.id)}</span>${tag}</div>
      <h3>${esc(p.title)}</h3>
      <div class="meta">
        <span class="badge">${p.time_ms} ms</span><span class="badge">${p.memory_mb} MB</span>
        ${p.cf_rating ? `<span class="badge">CF ${p.cf_rating}</span>` : ''}
        ${p.checker === 'special' ? '<span class="badge accent">any valid answer</span>' : ''}
      </div></a>`;
  }).join('');
}
async function refreshStatus() {
  try {
    const list = await api('/api/problems');
    state.problems = list;
    renderSidebar(); renderHome(); updateProgress();
  } catch (e) { /* ignore */ }
}

/* ------------------------------------------------------------------ problem view */
async function openProblem(index) {
  let p;
  try { p = await api('/api/problems/' + index); } catch (e) { toast(e.message); location.hash = '#/'; return; }
  if (state.current && state.current.slug !== p.slug) editor.save();
  state.current = p;
  showView('problem');
  renderSidebar();
  $('#st-kicker').textContent = `${String(p.index).padStart(2, '0')} · ${p.id}`;
  $('#st-title').textContent = p.title;
  document.title = `${String(p.index).padStart(2, '0')} · ${p.title} — FlightJudge`;
  $('#st-badges').innerHTML = [
    `<span class="badge">⏱ ${p.time_ms} ms</span>`,
    `<span class="badge">▦ ${p.memory_mb} MB</span>`,
    p.cf_rating ? `<span class="badge">CF ${p.cf_rating}</span>` : '',
    p.checker === 'special' ? '<span class="badge accent" title="Checked by the task\'s checker.py">Any valid answer accepted</span>' : '<span class="badge">Exact tokens</span>',
    `<span class="badge" title="${esc(Object.entries(p.test_counts).map(([k, v]) => v + ' × ' + k).join('\n'))}">${p.total_tests} tests</span>`,
    p.url ? `<a class="badge" href="${esc(p.url)}" target="_blank" rel="noopener noreferrer" title="Original statement (needs internet)">original ↗</a>` : '',
  ].join('');
  renderStatement();
  $('#st-samples').innerHTML = p.samples.map((s, i) => `
    <div class="sample">
      <div class="sample-head"><span>Example ${i + 1}</span></div>
      <div class="sample-cols">
        <div class="sample-col"><div class="label-row"><span class="label">Input</span><button class="link small" data-copy="in" data-i="${i}">Copy</button></div><pre>${esc(s.input)}</pre></div>
        <div class="sample-col"><div class="label-row"><span class="label">Output</span><button class="link small" data-copy="out" data-i="${i}">Copy</button></div><pre>${esc(s.output)}</pre></div>
      </div>
    </div>`).join('');
  $('#statement-pane').scrollTop = 0;
  editor.loadDraft();
  const jid = state.jobs[p.slug];
  if (jid) { setBusy(true); pollJob(jid, p.slug); }
  else {
    setBusy(false);
    const last = state.results[p.slug];
    if (last) renderJob(last); else $('#tab-result').innerHTML = '<div class="empty muted">Submit to judge your code. Results and history are saved locally.</div>';
  }
  $('#custom-out').textContent = ''; $('#custom-meta').textContent = '';
  loadSubs();
}
function renderStatement() {
  const p = state.current;
  if (!p) return;
  const style = p.formatted ? store.get('stStyle', 'formatted') : 'original';
  $$('#st-toggle button').forEach(b => b.classList.toggle('active', b.dataset.style === style));
  $('#st-toggle').hidden = !p.formatted;
  const text = (style === 'original' && p.statement_original) || p.statement || '';
  try {
    $('#st-body').innerHTML = renderMarkdown(text);
  } catch (e) {
    // Never lose the statement over a rendering problem: fall back to plain text.
    $('#st-body').innerHTML = '<pre style="white-space:pre-wrap">' + esc(text) + '</pre>';
    console.error(e);
  }
}
function setBusy(busy) {
  ['#submit-btn', '#samples-btn', '#custom-run'].forEach(s => { $(s).disabled = busy; });
  $('#submit-btn').innerHTML = busy ? '<span class="spinner"></span> Judging…' : 'Submit';
}
function selectTab(name) {
  $$('.tab').forEach(t => t.classList.toggle('active', t.dataset.tab === name));
  ['result', 'custom', 'subs'].forEach(n => { $('#tab-' + n).hidden = n !== name; });
}

async function startJob(kind) {
  const p = state.current;
  if (!p) return;
  const source = editor.value;
  if (!source.trim()) { toast('The editor is empty'); editor.ta.focus(); return; }
  if (state.jobs[p.slug]) { toast('Already judging this problem'); return; }
  editor.save();
  const body = { problem: p.index, source };
  let path = '/api/submit';
  if (kind === 'submit') {
    body.mode = $('#mode').value; body.filename = editor.filename; body.stop_on_failure = $('#stop-first').checked;
  } else if (kind === 'samples') {
    path = '/api/samples';
  } else {
    path = '/api/run'; body.stdin = $('#custom-in').value;
  }
  try {
    const { job } = await api(path, body);
    state.jobs[p.slug] = job;
    if (kind === 'custom') { selectTab('custom'); $('#custom-out').textContent = ''; $('#custom-meta').innerHTML = '<span class="spinner"></span>'; }
    else selectTab('result');
    setBusy(true);
    pollJob(job, p.slug);
  } catch (e) { toast(e.message); }
}
const doSubmit = () => startJob('submit');
const doSamples = () => startJob('samples');

async function pollJob(jid, slug) {
  let job;
  try { job = await api('/api/jobs/' + jid); } catch (e) { delete state.jobs[slug]; if (state.current && state.current.slug === slug) setBusy(false); toast(e.message); return; }
  const visible = state.current && state.current.slug === slug;
  if (visible) {
    if (job.kind === 'custom') renderCustom(job); else renderJob(job);
  }
  if (job.state === 'done' || job.state === 'error') {
    delete state.jobs[slug];
    if (job.kind !== 'custom') state.results[slug] = job;
    if (visible) setBusy(false);
    if (job.kind === 'submit') {
      refreshStatus();
      if (visible) loadSubs();
      const v = job.result && job.result.verdict;
      if (v === 'AC') toast('Accepted! 🎉');
    }
    return;
  }
  setTimeout(() => pollJob(jid, slug), job.state === 'queued' ? 400 : 200);
}

function testCellsHtml(tests, results, firstFail) {
  const byName = {};
  (results || []).forEach(r => { byName[r.name] = r; });
  const groups = [];
  tests.forEach(t => {
    let g = groups.find(x => x.label === t.label);
    if (!g) groups.push(g = { label: t.label, items: [] });
    g.items.push(t);
  });
  return groups.map(g => {
    const done = g.items.filter(t => byName[t.name]);
    const ok = done.filter(t => byName[t.name].verdict === 'AC').length;
    return `<div class="tgroup"><div class="tgroup-title">${esc(g.label)} · ${ok}/${g.items.length}</div><div class="tcells">` +
      g.items.map(t => {
        const r = byName[t.name];
        const tip = r ? `${t.name} — ${r.verdict}${r.verdict !== 'SKIP' && r.verdict !== 'CANCELLED' ? ` · ${r.wall_ms} ms · ${fmtMem(r.mem_kb)}` : ''}${r.detail ? ' · ' + r.detail : ''}` : t.name + ' — pending';
        const label = r && r.verdict !== 'AC' && r.verdict !== 'SKIP' && r.verdict !== 'CANCELLED' ? r.verdict[0] : '';
        return `<span class="tcell ${r ? 'v-' + r.verdict : ''} ${firstFail === t.name ? 'first-fail' : ''}" title="${esc(tip)}">${label}</span>`;
      }).join('') + '</div></div>';
  }).join('');
}

function renderJob(job) {
  const p = state.current;
  const box = $('#tab-result');
  const res = job.result;
  let testsList = p.tests;
  if (job.kind === 'samples') testsList = p.tests.filter(t => t.label === 'Official samples');
  else if (job.mode === 'original') testsList = p.tests.filter(t => t.origin === 'official');
  if (job.state === 'queued' || job.state === 'running') {
    const pct = job.total ? Math.round(100 * job.done / job.total) : 0;
    const phase = job.state === 'queued' ? `Queued${job.ahead ? ` (${job.ahead} ahead)` : ''}…`
      : job.phase === 'compiling' ? 'Compiling…' : `Running tests · ${job.done}/${job.total}`;
    box.innerHTML = `<div class="verdict-head"><span class="spinner"></span><span class="verdict-big">${phase}</span>
      <button class="btn small ghost" id="cancel-btn">Cancel</button></div>
      <div class="runbar"><div style="width:${pct}%"></div></div>${testCellsHtml(testsList, job.tests)}`;
    $('#cancel-btn').onclick = () => api(`/api/jobs/${job.id}/cancel`, {}).catch(e => toast(e.message));
    return;
  }
  if (!res) return;
  if (res.error) { box.innerHTML = `<div class="verdict-head">${pill('IE')}<span class="verdict-big">Internal error</span></div><pre class="compile-log">${esc(res.error)}</pre>`; return; }
  const v = res.verdict;
  const maxMs = Math.max(0, ...res.tests.map(t => t.wall_ms));
  const maxKb = Math.max(0, ...res.tests.map(t => t.mem_kb));
  const kindLabel = job.kind === 'samples' ? 'Samples only — not saved' : (job.submission_id ? `Submission #${job.submission_id}` : '');
  let html = `<div class="verdict-head"><span class="verdict-big v-${esc(v)}" style="color:var(--${v === 'AC' ? 'ac' : v === 'WA' ? 'wa' : v === 'CE' ? 'ce' : v === 'RE' ? 're' : 'tle'})">${esc(VERDICT[v] || v)}</span>
    <span class="muted small">${esc(kindLabel)}</span></div>`;
  if (v === 'CE') {
    html += `<pre class="compile-log">${esc(res.compile_log || '')}</pre>`;
    box.innerHTML = html; return;
  }
  html += `<div class="stats"><span><b>${res.passed}/${res.total}</b> passed</span><span>max <b>${maxMs} ms</b> / ${p.time_ms} ms</span>
    <span>peak <b>${fmtMem(maxKb)}</b></span><span>compile ${res.compile_seconds.toFixed(1)} s</span></div>
    <div class="runbar"><div style="width:100%;background:var(--${v === 'AC' ? 'ac' : 'wa'})"></div></div>`;
  html += testCellsHtml(testsList, res.tests, res.failed_test);
  if (res.failed_test) {
    const ft = res.tests.find(t => t.name === res.failed_test) || {};
    html += `<div class="fail-line"><span>First failure: <code>${esc(res.failed_test)}</code> — ${pill(ft.verdict)} ${esc(ft.detail || '')}</span>`;
    if (job.kind === 'submit' && job.submission_id) html += `<button class="btn small" data-reveal="${job.submission_id}">Reveal failed test</button>`;
    html += '</div><div id="reveal-slot"></div>';
  }
  if (job.kind === 'samples' && res.failure && res.failed_test) {
    const idx = parseInt(res.failed_test.split('_').pop(), 10) - 1;
    const s = (res.samples || [])[idx];
    if (s) html += revealHtml({ test: res.failed_test, group: 'Official samples', verdict: ft2(res), checker: p.checker,
      input: { text: s.input, bytes: s.input.length, truncated: false }, expected: { text: s.output, bytes: s.output.length, truncated: false },
      output: res.failure.output, stderr: res.failure.stderr, diff: res.failure.diff, limit_bytes: 4096 }, true);
  }
  if (res.compile_log && res.compile_log.trim()) {
    html += `<details style="margin-top:10px"><summary class="muted small">Compiler messages</summary><pre class="compile-log">${esc(res.compile_log)}</pre></details>`;
  }
  box.innerHTML = html;
  const prev = job.submission_id && state.reveals[job.submission_id];
  if (prev && $('#reveal-slot')) { $('#reveal-slot').innerHTML = revealHtml(prev); }
}
function ft2(res) { const t = res.tests.find(x => x.name === res.failed_test); return t ? t.verdict : res.verdict; }

function previewBox(label, pv, extra) {
  if (!pv) return '';
  const note = pv.truncated ? `<span class="muted small">first ${fmtBytes(pv.text.length)} of ${fmtBytes(pv.bytes)}</span>` : `<span class="muted small">${fmtBytes(pv.bytes)}</span>`;
  return `<div><div class="label-row"><span class="label">${esc(label)}</span><span>${note} <button class="link small" data-copytext>Copy</button></span></div>
    <pre class="mono-box">${esc(pv.text)}${pv.truncated ? '\n…' : ''}</pre>${extra || ''}</div>`;
}
function revealHtml(r, isSample) {
  let diff = '';
  if (r.diff) {
    const d = r.diff;
    diff = `<div class="reveal-diff">First difference at token <b>#${d.token}</b>
      ${d.expected_line ? `(expected line ${d.expected_line}${d.got_line ? `, your line ${d.got_line}` : ''})` : ''}:
      expected <code>${esc(d.expected === null ? '(end of output)' : d.expected)}</code>, got <code>${esc(d.got === null ? '(end of output)' : d.got)}</code>.
      ${d.expected_tokens !== d.got_tokens ? `Token count: expected ${d.expected_tokens}, yours ${d.got_tokens}.` : ''}</div>`;
  } else if (r.verdict === 'WA' && r.checker === 'special') {
    diff = '<div class="reveal-diff">The checker rejected your output. The reference shown is only one valid answer.</div>';
  }
  const expLabel = r.checker === 'special' ? 'Reference (one valid answer)' : 'Expected output';
  const outLabel = r.verdict === 'TLE' ? 'Your output (before the time limit)' : 'Your output';
  return `<div class="reveal"><div class="reveal-head"><span><b>${esc(r.test)}</b> · ${esc(r.group)} · ${pill(r.verdict)}</span>
      <span class="muted small">${isSample ? 'Public sample' : `Previews are limited to ${fmtBytes(r.limit_bytes)} per field`}</span></div>
    <div class="reveal-body">${diff}
      ${previewBox('Input', r.input)}
      <div class="reveal-cols">${previewBox(expLabel, r.expected)}${previewBox(outLabel, r.output)}</div>
      ${r.stderr && r.stderr.text ? previewBox('Your stderr', r.stderr) : ''}
    </div></div>`;
}
async function doReveal(subId, slot) {
  try {
    const r = state.reveals[subId] || await api(`/api/submissions/${subId}/reveal`, {});
    state.reveals[subId] = r;
    slot.innerHTML = revealHtml(r);
  } catch (e) { toast(e.message); }
}

function renderCustom(job) {
  if (job.state !== 'done' && job.state !== 'error') { $('#custom-meta').innerHTML = '<span class="spinner"></span> running…'; return; }
  const r = job.result || {};
  if (r.error) { $('#custom-out').textContent = r.error; $('#custom-meta').textContent = 'internal error'; return; }
  if (r.verdict === 'CE') { $('#custom-out').textContent = r.compile_log; $('#custom-meta').innerHTML = pill('CE'); return; }
  let text = r.stdout ? r.stdout.text : '';
  if (r.stdout && r.stdout.truncated) text += `\n… (${fmtBytes(r.stdout.bytes)} total, showing the first 64 KB)`;
  if (r.stderr && r.stderr.text) text += `\n\n── stderr ──\n${r.stderr.text}`;
  $('#custom-out').textContent = text;
  const status = r.verdict === 'OK' ? pill('OK') : pill(r.verdict);
  const extra = r.verdict === 'RE' ? (r.signal ? ' signal ' + r.signal : ' exit ' + r.exit_code) : '';
  $('#custom-meta').innerHTML = `${status}${esc(extra)} · ${r.wall_ms} ms · ${fmtMem(r.mem_kb)}`;
}

/* ------------------------------------------------------------------ submissions */
function subsTable(list, showProblem) {
  if (!list.length) return '<div class="empty muted">No submissions yet.</div>';
  const pmap = Object.fromEntries(state.problems.map(p => [p.slug, p]));
  return `<table class="subs"><thead><tr><th>#</th><th>When</th>${showProblem ? '<th>Problem</th>' : ''}<th>Verdict</th><th>Tests</th><th>Time</th><th>Memory</th><th>Set</th><th>File</th></tr></thead><tbody>` +
    list.map(s => {
      const p = pmap[s.problem];
      return `<tr data-sub="${s.id}"><td class="num">${s.id}</td><td title="${esc(new Date(s.created * 1000).toLocaleString())}">${ago(s.created)}</td>
      ${showProblem ? `<td>${p ? String(p.index).padStart(2, '0') + ' · ' + esc(p.title) : esc(s.problem)}</td>` : ''}
      <td>${pill(s.verdict)}</td><td class="num">${s.passed}/${s.total}</td><td class="num">${s.verdict === 'CE' ? '—' : s.max_ms + ' ms'}</td>
      <td class="num">${s.verdict === 'CE' ? '—' : fmtMem(s.max_kb)}</td><td class="muted">${s.mode === 'full' ? 'full' : 'original'}</td>
      <td class="muted">${esc(s.filename || '')}${s.via === 'cli' ? ' <span class="badge">CLI</span>' : ''}</td></tr>`;
    }).join('') + '</tbody></table>';
}
async function loadSubs() {
  const p = state.current;
  if (!p) return;
  try {
    const list = await api('/api/submissions?problem=' + p.index);
    if (state.current !== p) return;
    $('#subs-count').textContent = list.length ? `(${list.length})` : '';
    $('#tab-subs').innerHTML = subsTable(list, false);
  } catch (e) { $('#tab-subs').textContent = e.message; }
}
async function openSubmission(id) {
  let s;
  try { s = await api('/api/submissions/' + id); } catch (e) { toast(e.message); return; }
  const p = state.problems.find(x => x.slug === s.problem);
  $('#modal-title').textContent = `Submission #${s.id} · ${p ? String(p.index).padStart(2, '0') + ' ' + p.title : s.problem}`;
  const maxMs = Math.max(0, ...s.tests.map(t => t.wall_ms));
  let html = `<div class="verdict-head">${pill(s.verdict)}<span class="verdict-big">${esc(VERDICT[s.verdict] || s.verdict)}</span>
    <span class="muted small">${esc(new Date(s.created * 1000).toLocaleString())} · ${s.mode === 'full' ? 'full test set' : 'original tests only'}${s.filename ? ' · ' + esc(s.filename) : ''}</span></div>`;
  if (s.verdict !== 'CE') {
    html += `<div class="stats"><span><b>${s.passed}/${s.total}</b> passed</span><span>max <b>${maxMs} ms</b></span><span>peak <b>${fmtMem(s.max_kb)}</b></span></div>`;
    const tests = s.tests.map(t => ({ name: t.name, label: labelFor(t) }));
    html += `<div style="margin-top:10px">${testCellsHtml(tests, s.tests, s.failed_test)}</div>`;
  } else {
    html += `<pre class="compile-log">${esc(s.compile_log || '')}</pre>`;
  }
  html += `<div class="modal-actions">
    ${p ? `<button class="btn small" id="m-load">Load into editor</button>` : ''}
    <button class="btn small ghost" id="m-copy">Copy source</button>
    ${s.failed_test && s.verdict !== 'CE' ? `<button class="btn small" data-reveal="${s.id}">Reveal failed test (${esc(s.failed_test)})</button>` : ''}
  </div><div id="m-reveal"></div>
  <div class="label-row" style="margin-top:6px"><span class="label">Source</span></div>
  <pre class="mono-box src-view">${highlight(s.source)}</pre>`;
  $('#modal-body').innerHTML = html;
  $('#modal').hidden = false;
  if (state.reveals[s.id]) $('#m-reveal').innerHTML = revealHtml(state.reveals[s.id]);
  const load = $('#m-load');
  if (load) load.onclick = () => {
    closeModal();
    const go = () => { editor.set(s.source, s.filename || 'main.cpp'); toast('Loaded submission #' + s.id); };
    if (!state.current || state.current.slug !== s.problem) { location.hash = '#/p/' + p.index; setTimeout(go, 250); } else go();
  };
  $('#m-copy').onclick = () => copyText(s.source);
}
function labelFor(t) {
  const map = { '01_sample': 'Official samples', '02_small': 'Small (oracle-checked)', '03_extra': 'Extra (reference)',
    '04_gen': 'Generated: tiny (oracle-checked)', '05_gen': 'Generated: edge cases', '06_gen': 'Generated: stress' };
  return map[t.group] || t.group;
}
function closeModal() { $('#modal').hidden = true; }

async function loadHistory() {
  const f = $('#hist-filter').value;
  try {
    const list = await api('/api/submissions?limit=500' + (f ? '&problem=' + f : ''));
    $('#hist-table').innerHTML = subsTable(list, true);
  } catch (e) { $('#hist-table').textContent = e.message; }
}
function fillHistoryFilter() {
  $('#hist-filter').innerHTML = '<option value="">All problems</option>' +
    state.problems.map(p => `<option value="${p.index}">${String(p.index).padStart(2, '0')} · ${esc(p.title)}</option>`).join('');
}

/* ------------------------------------------------------------------ routing & chrome */
function showView(name) {
  ['home', 'problem', 'history'].forEach(v => { $('#view-' + v).hidden = v !== name; });
  $$('.nav a').forEach(a => a.classList.toggle('active', a.dataset.nav === name));
  $('#main').classList.toggle('no-scroll', name === 'problem');
}
function route() {
  const h = location.hash || '#/';
  let m;
  if ((m = h.match(/^#\/p\/(\d+)/))) { openProblem(parseInt(m[1], 10)); return; }
  if (state.current) editor.save();
  state.current = null;
  renderSidebar();
  if (h.startsWith('#/history')) { showView('history'); document.title = 'History — FlightJudge'; loadHistory(); return; }
  showView('home'); document.title = 'FlightJudge'; refreshStatus();
}
function initSplitter() {
  const pane = $('#statement-pane'), split = $('#split'), g = $('#splitter');
  const saved = store.get('split', null);
  if (saved) pane.style.width = saved + '%';
  g.addEventListener('pointerdown', e => {
    g.setPointerCapture(e.pointerId); g.classList.add('dragging');
    const move = ev => {
      const r = split.getBoundingClientRect();
      const pct = Math.min(70, Math.max(22, 100 * (ev.clientX - r.left) / r.width));
      pane.style.width = pct + '%';
    };
    const up = () => {
      g.classList.remove('dragging');
      g.removeEventListener('pointermove', move); g.removeEventListener('pointerup', up);
      store.set('split', parseFloat(pane.style.width));
    };
    g.addEventListener('pointermove', move); g.addEventListener('pointerup', up);
  });
}
function initHSplit() {
  const ed = $('#editor'), g = $('#hsplit'), ws = $('.workspace');
  const apply = px => { ed.style.flex = `0 0 ${px}px`; };
  const saved = store.get('edHeight', null);
  if (saved) apply(saved);
  g.addEventListener('pointerdown', e => {
    g.setPointerCapture(e.pointerId); g.classList.add('dragging');
    const top = ed.getBoundingClientRect().top, max = ws.getBoundingClientRect().bottom - top - 200;
    const move = ev => apply(Math.max(120, Math.min(max, ev.clientY - top)));
    const up = () => {
      g.classList.remove('dragging');
      g.removeEventListener('pointermove', move); g.removeEventListener('pointerup', up);
      store.set('edHeight', parseFloat(ed.style.flexBasis));
    };
    g.addEventListener('pointermove', move); g.addEventListener('pointerup', up);
  });
}
function toggleTheme() {
  const t = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', t);
  try { localStorage.setItem('fj.theme', t); } catch (e) { /* ignore */ }
}

function init() {
  editor.init();
  initSplitter();
  initHSplit();
  $('#mode').value = store.get('mode', 'full');
  $('#stop-first').checked = store.get('stopFirst', false);
  $('#mode').addEventListener('change', e => store.set('mode', e.target.value));
  $('#stop-first').addEventListener('change', e => store.set('stopFirst', e.target.checked));
  $('#submit-btn').addEventListener('click', doSubmit);
  $('#samples-btn').addEventListener('click', doSamples);
  $('#custom-btn').addEventListener('click', () => {
    selectTab('custom');
    if (!$('#custom-in').value && state.current && state.current.samples[0]) $('#custom-in').value = state.current.samples[0].input;
    $('#custom-in').focus();
  });
  $('#custom-run').addEventListener('click', () => startJob('custom'));
  $('#custom-fill').addEventListener('click', () => { if (state.current && state.current.samples[0]) $('#custom-in').value = state.current.samples[0].input; });
  $$('.tab').forEach(t => t.addEventListener('click', () => selectTab(t.dataset.tab)));
  $('#filter').addEventListener('input', renderSidebar);
  $('#theme-btn').addEventListener('click', toggleTheme);
  $$('#st-toggle button').forEach(b => b.addEventListener('click', () => { store.set('stStyle', b.dataset.style); renderStatement(); }));
  $('#hist-filter').addEventListener('change', loadHistory);
  $('#modal-close').addEventListener('click', closeModal);
  $('#modal').addEventListener('click', e => { if (e.target.id === 'modal') closeModal(); });
  document.addEventListener('click', e => {
    const c = e.target.closest('[data-copy]');
    if (c && state.current) { const s = state.current.samples[+c.dataset.i]; copyText(c.dataset.copy === 'in' ? s.input : s.output); return; }
    const ct = e.target.closest('[data-copytext]');
    if (ct) { const pre = ct.closest('div').parentElement.querySelector('pre'); if (pre) copyText(pre.textContent.replace(/\n…$/, '')); return; }
    const rv = e.target.closest('[data-reveal]');
    if (rv) {
      const slot = rv.closest('.modal-body') ? $('#m-reveal') : $('#reveal-slot');
      rv.disabled = true; doReveal(+rv.dataset.reveal, slot); return;
    }
    const row = e.target.closest('tr[data-sub]');
    if (row) openSubmission(+row.dataset.sub);
  });
  document.addEventListener('keydown', e => {
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName);
    if (e.key === 'Escape' && !$('#modal').hidden) { closeModal(); return; }
    if (typing || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === '/') { e.preventDefault(); $('#filter').focus(); }
    else if (e.key === 't') toggleTheme();
    else if ((e.key === ']' || e.key === '[') && state.current) {
      const n = state.current.index + (e.key === ']' ? 1 : -1);
      if (n >= 1 && n <= state.problems.length) location.hash = '#/p/' + n;
    }
  });
  window.addEventListener('beforeunload', () => editor.save());
  window.addEventListener('hashchange', route);
  loadProblems().then(route).catch(e => {
    document.body.innerHTML = `<div style="padding:40px;font:15px system-ui">Could not reach the local FlightJudge server: ${esc(e.message)}.<br>Start it with <code>./start.sh</code>.</div>`;
  });
}
init();

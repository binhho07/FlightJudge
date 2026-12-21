/* Tiny TeX-subset -> MathML converter for statements. Browsers render MathML natively
   (Safari, Chrome 109+, Firefox), so no fonts or libraries need to be downloaded.
   Unknown commands render as <merror> so mistakes are visible. */
'use strict';
(function (global) {
  const escText = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const mo = (c, attrs) => `<mo${attrs ? ' ' + attrs : ''}>${escText(c)}</mo>`;
  const mi = (c, normal) => `<mi${normal && c.length === 1 ? ' mathvariant="normal"' : ''}>${escText(c)}</mi>`;
  const space = w => `<mspace width="${w}"></mspace>`;

  const SYMBOLS = {
    le: '≤', leq: '≤', ge: '≥', geq: '≥', ne: '≠', neq: '≠', lt: '<', gt: '>', cdot: '⋅', times: '×', div: '÷',
    pm: '±', mp: '∓', oplus: '⊕', otimes: '⊗', equiv: '≡', approx: '≈', sim: '∼', to: '→', rightarrow: '→',
    leftarrow: '←', Rightarrow: '⇒', iff: '⇔', mid: '∣', in: '∈', notin: '∉', subseteq: '⊆', subset: '⊂',
    cup: '∪', cap: '∩', setminus: '∖', land: '∧', lor: '∨', lnot: '¬', neg: '¬', forall: '∀', exists: '∃',
    infty: '∞', emptyset: '∅', ldots: '…', dots: '…', cdots: '⋯', vdots: '⋮', ddots: '⋱', lfloor: '⌊',
    rfloor: '⌋', lceil: '⌈', rceil: '⌉', langle: '⟨', rangle: '⟩', vert: '|', lvert: '|', rvert: '|', '|': '‖',
    '{': '{', '}': '}', '#': '#', '%': '%', '&': '&', _: '_', prime: '′', circ: '∘', star: '⋆', ast: '∗',
    colon: ':', bullet: '∙',
  };
  const LETTERS = { ell: 'ℓ', hbar: 'ℏ', imath: 'ı', jmath: 'ȷ', aleph: 'ℵ'
  };
  const GREEK = {
    alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ', epsilon: 'ϵ', varepsilon: 'ε', zeta: 'ζ', eta: 'η', theta: 'θ',
    iota: 'ι', kappa: 'κ', lambda: 'λ', mu: 'μ', nu: 'ν', xi: 'ξ', pi: 'π', rho: 'ρ', sigma: 'σ', tau: 'τ',
    upsilon: 'υ', phi: 'ϕ', varphi: 'φ', chi: 'χ', psi: 'ψ', omega: 'ω', Gamma: 'Γ', Delta: 'Δ', Theta: 'Θ',
    Lambda: 'Λ', Xi: 'Ξ', Pi: 'Π', Sigma: 'Σ', Phi: 'Φ', Psi: 'Ψ', Omega: 'Ω',
  };
  const BIGOPS = { sum: '∑', prod: '∏', bigcup: '⋃', bigcap: '⋂', bigoplus: '⨁' };
  const FUNCS = new Set(['gcd', 'lcm', 'min', 'max', 'log', 'ln', 'exp', 'deg', 'det', 'sin', 'cos', 'tan', 'lim', 'sup', 'inf', 'mod']);
  const LIMIT_FUNCS = new Set(['min', 'max', 'lim', 'sup', 'inf', 'gcd']);
  const SPACES = { ',': '0.167em', ':': '0.222em', ';': '0.278em', ' ': '0.25em', quad: '1em', qquad: '2em', '!': '0em' };
  const BIG = { bigl: '1.2em', bigr: '1.2em', big: '1.2em', Bigl: '1.6em', Bigr: '1.6em', Big: '1.6em' };
  const OPS = { '-': '−', '*': '∗', "'": '′' };

  function convert(tex, display) {
    let i = 0;
    const n = tex.length;
    const errors = [];

    const skipWs = () => { while (i < n && /\s/.test(tex[i])) i++; };
    function readCommand() { // at '\'
      i++;
      if (i >= n) return '';
      if (/[A-Za-z]/.test(tex[i])) {
        const s = i;
        while (i < n && /[A-Za-z]/.test(tex[i])) i++;
        return tex.slice(s, i);
      }
      return tex[i++];
    }
    function readRawGroup() { // returns raw text inside {...}
      skipWs();
      if (tex[i] !== '{') { const c = tex[i] || ''; i++; return c; }
      let depth = 0; const s = i + 1;
      for (; i < n; i++) {
        if (tex[i] === '\\') { i++; continue; }
        if (tex[i] === '{') depth++;
        else if (tex[i] === '}' && --depth === 0) { i++; return tex.slice(s, i - 1); }
      }
      errors.push('unbalanced {');
      return tex.slice(s);
    }
    function parseArg() { // a group or a single atom, without scripts
      skipWs();
      if (tex[i] === '{') { i++; const inner = parseSeq('}'); i++; return `<mrow>${inner}</mrow>`; }
      const a = parseAtom();
      return a ? a.html : '<mrow></mrow>';
    }
    function delimiter() {
      skipWs();
      if (tex[i] === '\\') {
        const c = readCommand();
        if (c === '{' || c === '}') return c;
        if (SYMBOLS[c]) return SYMBOLS[c];
        if (c === '.') return '';
        errors.push('\\' + c); return '?';
      }
      const c = tex[i++];
      return c === '.' ? '' : c;
    }

    // Returns {html, big} or null at a group end.
    function parseAtom() {
      skipWs();
      if (i >= n) return null;
      const c = tex[i];
      if (c === '}' || c === '&') return null;
      if (c === '{') { i++; const inner = parseSeq('}'); i++; return { html: `<mrow>${inner}</mrow>` }; }
      if (/[0-9]/.test(c)) {
        const s = i;
        while (i < n && /[0-9]/.test(tex[i])) i++;
        if (tex[i] === '.' && /[0-9]/.test(tex[i + 1] || '')) { i++; while (i < n && /[0-9]/.test(tex[i])) i++; }
        return { html: `<mn>${tex.slice(s, i)}</mn>` };
      }
      if (/[A-Za-z]/.test(c)) { i++; return { html: mi(c) }; }
      if (c === '~') { i++; return { html: space('0.25em') }; }
      if (c === '\\') {
        const save = i;
        const cmd = readCommand();
        if (cmd === '\\') return { html: '', newline: true };
        if (SPACES[cmd] !== undefined) return { html: space(SPACES[cmd]) };
        if (SYMBOLS[cmd]) {
          const ch = SYMBOLS[cmd];
          if ('⌊⌈⟨'.includes(ch) || cmd === '{') return { html: mo(ch, 'stretchy="false"') };
          if ('⌋⌉⟩'.includes(ch) || cmd === '}') return { html: mo(ch, 'stretchy="false"') };
          if (ch === '…' || ch === '⋯' || ch === '⋮') return { html: mi(ch) };
          return { html: mo(ch) };
        }
        if (GREEK[cmd]) return { html: mi(GREEK[cmd]) };
        if (LETTERS[cmd]) return { html: mi(LETTERS[cmd]) };
        if (BIGOPS[cmd]) return { html: mo(BIGOPS[cmd], display ? 'largeop="true" movablelimits="false"' : 'largeop="false"'), big: display };
        if (FUNCS.has(cmd)) {
          if (cmd === 'mod') return { html: mo('mod', 'lspace="0.3em" rspace="0.3em"') };
          return { html: mi(cmd) + '<mo>&#x2061;</mo>', limits: display && LIMIT_FUNCS.has(cmd) && false };
        }
        switch (cmd) {
          case 'bmod': return { html: mo('mod', 'lspace="0.3em" rspace="0.3em"') };
          case 'pmod': { const a = parseArg(); return { html: `${space('0.6em')}<mo>(</mo><mi>mod</mi>${space('0.3em')}${a}<mo>)</mo>` }; }
          case 'operatorname': case 'mathrm': {
            const raw = readRawGroup();
            return { html: /^[A-Za-z]+$/.test(raw) ? mi(raw, true) + (cmd === 'operatorname' ? '<mo>&#x2061;</mo>' : '') : `<mrow>${convertInner(raw)}</mrow>` };
          }
          case 'text': case 'textrm': case 'mbox': return { html: `<mtext>${escText(readRawGroup().replace(/^ | $/g, ' '))}</mtext>` };
          case 'texttt': return { html: `<mtext class="tt">${escText(readRawGroup())}</mtext>` };
          case 'mathbf': case 'textbf': return { html: `<mrow class="bf">${convertInner(readRawGroup())}</mrow>` };
          case 'frac': case 'dfrac': case 'tfrac': { const a = parseArg(), b = parseArg(); return { html: `<mfrac>${a}${b}</mfrac>` }; }
          case 'binom': case 'dbinom': case 'tbinom': {
            const a = parseArg(), b = parseArg();
            return { html: `<mrow><mo>(</mo><mfrac linethickness="0">${a}${b}</mfrac><mo>)</mo></mrow>` };
          }
          case 'sqrt': return { html: `<msqrt>${parseArg()}</msqrt>` };
          case 'overline': case 'bar': return { html: `<mover>${parseArg()}<mo stretchy="true">¯</mo></mover>` };
          case 'left': case 'right': case 'middle': {
            const d = delimiter();
            return { html: d ? mo(d, 'stretchy="true"') : '' };
          }
          case 'bigl': case 'bigr': case 'big': case 'Bigl': case 'Bigr': case 'Big': {
            const d = delimiter();
            return { html: d ? mo(d, `minsize="${BIG[cmd]}" maxsize="${BIG[cmd]}"`) : '' };
          }
          case 'substack': {
            const raw = readRawGroup();
            const rows = raw.split(/\\\\/).map(r => `<mtr><mtd>${convertInner(r)}</mtd></mtr>`).join('');
            return { html: `<mtable rowspacing="0.1em">${rows}</mtable>` };
          }
          default:
            i = save + 1 + cmd.length;
            errors.push('\\' + cmd);
            return { html: `<merror><mtext>\\${escText(cmd)}</mtext></merror>` };
        }
      }
      i++;
      if (c === '^' || c === '_') { errors.push('dangling ' + c); return { html: '' }; }
      if (c === '(' || c === ')' || c === '[' || c === ']' || c === '|') return { html: mo(c, 'stretchy="false"') };
      if (c === ',') return { html: mo(',', 'separator="true"') };
      return { html: mo(OPS[c] || c) };
    }

    function parseSeq(stop) {
      let out = '';
      for (;;) {
        skipWs();
        if (i >= n || (stop && tex[i] === stop)) break;
        const atom = parseAtom();
        if (!atom) { if (i < n && tex[i] !== stop) { errors.push('unexpected ' + tex[i]); i++; continue; } break; }
        let base = atom.html, sub = null, sup = null;
        for (;;) {
          skipWs();
          if (tex[i] === '_' && sub === null) { i++; sub = parseArg(); }
          else if (tex[i] === '^' && sup === null) { i++; sup = parseArg(); }
          else break;
        }
        if (sub !== null || sup !== null) {
          const b = base.startsWith('<mrow>') ? base : `<mrow>${base}</mrow>`;
          if (atom.big) {
            base = sub !== null && sup !== null ? `<munderover>${b}${sub}${sup}</munderover>`
              : sub !== null ? `<munder>${b}${sub}</munder>` : `<mover>${b}${sup}</mover>`;
          } else {
            base = sub !== null && sup !== null ? `<msubsup>${b}${sub}${sup}</msubsup>`
              : sub !== null ? `<msub>${b}${sub}</msub>` : `<msup>${b}${sup}</msup>`;
          }
        }
        out += base;
      }
      return out;
    }

    function convertInner(src) {
      const r = convert(src, display);
      errors.push(...r.errors);
      return r.body;
    }

    const body = parseSeq(null);
    return { body, errors };
  }

  function texToMathML(tex, display) {
    const { body, errors } = convert(tex, display);
    const attrs = display ? ' display="block"' : '';
    const err = errors.length ? ` data-tex-error="${escText(errors.join(' '))}"` : '';
    return `<math${attrs}${err}><semantics><mrow>${body}</mrow><annotation encoding="application/x-tex">${escText(tex)}</annotation></semantics></math>`;
  }

  global.texToMathML = texToMathML;
})(window);

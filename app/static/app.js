/* DSS GEMARIKAN SPA — vanilla JS, Tailwind + Material Symbols, kontrak API backend.
 *
 * Alur render:
 *   render()  -> memilih page module berdasarkan location.hash
 *   page()    -> mengembalikan { title, subtitle, body, max } (HANYA isi konten)
 *   shell()   -> membungkus konten dengan sidebar + header + <main> yang tertutup rapi
 *
 * Sidebar dirender oleh shell() pada SETIAP halaman (termasuk dashboard, detail
 * hasil, halaman 403, dan halaman error), sehingga navigasi tidak pernah hilang.
 */
'use strict';

const app = document.getElementById('app');
const store = {
  token: () => localStorage.getItem('gk_token'),
  setToken: (v) => v ? localStorage.setItem('gk_token', v) : localStorage.removeItem('gk_token'),
  user: () => { try { return JSON.parse(localStorage.getItem('gk_user')); } catch (e) { return null; } },
  setUser: (v) => v ? localStorage.setItem('gk_user', JSON.stringify(v)) : localStorage.removeItem('gk_user'),
};

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fmtDate = (s) => s ? new Date(s).toLocaleString('id-ID', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' }) : '-';
const prioCls = (p) => 'prio-' + String(p || '').toLowerCase();
const titleCase = (s) => String(s || '').replace(/[_-]+/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
const listOf = (v) => Array.isArray(v) ? v : (v == null || v === '' ? [] : [v]);

async function api(path, opts = {}) {
  const headers = Object.assign({}, opts.headers);
  if (store.token()) headers['Authorization'] = 'Bearer ' + store.token();
  if (opts.json !== undefined) { headers['Content-Type'] = 'application/json'; opts = Object.assign({}, opts, { body: JSON.stringify(opts.json) }); }
  delete opts.json;
  const res = await fetch(path, Object.assign({}, opts, { headers }));
  if (res.status === 401 && path !== '/api/auth/login') { logout(true); throw new Error('Sesi berakhir, silakan masuk lagi.'); }
  let data = null; try { data = await res.json(); } catch (e) { data = null; }
  if (!res.ok) {
    const detail = Array.isArray(data?.detail)
      ? data.detail.map((d) => (typeof d === 'string' ? d : (d.message || d.msg || JSON.stringify(d)))).join('; ')
      : (data?.detail || ('HTTP ' + res.status));
    throw new Error(detail);
  }
  return data;
}

function toast(msg, type) {
  const t = document.createElement('div');
  t.className = 'toast ' + (type || 'ok');
  t.textContent = msg;
  document.body.appendChild(t);
  setTimeout(() => t.remove(), 3500);
}

function logout(silent) {
  store.setToken(null); store.setUser(null);
  if (!silent) toast('Anda telah keluar.');
  location.hash = '#/login';
  render();
}

// ---------------------------------------------------------------------------
// Menu & kerangka halaman
// ---------------------------------------------------------------------------
const MENU = [
  { href: '#/dashboard', icon: 'dashboard', label: 'Dashboard', roles: ['admin', 'manager', 'operator', 'analyst', 'viewer'] },
  { href: '#/wizard', icon: 'auto_awesome', label: 'Wizard Diagnosis', roles: ['admin', 'manager', 'operator', 'analyst'] },
  { href: '#/riwayat', icon: 'history', label: 'Riwayat', roles: ['admin', 'manager', 'operator', 'analyst', 'viewer'] },
  { href: '#/learning', icon: 'school', label: 'Learning Loop', roles: ['admin', 'manager', 'analyst'] },
  { href: '#/master', icon: 'folder_shared', label: 'Master Data', roles: ['admin', 'manager'] },
  { href: '#/audit', icon: 'receipt_long', label: 'Audit Log', roles: ['admin', 'manager'] },
  { href: '#/users', icon: 'group', label: 'Users', roles: ['admin'] },
];

/** Menu yang disorot; halaman detail hasil ikut menyorot "Riwayat". */
function activeHref() {
  const h = location.hash || '#/dashboard';
  if (h.startsWith('#/hasil/')) return '#/riwayat';
  return MENU.some((m) => m.href === h) ? h : '#/dashboard';
}

function sidebarNav(role) {
  const active = activeHref();
  return MENU.filter((m) => m.roles.includes(role)).map((m) => {
    const on = m.href === active;
    const cls = on
      ? 'bg-primary-container text-on-primary-container font-semibold'
      : 'text-on-surface-variant hover:bg-surface-container-low hover:text-primary';
    return '<a href="' + m.href + '" class="nav-link flex items-center gap-md px-md py-sm rounded-lg transition-colors ' + cls + '"' + (on ? ' aria-current="page"' : '') + '>' +
      '<span class="material-symbols-outlined' + (on ? ' fill' : '') + '">' + m.icon + '</span>' +
      '<span class="text-body-lg">' + m.label + '</span></a>';
  }).join('');
}

/** Bungkus konten halaman dengan sidebar + header. Semua tag ditutup di sini. */
function shell(page) {
  const user = store.user() || {};
  const initial = (user.full_name || user.username || '?').charAt(0).toUpperCase();
  const max = page.max || 'max-w-5xl';
  return '' +
  '<div class="min-h-screen">' +
    '<div id="nav-overlay" class="fixed inset-0 bg-black/40 z-40 hidden md:hidden no-print"></div>' +

    '<aside id="sidebar" class="fixed inset-y-0 left-0 z-50 w-64 bg-surface border-r border-outline-variant flex flex-col no-print">' +
      '<div class="px-lg py-md border-b border-outline-variant flex items-start justify-between gap-sm">' +
        '<div><div class="text-display-lg font-bold text-primary flex items-center gap-sm"><span>🐟</span>GEMARIKAN</div>' +
        '<p class="text-label-sm text-muted mt-xs">DSS Rekomendasi MarCom</p></div>' +
        '<button id="btn-close-nav" class="md:hidden text-on-surface-variant hover:text-primary p-1 rounded-full" aria-label="Tutup menu"><span class="material-symbols-outlined">close</span></button>' +
      '</div>' +
      '<nav class="flex-1 overflow-y-auto p-md space-y-xs">' + sidebarNav(user.role || '') + '</nav>' +
      '<div class="p-md border-t border-outline-variant">' +
        '<div class="flex items-center gap-sm px-sm py-sm rounded-lg bg-surface-container-low">' +
          '<div class="w-9 h-9 rounded-full bg-primary text-on-primary flex items-center justify-center font-semibold shrink-0">' + esc(initial) + '</div>' +
          '<div class="min-w-0"><div class="text-label-sm font-semibold text-on-surface truncate">' + esc(user.full_name || user.username || '') + '</div>' +
          '<div class="text-label-sm text-muted truncate">' + esc(user.role || '') + '</div></div>' +
        '</div>' +
      '</div>' +
    '</aside>' +

    '<div class="md:pl-64 flex flex-col min-h-screen">' +
      '<header class="sticky top-0 z-30 bg-surface border-b border-outline-variant no-print">' +
        '<div class="flex items-center gap-md px-lg py-md">' +
          '<button id="btn-open-nav" class="md:hidden text-on-surface-variant hover:bg-surface-container-low rounded-full p-2 flex items-center justify-center" aria-label="Buka menu"><span class="material-symbols-outlined">menu</span></button>' +
          '<div class="min-w-0">' +
            '<h1 class="text-headline-md font-semibold text-on-surface truncate">' + esc(page.title || '') + '</h1>' +
            (page.subtitle ? '<p class="text-label-sm text-muted truncate hidden sm:block">' + esc(page.subtitle) + '</p>' : '') +
          '</div>' +
          '<div class="flex-1"></div>' +
          '<span class="text-label-sm text-muted hidden sm:inline">' + esc(user.full_name || user.username || '') + '</span>' +
          '<span class="px-sm py-xs rounded-full bg-surface-container text-primary text-label-sm font-semibold hidden sm:inline">' + esc(user.role || '') + '</span>' +
          '<button id="btn-logout" class="text-on-surface-variant hover:bg-surface-container-low transition-colors rounded-full p-2 flex items-center justify-center" title="Keluar" aria-label="Keluar"><span class="material-symbols-outlined">logout</span></button>' +
        '</div>' +
      '</header>' +
      '<main id="shell-main" class="flex-1 w-full px-lg py-xl">' +
        '<div id="content-wrap" class="' + max + ' mx-auto w-full">' + page.body + '</div>' +
      '</main>' +
    '</div>' +
  '</div>';
}

/** Handler kerangka: drawer sidebar (mobile) + tombol keluar. */
function bindShell() {
  const sb = document.getElementById('sidebar');
  const ov = document.getElementById('nav-overlay');
  if (sb && ov) {
    const open = () => { sb.classList.add('open'); ov.classList.remove('hidden'); };
    const close = () => { sb.classList.remove('open'); ov.classList.add('hidden'); };
    const bo = document.getElementById('btn-open-nav'); if (bo) bo.onclick = open;
    const bc = document.getElementById('btn-close-nav'); if (bc) bc.onclick = close;
    ov.onclick = close;
    document.querySelectorAll('.nav-link').forEach((a) => a.addEventListener('click', close));
  }
  const lb = document.getElementById('btn-logout'); if (lb) lb.onclick = () => logout();
}

/** Kartu pilihan seragam untuk wizard (radio tersembunyi + kartu bergaya). */
function optCard(o) {
  return '<label class="relative block cursor-pointer">' +
    '<input class="opt-in sr-only" type="radio" name="' + o.name + '" value="' + esc(o.value) + '"' + (o.checked ? ' checked' : '') + '>' +
    '<div class="opt-card h-full bg-surface border-2 border-outline-variant rounded-xl p-lg ' + (o.layout || 'flex items-center justify-between gap-md') + ' hover:border-primary-fixed-dim">' +
      '<span class="material-symbols-outlined check-icon fill text-primary absolute top-sm right-sm">check_circle</span>' +
      o.inner +
    '</div></label>';
}

// ---------------------------------------------------------------------------
// Login
// ---------------------------------------------------------------------------
function renderLogin() {
  app.innerHTML = '' +
    '<div class="min-h-screen flex items-center justify-center px-lg py-xl">' +
      '<div class="bg-surface rounded-2xl border border-outline-variant shadow-sm p-xxl max-w-md w-full">' +
        '<div class="text-center mb-xl"><div class="text-5xl mb-md">🐟</div>' +
        '<h1 class="text-display-lg text-primary mb-sm">DSS GEMARIKAN</h1>' +
        '<p class="text-body-lg text-muted">Sistem pendukung keputusan intervensi MarCom untuk peningkatan konsumsi ikan.</p></div>' +
        '<form id="f-login">' +
        '<label class="block mb-md"><span class="text-label-sm text-on-surface font-semibold">Username</span>' +
        '<input name="username" autocomplete="username" required class="mt-xs w-full px-md py-sm rounded-lg border border-outline-variant bg-surface-container-lowest text-body-lg text-on-surface focus:border-primary focus:ring-2 focus:ring-primary-fixed outline-none"></label>' +
        '<label class="block mb-lg"><span class="text-label-sm text-on-surface font-semibold">Password</span>' +
        '<input name="password" type="password" autocomplete="current-password" required class="mt-xs w-full px-md py-sm rounded-lg border border-outline-variant bg-surface-container-lowest text-body-lg text-on-surface focus:border-primary focus:ring-2 focus:ring-primary-fixed outline-none"></label>' +
        '<button type="submit" class="w-full bg-primary text-on-primary text-headline-md py-sm rounded-full hover:bg-surface-tint transition-colors shadow-sm">Masuk</button>' +
        '<p id="login-err" class="text-error text-label-sm mt-md text-center" role="alert"></p></form>' +
        '<details class="mt-xl text-label-sm text-muted"><summary class="cursor-pointer hover:text-primary">Akun demo</summary>' +
        '<table class="w-full mt-sm text-left"><tr><td>admin</td><td>admin123</td></tr><tr><td>manager</td><td>manager123</td></tr>' +
        '<tr><td>operator</td><td>operator123</td></tr><tr><td>analyst</td><td>analyst123</td></tr>' +
        '<tr><td>viewer</td><td>viewer123</td></tr></table></details>' +
      '</div>' +
    '</div>';
  document.getElementById('f-login').onsubmit = async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    try {
      const d = await api('/api/auth/login', { method: 'POST', json: { username: fd.get('username'), password: fd.get('password') } });
      store.setToken(d.token); store.setUser(d.user);
      location.hash = '#/dashboard';
      render();
    } catch (err) { document.getElementById('login-err').textContent = err.message; }
  };
}

// ---------------------------------------------------------------------------
// Dashboard
// ---------------------------------------------------------------------------
async function pageDashboard() {
  const s = await api('/api/system/stats');
  const stat = (val, label, tone) =>
    '<div class="bg-surface rounded-xl p-lg border border-outline-variant text-center">' +
    '<div class="text-display-lg font-bold ' + (tone || 'text-primary') + '">' + esc(val) + '</div>' +
    '<div class="text-label-sm text-muted mt-xs">' + label + '</div></div>';

  const recent = (s.recent || []).map((r) =>
    '<li><a href="#/hasil/' + encodeURIComponent(r.id) + '" class="p-md rounded-lg border border-surface-variant bg-surface-bright hover:border-primary transition-colors flex justify-between items-center gap-md">' +
      '<span class="flex items-center gap-md min-w-0">' +
        '<span class="bg-primary-container text-on-primary-container p-sm rounded-full flex items-center justify-center"><span class="material-symbols-outlined text-[18px]">location_on</span></span>' +
        '<span class="min-w-0"><span class="block text-body-lg font-semibold text-on-surface truncate">' + esc(r.region || '-') + '</span>' +
        '<span class="block text-label-sm text-muted truncate">' + esc(r.intervention || '') + '</span></span>' +
      '</span>' +
      '<span class="flex items-center gap-sm shrink-0">' +
        (r.priority ? '<span class="px-sm py-xs rounded-full text-label-sm font-semibold ' + prioCls(r.priority) + '">' + esc(r.priority) + '</span>' : '') +
        '<span class="material-symbols-outlined text-outline">chevron_right</span>' +
      '</span></a></li>').join('') ||
    '<li class="p-md text-muted text-body-lg text-center">Belum ada rekomendasi. Mulai dari <a href="#/wizard" class="text-primary font-semibold">Wizard Diagnosis</a>.</li>';

  const byPrio = s.recommendations_by_priority || {};
  const totalPrio = Object.values(byPrio).reduce((a, b) => a + b, 0) || 1;
  const prioBars = ['tinggi', 'sedang', 'rendah'].map((p) => {
    const n = byPrio[p] || 0;
    return '<div class="mb-sm"><div class="flex justify-between text-label-sm mb-xs">' +
      '<span class="text-on-surface-variant capitalize">' + p + '</span><span class="text-muted">' + n + '</span></div>' +
      '<div class="meter"><i style="width:' + Math.round((n / totalPrio) * 100) + '%"></i></div></div>';
  }).join('');

  const body =
    '<div class="grid grid-cols-2 lg:grid-cols-4 gap-md mb-xl">' +
      stat(s.total_recommendations ?? 0, 'Rekomendasi') +
      stat(s.total_high_priority ?? 0, 'Prioritas Tinggi', 'text-secondary') +
      stat(s.avg_confidence != null ? Math.round(s.avg_confidence * 100) + '%' : '-', 'Rata-rata Confidence') +
      stat(s.total_users ?? 0, 'Pengguna') +
    '</div>' +
    '<div class="grid grid-cols-1 lg:grid-cols-3 gap-lg">' +
      '<div class="lg:col-span-2 bg-surface rounded-xl border border-outline-variant p-lg shadow-sm">' +
        '<h2 class="text-headline-md text-on-surface mb-md flex items-center gap-sm"><span class="material-symbols-outlined text-primary">history</span>Rekomendasi Terakhir</h2>' +
        '<ul class="space-y-sm">' + recent + '</ul>' +
      '</div>' +
      '<div class="space-y-lg">' +
        '<div class="bg-surface rounded-xl border border-outline-variant p-lg shadow-sm">' +
          '<h2 class="text-headline-md text-on-surface mb-md">Sebaran Prioritas</h2>' + prioBars +
        '</div>' +
        '<div class="bg-surface rounded-xl border border-outline-variant p-lg shadow-sm">' +
          '<h2 class="text-headline-md text-on-surface mb-md">Master Data</h2>' +
          '<p class="text-body-lg text-on-surface-variant flex justify-between"><span>Wilayah</span><span class="font-semibold">' + (s.total_regions ?? 0) + '</span></p>' +
          '<p class="text-body-lg text-on-surface-variant flex justify-between mt-xs"><span>Komoditas</span><span class="font-semibold">' + (s.total_commodities ?? 0) + '</span></p>' +
        '</div>' +
        '<a href="#/wizard" class="w-full bg-primary text-on-primary text-headline-md py-md rounded-full hover:bg-surface-tint transition-colors shadow-sm flex items-center justify-center gap-sm">' +
        '<span class="material-symbols-outlined">auto_awesome</span>Diagnosis Baru</a>' +
      '</div>' +
    '</div>';

  return { title: 'Dashboard', subtitle: 'Ringkasan aktivitas sistem pendukung keputusan', body };
}

// ---------------------------------------------------------------------------
// Wizard Diagnosis
// ---------------------------------------------------------------------------
let WOPT = null;
async function woptions() { if (!WOPT) WOPT = await api('/api/master/options'); return WOPT; }

let WIZ = resetWiz();
function resetWiz() { return { step: 1, target_group: null, barrier: null, answers: {}, feasibility: null, budget_level: null, region_context: '', notes: '' }; }

/** Konfigurasi tahap diagnosis untuk satu komponen, bersumber dari rules YAML. */
function diagCfg(opt, field) { return (opt.diagnosis || {})[field] || {}; }
function supplyQuestions(opt) { return diagCfg(opt, 'supply_context').questions || []; }

/**
 * Pratinjau kategori di layar, memakai ambang yang dikirim server.
 * Aturannya tetap milik rules YAML — di sini hanya dibaca, tidak didefinisikan.
 * Nilai final selalu dihitung ulang server-side saat submit.
 */
function deriveSupply(opt, answers) {
  const cfg = diagCfg(opt, 'supply_context');
  const qs = cfg.questions || [];
  if (!qs.length || !qs.every((q) => answers[q.id])) return null;
  const scoring = cfg.scoring || {};
  const target = String(scoring.count_value || 'yes').toLowerCase();
  const hits = qs.filter((q) => String(answers[q.id]).toLowerCase() === target).length;
  const thresholds = (scoring.thresholds || []).slice().sort((a, b) => (b.min_hits || 0) - (a.min_hits || 0));
  const match = thresholds.find((t) => hits >= (t.min_hits || 0));
  return match ? { value: match.result, hits, total: qs.length } : null;
}
const BARRIER_ICONS = ['lightbulb', 'storefront', 'payments', 'kitchen', 'restaurant', 'repeat', 'psychology'];
const FEAS_ICONS = ['accessibility_new', 'directions_run', 'speed'];
const BUDGET_ICONS = ['savings', 'account_balance_wallet', 'monetization_on'];

/** Simpan isian bebas langkah 4 sebelum berpindah langkah. */
function captureWizardInputs() {
  const reg = document.getElementById('w-region'); if (reg) WIZ.region_context = reg.value;
  const no = document.getElementById('w-notes'); if (no) WIZ.notes = no.value;
}

async function pageWizard() {
  const opt = await woptions();
  const w = WIZ;
  let body = '';

  if (w.step === 1) {
    body = '<h2 class="text-display-lg text-on-surface mb-sm">Siapa sasarannya?</h2>' +
      '<p class="text-body-lg text-on-surface-variant mb-lg">Pilih kelompok yang ingin kita ubah kebiasaannya makan ikan.</p>' +
      '<div class="grid grid-cols-1 sm:grid-cols-2 gap-md" role="radiogroup">' +
      opt.target_groups.map((t) => optCard({
        name: 'target_group', value: t.id, checked: w.target_group === t.id,
        inner: '<span class="pr-lg"><span class="block text-body-lg font-semibold text-on-surface">' + esc(t.label_id) + '</span>' +
               '<span class="block text-label-sm text-muted mt-xs">' + esc(t.label) + '</span></span>',
      })).join('') + '</div>' +
      '<div class="mt-lg bg-surface-container rounded-lg border border-surface-variant p-md flex items-start gap-sm">' +
      '<span class="material-symbols-outlined text-primary text-[20px]">info</span>' +
      '<p class="text-label-sm text-on-surface-variant">Kalau belum yakin, pilih yang paling dekat dengan programmu — bisa diubah nanti.</p></div>';

  } else if (w.step === 2) {
    body = '<h2 class="text-display-lg text-on-surface mb-sm">Apa hambatan utamanya?</h2>' +
      '<p class="text-body-lg text-on-surface-variant mb-lg">Pilih satu hambatan yang paling dominan di wilayah sasaran (7-Tier Barrier).</p>' +
      '<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-md" role="radiogroup">' +
      opt.barriers.map((b, i) => optCard({
        name: 'barrier', value: b.id, checked: w.barrier === b.id,
        layout: 'flex flex-col items-center text-center gap-sm',
        inner: '<span class="w-12 h-12 rounded-full bg-surface-container flex items-center justify-center text-primary">' +
               '<span class="material-symbols-outlined text-[26px]">' + (BARRIER_ICONS[i] || 'help') + '</span></span>' +
               '<span class="text-headline-md text-on-surface">' + esc(b.label_id) + '</span>' +
               '<span class="text-label-sm text-muted">Tier ' + b.tier + '</span>',
      })).join('') + '</div>' +
      '<div class="mt-lg bg-surface-container rounded-lg border border-surface-variant p-md flex items-start gap-sm">' +
      '<span class="material-symbols-outlined text-primary text-[20px]">info</span>' +
      '<p class="text-label-sm text-on-surface-variant">Hambatan ini menentukan logika intervensi dan pesan kunci yang disarankan.</p></div>';

  } else if (w.step === 3) {
    const cfg = diagCfg(opt, 'supply_context');
    const qs = supplyQuestions(opt);
    const derived = deriveSupply(opt, w.answers);
    const supLabel = derived ? (opt.supply_contexts.find((x) => x.id === derived.value) || {}) : null;
    body = '<h2 class="text-display-lg text-on-surface mb-sm">Bagaimana kondisi pasokan ikan di wilayah ini?</h2>' +
      '<p class="text-body-lg text-muted mb-lg flex items-center gap-xs"><span class="material-symbols-outlined text-primary fill text-[20px]">info</span>Jawab sesuai kenyataan di lapangan, bukan harapan.</p>' +
      qs.map((q, i) =>
        '<fieldset class="bg-surface rounded-xl p-lg border border-outline-variant shadow-sm mb-lg">' +
        '<legend class="text-headline-md text-on-surface mb-md">' + (i + 1) + '. ' + esc(q.text) + '</legend>' +
        '<div class="grid grid-cols-2 gap-md">' +
        optCard({ name: 'ans:' + q.id, value: 'yes', checked: w.answers[q.id] === 'yes', layout: 'flex flex-col justify-center items-center text-center gap-sm',
          inner: '<span class="material-symbols-outlined text-primary text-[30px]">thumb_up</span><span class="text-body-lg font-semibold text-on-surface">Ya</span>' }) +
        optCard({ name: 'ans:' + q.id, value: 'no', checked: w.answers[q.id] === 'no', layout: 'flex flex-col justify-center items-center text-center gap-sm',
          inner: '<span class="material-symbols-outlined text-danger text-[30px]">thumb_down</span><span class="text-body-lg font-semibold text-on-surface">Tidak</span>' }) +
        '</div></fieldset>').join('') +
      '<div class="bg-surface-container-low border border-primary-fixed rounded-xl p-lg flex gap-md items-start">' +
      '<span class="material-symbols-outlined text-primary fill text-[26px]">auto_awesome</span>' +
      '<div><h3 class="text-headline-md text-primary mb-xs">' + esc(cfg.label || 'Derivasi pasokan') + '</h3>' +
      '<p class="text-body-lg text-on-surface-variant">' +
      (derived ? '<span class="font-semibold">' + esc(supLabel.label_id || derived.value) + '</span> — ' + esc(supLabel.label || '') +
                 '<span class="block text-label-sm text-muted mt-xs">' + derived.hits + ' dari ' + derived.total + ' indikator terpenuhi · aturan ' + esc(cfg.rule_id || '-') + '</span>'
                : 'Jawab semua pertanyaan di atas untuk melihat kategori pasokan otomatis.') +
      '</p></div></div>';

  } else if (w.step === 4) {
    const regions = await api('/api/master/regions');
    body = '<h2 class="text-display-lg text-on-surface mb-sm">Seberapa siap kita mengeksekusi?</h2>' +
      '<p class="text-body-lg text-on-surface-variant mb-lg">Langkah terakhir untuk menyesuaikan rekomendasi dengan kapasitas tim dan dana.</p>' +
      '<section class="mb-xl"><h3 class="text-headline-md text-on-surface mb-md flex items-center gap-xs">' +
      '<span class="material-symbols-outlined text-secondary fill">group</span>Kesiapan Lembaga</h3>' +
      '<div class="grid grid-cols-1 md:grid-cols-3 gap-md" role="radiogroup">' +
      opt.feasibility_levels.map((f, i) => optCard({
        name: 'feasibility', value: f.id, checked: w.feasibility === f.id,
        layout: 'flex flex-col gap-xs',
        inner: '<span class="material-symbols-outlined text-primary fill">' + (FEAS_ICONS[i] || 'help') + '</span>' +
               '<span class="text-headline-md text-on-surface">' + esc(f.label_id) + '</span>' +
               '<span class="text-label-sm text-muted">' + esc(f.label) + '</span>',
      })).join('') + '</div></section>' +
      '<section class="mb-xl"><h3 class="text-headline-md text-on-surface mb-md flex items-center gap-xs">' +
      '<span class="material-symbols-outlined text-secondary fill">payments</span>Rentang Anggaran</h3>' +
      '<div class="grid grid-cols-1 md:grid-cols-3 gap-md" role="radiogroup">' +
      (opt.budget_levels || []).map((b, i) => optCard({
        name: 'budget_level', value: b.id, checked: w.budget_level === b.id,
        layout: 'flex flex-col gap-xs',
        inner: '<span class="material-symbols-outlined text-primary fill">' + (BUDGET_ICONS[i] || 'help') + '</span>' +
               '<span class="text-headline-md text-on-surface">' + esc(b.label_id) + '</span>' +
               '<span class="text-label-sm text-muted">' + esc(b.label) + '</span>',
      })).join('') + '</div></section>' +
      '<div class="bg-surface rounded-xl p-lg border border-outline-variant shadow-sm grid grid-cols-1 md:grid-cols-2 gap-md">' +
      '<label class="block"><span class="text-label-sm text-on-surface font-semibold">Wilayah (opsional)</span>' +
      '<select id="w-region" class="mt-xs w-full px-md py-sm rounded-lg border border-outline-variant bg-surface-container-lowest text-body-lg text-on-surface focus:border-primary outline-none">' +
      '<option value="">Nasional (tanpa wilayah spesifik)</option>' +
      regions.map((r) => '<option value="' + esc(r.id) + '"' + (w.region_context === r.id ? ' selected' : '') + '>' + esc(r.name) + ' (' + esc(r.province) + ')</option>').join('') +
      '</select></label>' +
      '<label class="block"><span class="text-label-sm text-on-surface font-semibold">Catatan (opsional)</span>' +
      '<textarea id="w-notes" rows="2" class="mt-xs w-full px-md py-sm rounded-lg border border-outline-variant bg-surface-container-lowest text-body-lg text-on-surface focus:border-primary outline-none resize-none">' + esc(w.notes) + '</textarea></label>' +
      '</div>';

  } else {
    const tg = opt.target_groups.find((t) => t.id === w.target_group) || {};
    const br = opt.barriers.find((b) => b.id === w.barrier) || {};
    const derived = deriveSupply(opt, w.answers);
    const sup = derived ? derived.value : '';
    const supL = (opt.supply_contexts.find((x) => x.id === sup) || {});
    const fe = opt.feasibility_levels.find((f) => f.id === w.feasibility) || {};
    const bl = (opt.budget_levels || []).find((b) => b.id === w.budget_level) || {};
    const row = (k, v) => '<tr class="border-b border-outline-variant last:border-0"><th class="text-left align-top py-sm pr-md text-label-sm text-muted w-44 font-normal">' + k + '</th><td class="py-sm text-body-lg text-on-surface">' + esc(v || '-') + '</td></tr>';
    body = '<h2 class="text-display-lg text-primary mb-sm">Review Input Anda</h2>' +
      '<p class="text-body-lg text-muted mb-lg">Periksa kembali sebelum menghasilkan rekomendasi.</p>' +
      '<div class="bg-surface rounded-xl border border-outline-variant p-lg shadow-sm"><table class="w-full">' +
      row('Sasaran', tg.label_id) +
      row('Hambatan Utama', (br.label_id || '') + (br.tier ? ' (Tier ' + br.tier + ')' : '')) +
      row('Kondisi Pasokan', supL.label_id || sup) +
      row('Kesiapan Lembaga', fe.label_id) +
      row('Anggaran', bl.label_id) +
      row('Catatan', w.notes) +
      '</table></div>' +
      '<button id="w-submit" class="mt-xl w-full bg-primary text-on-primary text-headline-md py-lg rounded-full hover:bg-surface-tint transition-colors shadow-sm flex items-center justify-center gap-sm">' +
      '<span class="material-symbols-outlined">auto_awesome</span>Hasilkan Rekomendasi</button>';
  }

  const valid =
    (w.step === 1 && !!w.target_group) ||
    (w.step === 2 && !!w.barrier) ||
    (w.step === 3 && supplyQuestions(opt).every((q) => w.answers[q.id])) ||
    (w.step === 4 && !!w.feasibility && !!w.budget_level) ||
    w.step === 5;
  const progress = Math.round((w.step / 5) * 100);

  const header =
    '<div class="mb-xl"><div class="flex justify-between items-end mb-xs">' +
    '<span class="text-label-sm text-muted font-semibold uppercase tracking-wide">Langkah ' + w.step + ' dari 5</span>' +
    '<span class="text-label-sm text-primary font-semibold">' + progress + '%</span></div>' +
    '<div class="w-full bg-surface-variant h-3 rounded-full overflow-hidden">' +
    '<div class="bg-primary h-full rounded-full transition-all duration-300" style="width:' + progress + '%"></div></div></div>';

  const footer =
    '<div class="flex flex-wrap gap-md justify-between items-center mt-xl pt-lg border-t border-outline-variant">' +
    (w.step > 1
      ? '<button id="w-back" class="text-body-lg text-primary border-2 border-primary hover:bg-surface-container-low transition-colors rounded-full px-xl py-sm font-semibold">Kembali</button>'
      : '<span></span>') +
    '<div class="flex items-center gap-md">' +
    '<button id="w-reset" class="text-body-lg text-on-surface-variant hover:text-primary transition-colors rounded-full px-lg py-sm">Ulangi</button>' +
    (w.step < 5
      ? '<button id="w-next" class="text-body-lg bg-primary text-on-primary hover:bg-surface-tint transition-colors rounded-full px-xl py-sm font-semibold flex items-center justify-center gap-xs shadow-sm disabled:opacity-40 disabled:cursor-not-allowed disabled:hover:bg-primary"' + (valid ? '' : ' disabled') + '>Lanjut<span class="material-symbols-outlined text-[20px]">arrow_forward</span></button>'
      : '') +
    '</div></div>';

  return {
    title: 'Wizard Diagnosis',
    subtitle: 'Input Data → Diagnosis → Decision Engine → Rekomendasi',
    max: 'max-w-3xl',
    body: header + '<div id="wz-body">' + body + '</div>' + footer,
  };
}

function bindWizard() {
  document.querySelectorAll('#wz-body input[type="radio"]').forEach((el) => {
    el.onchange = function () {
      const nm = this.name, v = this.value;
      captureWizardInputs();
      if (nm === 'target_group') WIZ.target_group = v;
      else if (nm === 'barrier') WIZ.barrier = v;
      else if (nm.startsWith('ans:')) WIZ.answers[nm.slice(4)] = v;
      else if (nm === 'feasibility') WIZ.feasibility = v;
      else if (nm === 'budget_level') WIZ.budget_level = v;
      KEEP_SCROLL = true; // memilih opsi tidak boleh melompatkan halaman ke atas
      render();
    };
  });

  const nb = document.getElementById('w-back');
  if (nb) nb.onclick = () => { captureWizardInputs(); WIZ.step -= 1; render(); };

  const nn = document.getElementById('w-next');
  if (nn) nn.onclick = () => { captureWizardInputs(); WIZ.step += 1; render(); };

  const nr = document.getElementById('w-reset');
  if (nr) nr.onclick = () => { WIZ = resetWiz(); render(); };

  const ns = document.getElementById('w-submit');
  if (ns) ns.onclick = async () => {
    ns.disabled = true;
    try {
      const regionName = WIZ.region_context
        ? ((await api('/api/master/regions')).find((r) => r.id === WIZ.region_context) || {}).name || WIZ.region_context
        : 'Nasional';
      const d = await api('/api/recommendations', {
        method: 'POST',
        json: {
          region_context: regionName,
          target_group: WIZ.target_group,
          priority_barrier: WIZ.barrier,
          // Kategori pasokan TIDAK dikirim jadi: server yang menurunkannya di
          // tahap diagnosis memakai aturan rules YAML, lalu menyimpan jawabannya.
          institutional_feasibility: WIZ.feasibility,
          budget_level: WIZ.budget_level || 'medium',
          diagnosis_answers: { supply_context: WIZ.answers },
        },
      });
      toast('Rekomendasi berhasil dibuat');
      WIZ = resetWiz();
      location.hash = '#/hasil/' + d.id;
      render();
    } catch (e) {
      ns.disabled = false;
      toast(e.message, 'err');
    }
  };
}

// ---------------------------------------------------------------------------
// Detail hasil rekomendasi (6 aspek MarCom)
// ---------------------------------------------------------------------------
let RESULT_CACHE = null;

async function pageResult(id) {
  let r;
  try {
    r = await api('/api/recommendations/' + encodeURIComponent(id));
  } catch (e) {
    return {
      title: 'Rekomendasi',
      body: '<div class="bg-surface rounded-xl p-xxl border border-outline-variant text-center">' +
        '<h2 class="text-display-lg text-on-surface mb-sm">Rekomendasi tidak ditemukan</h2>' +
        '<p class="text-body-lg text-muted mb-lg">' + esc(e.message) + '</p>' +
        '<a href="#/riwayat" class="text-primary font-semibold">← Kembali ke riwayat</a></div>',
    };
  }
  RESULT_CACHE = r;

  let opt = null; try { opt = await woptions(); } catch (e) { /* label mentah bila gagal */ }
  const labelOf = (group, id2) => {
    const found = opt && (opt[group] || []).find((x) => x.id === id2);
    return found ? found.label_id : titleCase(id2);
  };

  const res = r.result || {};
  const inp = r.input || {};
  const marcom = res.marcom || {};
  const iv = res.recommended_intervention || {};
  const conf = Math.round((res.confidence_score || 0) * 100);
  const ms = marcom.message_strategy || {};

  const bullets = (arr, icon) => arr.length
    ? '<ul class="space-y-sm">' + arr.map((m) =>
        '<li class="flex items-start gap-sm text-body-lg text-on-surface-variant">' +
        '<span class="material-symbols-outlined text-primary text-[20px] shrink-0">' + (icon || 'check') + '</span>' +
        '<span>' + esc(typeof m === 'string' ? m : JSON.stringify(m)) + '</span></li>').join('') + '</ul>'
    : '<p class="text-body-lg text-muted">-</p>';

  const aspect = (icon, tag, title, inner) =>
    '<section class="bg-surface rounded-xl p-lg border border-outline-variant shadow-sm">' +
    '<div class="flex items-start gap-md mb-md">' +
    '<span class="w-10 h-10 rounded-lg bg-primary-container text-on-primary-container flex items-center justify-center shrink-0"><span class="material-symbols-outlined fill">' + icon + '</span></span>' +
    '<div><h3 class="text-label-sm text-primary font-bold tracking-wider uppercase">' + tag + '</h3>' +
    '<p class="text-headline-md text-on-surface">' + title + '</p></div></div>' + inner + '</section>';

  const ctx = (label, value) =>
    '<div class="bg-surface rounded-xl p-md border border-outline-variant">' +
    '<div class="text-label-sm text-muted">' + label + '</div>' +
    '<div class="text-body-lg font-semibold text-on-surface mt-xs">' + esc(value) + '</div></div>';

  const diagRows = (res.diagnosis_trace || []).map((d) => {
    const derived = d.method === 'derived';
    const answers = d.answers ? Object.entries(d.answers) : [];
    return '<li class="p-md rounded-lg border border-surface-variant bg-surface-bright">' +
      '<div class="flex items-start justify-between gap-md flex-wrap">' +
      '<span class="text-body-lg font-semibold text-on-surface">' + esc(d.activity || d.component) + '</span>' +
      '<span class="px-sm py-xs rounded-full text-label-sm font-semibold ' +
      (derived ? 'bg-secondary-container text-on-secondary-container' : 'bg-surface-container text-muted') + '">' +
      (derived ? 'diturunkan sistem' : 'dinyatakan pengguna') + '</span></div>' +
      '<p class="text-label-sm text-muted mt-xs">' + esc(d.detail || '') + '</p>' +
      (answers.length
        ? '<div class="flex flex-wrap gap-xs mt-sm">' + answers.map(([k, v]) =>
            '<span class="px-sm py-xs rounded-full text-label-sm ' +
            (String(v).toLowerCase() === 'yes' ? 'bg-secondary-container text-on-secondary-container' : 'bg-error-container text-on-error-container') +
            '">' + esc(k) + ': ' + esc(v) + '</span>').join('') + '</div>'
        : '') +
      (d.rule_id ? '<p class="text-label-sm text-muted mt-xs">aturan ' + esc(d.rule_id) + '</p>' : '') +
      '</li>';
  }).join('');

  const trace = (res.reasoning_trace || []).map((t) =>
    '<li class="text-body-lg text-on-surface-variant"><span class="font-semibold text-on-surface">' +
    esc(t.rule_id ? '[' + t.rule_id + '] ' : titleCase(t.step) + ': ') + '</span>' + esc(t.detail || '') + '</li>').join('') ||
    '<li class="text-body-lg text-muted">Tidak ada jejak penalaran.</li>';

  const body =
    '<div class="mb-lg"><p class="text-label-sm text-muted uppercase tracking-wide font-semibold">Intervensi Terpilih</p>' +
    '<h2 class="text-display-lg text-primary">' + esc(iv.label || '-') + '</h2>' +
    '<p class="text-body-lg text-on-surface-variant mt-xs">' + esc(iv.approach || '') + '</p></div>' +

    '<div class="bg-surface rounded-xl p-lg border border-outline-variant mb-lg shadow-sm flex flex-wrap items-center justify-between gap-md">' +
      '<div><h3 class="text-headline-md text-on-surface">Tingkat Keyakinan Sistem</h3>' +
      '<p class="text-body-lg text-muted">' +
      (conf >= 70 ? 'Sistem sangat merekomendasikan pendekatan ini.' : conf >= 40 ? 'Sistem cukup yakin dengan pendekatan ini.' : 'Sistem memberikan rekomendasi dengan keyakinan terbatas.') +
      '</p></div>' +
      '<div class="flex flex-col items-end min-w-[12rem]"><span class="text-display-lg text-secondary font-bold">' + conf + '%</span>' +
      '<div class="meter w-48 mt-xs"><i style="width:' + conf + '%"></i></div></div>' +
    '</div>' +

    '<div class="grid grid-cols-2 md:grid-cols-3 gap-md mb-xl">' +
      ctx('Sasaran', labelOf('target_groups', inp.target_group)) +
      ctx('Hambatan', labelOf('barriers', inp.priority_barrier)) +
      ctx('Pasokan', labelOf('supply_contexts', inp.supply_context)) +
      ctx('Kesiapan', labelOf('feasibility_levels', inp.institutional_feasibility)) +
      ctx('Anggaran', labelOf('budget_levels', inp.budget_level)) +
      ctx('Wilayah', inp.region_context || r.region || '-') +
    '</div>' +

    (diagRows
      ? '<div class="bg-surface rounded-xl border border-outline-variant p-lg shadow-sm mb-xl">' +
        '<h3 class="text-headline-md text-on-surface mb-xs flex items-center gap-sm"><span class="material-symbols-outlined text-primary">biotech</span>Tahap Diagnosis</h3>' +
        '<p class="text-label-sm text-muted mb-md">Pemrosesan keempat komponen keputusan sebelum masuk decision engine. Aturannya tersimpan di rules ' + esc(res.rule_version || '') + '.</p>' +
        '<ul class="space-y-sm">' + diagRows + '</ul></div>'
      : '') +

    '<h3 class="text-headline-md text-on-surface mb-md">Output 6 Aspek MarCom</h3>' +
    '<div class="grid grid-cols-1 lg:grid-cols-2 gap-md mb-lg">' +
      aspect('campaign', 'Aspek 1', 'Message Strategy',
        '<p class="text-label-sm text-muted mb-xs font-semibold">Pesan Kunci</p>' + bullets(listOf(ms.key_messages), 'chat_bubble') +
        '<p class="text-label-sm text-muted mt-md mb-xs font-semibold">Manfaat Utama</p>' + bullets(listOf(ms.main_benefits), 'favorite') +
        (ms.communicative_approach ? '<p class="text-label-sm text-muted mt-md mb-xs font-semibold">Pendekatan Komunikasi</p><p class="text-body-lg text-on-surface-variant">' + esc(ms.communicative_approach) + '</p>' : '')) +
      aspect('hub', 'Aspek 2', 'Channel', bullets(listOf(marcom.channels), 'podcasts')) +
      aspect('celebration', 'Aspek 3', 'Activation', bullets(listOf(marcom.activations), 'bolt')) +
      aspect('handshake', 'Aspek 4', 'Partnership', bullets(listOf(marcom.partnerships), 'diversity_3')) +
      aspect('priority_high', 'Aspek 5', 'Priority Level',
        '<span class="inline-block px-md py-xs rounded-full text-body-lg font-semibold ' + prioCls(marcom.priority_level) + '">' + esc(titleCase(marcom.priority_level)) + '</span>' +
        '<p class="text-body-lg text-on-surface-variant mt-md">Tingkat urgensi pelaksanaan intervensi berdasarkan hambatan, kesiapan lembaga, dan anggaran.</p>') +
      aspect('monitoring', 'Aspek 6', 'Monitoring &amp; Measurement', bullets(listOf(marcom.monitoring), 'query_stats')) +
    '</div>' +

    '<div class="bg-surface rounded-xl border border-outline-variant shadow-sm mb-lg overflow-hidden">' +
      '<button id="r-trace" class="w-full px-lg py-md flex justify-between items-center hover:bg-surface-container-low transition-colors">' +
      '<span class="text-headline-md text-on-surface">Kenapa rekomendasi ini muncul?</span>' +
      '<span class="material-symbols-outlined transition-transform duration-200">expand_more</span></button>' +
      '<div class="hidden px-lg py-md border-t border-outline-variant bg-surface-bright">' +
      '<ul class="space-y-sm">' + trace + '</ul>' +
      '<p class="text-label-sm text-muted mt-md">Versi rules: ' + esc(res.rule_version || '-') + ' · Dibuat ' + fmtDate(r.created_at) + '</p></div>' +
    '</div>' +

    '<div class="bg-surface rounded-xl border border-outline-variant p-lg shadow-sm mb-lg no-print">' +
      '<h3 class="text-headline-md text-on-surface mb-xs">Learning Loop — Catat Hasil Lapangan</h3>' +
      '<p class="text-label-sm text-muted mb-md">Seberapa efektif rekomendasi ini setelah dijalankan? Skor Anda menjadi bahan evaluasi rules.</p>' +
      '<form id="f-feedback" class="grid grid-cols-1 md:grid-cols-[8rem,1fr,auto] gap-md items-end">' +
      '<label class="block"><span class="text-label-sm text-on-surface font-semibold">Skor (1-5)</span>' +
      '<select name="score" class="mt-xs w-full px-md py-sm rounded-lg border border-outline-variant bg-surface-container-lowest text-body-lg outline-none focus:border-primary">' +
      [1, 2, 3, 4, 5].map((n) => '<option value="' + n + '"' + (n === 4 ? ' selected' : '') + '>' + n + '</option>').join('') + '</select></label>' +
      '<label class="block"><span class="text-label-sm text-on-surface font-semibold">Catatan</span>' +
      '<input name="notes" maxlength="500" placeholder="Misal: partisipasi tinggi, tetapi pasokan sempat kosong" class="mt-xs w-full px-md py-sm rounded-lg border border-outline-variant bg-surface-container-lowest text-body-lg outline-none focus:border-primary"></label>' +
      '<button class="bg-secondary text-on-secondary px-xl py-sm rounded-full hover:opacity-90 transition-opacity shadow-sm">Simpan</button>' +
      '</form></div>' +

    '<div class="flex flex-wrap items-center gap-md pt-md border-t border-outline-variant no-print">' +
      '<button id="r-print" class="bg-surface text-primary text-headline-md px-lg py-sm rounded-full border border-outline hover:bg-surface-container-low transition-colors shadow-sm flex items-center gap-xs"><span class="material-symbols-outlined">print</span>Cetak</button>' +
      '<button id="r-json" class="bg-surface text-primary text-headline-md px-lg py-sm rounded-full border border-outline hover:bg-surface-container-low transition-colors shadow-sm flex items-center gap-xs"><span class="material-symbols-outlined">download</span>Unduh JSON</button>' +
      '<a href="#/wizard" class="bg-surface text-primary text-headline-md px-lg py-sm rounded-full border border-outline hover:bg-surface-container-low transition-colors shadow-sm flex items-center gap-xs"><span class="material-symbols-outlined">edit</span>Diagnosis Baru</a>' +
      '<a href="#/riwayat" class="bg-secondary text-on-secondary text-headline-md px-lg py-sm rounded-full hover:opacity-90 transition-opacity shadow-sm flex items-center gap-xs ml-auto"><span class="material-symbols-outlined">history</span>Riwayat</a>' +
    '</div>';

  return { title: 'Hasil Rekomendasi', subtitle: esc(r.region || ''), body };
}

function bindResult(id) {
  const tr = document.getElementById('r-trace');
  if (tr) tr.onclick = () => {
    tr.nextElementSibling.classList.toggle('hidden');
    tr.querySelector('.material-symbols-outlined').classList.toggle('rotate-180');
  };
  const p = document.getElementById('r-print');
  if (p) p.onclick = () => {
    api('/api/recommendations/' + encodeURIComponent(id) + '/export-log', { method: 'POST' }).catch(() => {});
    window.print();
  };
  const j = document.getElementById('r-json');
  if (j) j.onclick = () => {
    api('/api/recommendations/' + encodeURIComponent(id) + '/export-log', { method: 'POST' }).catch(() => {});
    const blob = new Blob([JSON.stringify(RESULT_CACHE, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'rekomendasi-' + id + '.json';
    a.click();
    URL.revokeObjectURL(a.href);
  };
  const f = document.getElementById('f-feedback');
  if (f) f.onsubmit = async (e) => {
    e.preventDefault();
    const fd = new FormData(f);
    try {
      await api('/api/recommendations/' + encodeURIComponent(id) + '/feedback', {
        method: 'POST',
        json: { score: parseInt(fd.get('score'), 10), notes: fd.get('notes') || '' },
      });
      toast('Feedback tersimpan ke Learning Loop');
      f.reset();
    } catch (err) { toast(err.message, 'err'); }
  };
}

// ---------------------------------------------------------------------------
// Riwayat
// ---------------------------------------------------------------------------
async function pageRiwayat() {
  const list = await api('/api/recommendations?limit=100');
  const rows = list.map((r) =>
    '<li><a href="#/hasil/' + encodeURIComponent(r.id) + '" class="p-md rounded-lg border border-surface-variant bg-surface-bright hover:border-primary transition-colors flex justify-between items-center gap-md">' +
      '<span class="flex items-center gap-md min-w-0">' +
        '<span class="bg-primary-container text-on-primary-container p-sm rounded-full flex items-center justify-center"><span class="material-symbols-outlined text-[18px]">auto_awesome</span></span>' +
        '<span class="min-w-0"><span class="block text-body-lg font-semibold text-on-surface truncate">' + esc(r.intervention || '') + '</span>' +
        '<span class="block text-label-sm text-muted truncate">' + esc(r.region || '-') + ' · ' + esc(r.created_by || '-') + ' · ' + fmtDate(r.created_at) + '</span></span>' +
      '</span>' +
      '<span class="flex items-center gap-sm shrink-0">' +
        '<span class="px-sm py-xs rounded-full text-label-sm font-semibold ' + prioCls(r.priority_level) + '">' + esc(r.priority_level || '-') + '</span>' +
        '<span class="text-body-lg font-semibold text-on-surface hidden sm:inline">' + (r.confidence != null ? Math.round(r.confidence * 100) + '%' : '') + '</span>' +
        '<span class="material-symbols-outlined text-outline">chevron_right</span>' +
      '</span></a></li>').join('') ||
    '<li class="p-md text-muted text-body-lg text-center">Belum ada riwayat rekomendasi.</li>';

  return {
    title: 'Riwayat Rekomendasi',
    subtitle: list.length + ' rekomendasi tersimpan',
    body: '<div class="bg-surface rounded-xl border border-outline-variant p-lg shadow-sm"><ul class="space-y-sm">' + rows + '</ul></div>',
  };
}

// ---------------------------------------------------------------------------
// Learning Loop
// ---------------------------------------------------------------------------
async function pageLearning() {
  const d = await api('/api/system/learning');
  const rows = (d.items || []).map((i) =>
    '<li class="p-md rounded-lg border border-surface-variant bg-surface-bright flex justify-between items-start gap-md">' +
    '<div class="min-w-0"><span class="block text-body-lg font-semibold text-on-surface">' + esc(titleCase(i.intervention) || 'Feedback') + '</span>' +
    '<span class="block text-label-sm text-muted">' + esc(i.notes || '-') + '</span></div>' +
    '<div class="text-right shrink-0"><span class="text-display-lg text-primary font-bold">' + esc(i.score ?? '-') + '<span class="text-label-sm text-muted">/5</span></span>' +
    '<div class="text-label-sm text-muted">' + fmtDate(i.created_at) + '</div></div></li>').join('') ||
    '<li class="p-md text-muted text-body-lg text-center">Belum ada feedback lapangan. Isi dari halaman detail rekomendasi.</li>';

  const avgPct = d.avg != null ? Math.round((d.avg / 5) * 100) : 0;
  return {
    title: 'Learning Loop',
    subtitle: 'Umpan balik lapangan sebagai bahan evaluasi rules',
    body:
      '<div class="bg-surface rounded-xl border border-outline-variant p-lg shadow-sm mb-lg">' +
      '<p class="text-body-lg text-on-surface-variant">Rata-rata skor efektivitas: ' +
      '<span class="text-display-lg text-primary font-bold">' + (d.avg ?? '-') + '</span> / 5</p>' +
      '<div class="meter mt-md"><i style="width:' + avgPct + '%"></i></div>' +
      '<p class="text-label-sm text-muted mt-xs">Digunakan sebagai pengetahuan untuk keputusan berikutnya.</p></div>' +
      '<div class="bg-surface rounded-xl border border-outline-variant p-lg shadow-sm"><ul class="space-y-sm">' + rows + '</ul></div>',
  };
}

// ---------------------------------------------------------------------------
// Master Data
// ---------------------------------------------------------------------------
async function pageMaster() {
  const [regions, commodities] = await Promise.all([api('/api/master/regions'), api('/api/master/commodities')]);
  const isAdmin = (store.user() || {}).role === 'admin';
  const inputCls = 'flex-1 min-w-0 px-md py-sm rounded-lg border border-outline-variant bg-surface-container-lowest text-body-lg text-on-surface focus:border-primary outline-none';
  const note = '<p class="text-label-sm text-muted">Penambahan data master hanya tersedia untuk peran <strong>admin</strong>.</p>';

  const body =
    '<div class="grid grid-cols-1 md:grid-cols-2 gap-lg">' +
      '<div class="bg-surface rounded-xl border border-outline-variant p-lg shadow-sm">' +
        '<h2 class="text-headline-md text-on-surface mb-md flex items-center gap-xs"><span class="material-symbols-outlined text-primary">location_on</span>Wilayah (' + regions.length + ')</h2>' +
        '<ul class="space-y-sm mb-lg">' + (regions.map((r) =>
          '<li class="p-md rounded-lg border border-surface-variant flex justify-between gap-md"><span class="text-body-lg text-on-surface">' + esc(r.name) + '</span>' +
          '<span class="text-label-sm text-muted">' + esc(r.province) + '</span></li>').join('') ||
          '<li class="p-md text-muted text-body-lg text-center">Belum ada wilayah.</li>') + '</ul>' +
        (isAdmin
          ? '<form id="m-reg" class="flex flex-wrap gap-sm"><input name="name" placeholder="Nama wilayah" required class="' + inputCls + '">' +
            '<input name="province" placeholder="Provinsi" required class="' + inputCls + '">' +
            '<button class="bg-primary text-on-primary px-lg py-sm rounded-full hover:bg-surface-tint transition-colors">Tambah</button></form>'
          : note) +
      '</div>' +
      '<div class="bg-surface rounded-xl border border-outline-variant p-lg shadow-sm">' +
        '<h2 class="text-headline-md text-on-surface mb-md flex items-center gap-xs"><span class="material-symbols-outlined text-primary">set_meal</span>Komoditas (' + commodities.length + ')</h2>' +
        '<ul class="space-y-sm mb-lg">' + (commodities.map((c) =>
          '<li class="p-md rounded-lg border border-surface-variant flex justify-between gap-md"><span class="text-body-lg text-on-surface">' + esc(c.name) + '</span>' +
          '<span class="text-label-sm text-muted">' + esc(c.unit) + '</span></li>').join('') ||
          '<li class="p-md text-muted text-body-lg text-center">Belum ada komoditas.</li>') + '</ul>' +
        (isAdmin
          ? '<form id="m-com" class="flex flex-wrap gap-sm"><input name="name" placeholder="Nama komoditas" required class="' + inputCls + '">' +
            '<input name="unit" value="kg" placeholder="Satuan" required class="w-24 px-md py-sm rounded-lg border border-outline-variant bg-surface-container-lowest text-body-lg text-on-surface focus:border-primary outline-none">' +
            '<button class="bg-primary text-on-primary px-lg py-sm rounded-full hover:bg-surface-tint transition-colors">Tambah</button></form>'
          : note) +
      '</div>' +
    '</div>';

  return { title: 'Master Data', subtitle: 'Wilayah & komoditas acuan', body };
}

function bindMaster() {
  const fr = document.getElementById('m-reg');
  if (fr) fr.onsubmit = async (e) => {
    e.preventDefault();
    try { await api('/api/master/regions', { method: 'POST', json: Object.fromEntries(new FormData(fr).entries()) }); toast('Wilayah ditambah'); render(); }
    catch (err) { toast(err.message, 'err'); }
  };
  const fc = document.getElementById('m-com');
  if (fc) fc.onsubmit = async (e) => {
    e.preventDefault();
    try { await api('/api/master/commodities', { method: 'POST', json: Object.fromEntries(new FormData(fc).entries()) }); toast('Komoditas ditambah'); render(); }
    catch (err) { toast(err.message, 'err'); }
  };
}

// ---------------------------------------------------------------------------
// Audit Log
// ---------------------------------------------------------------------------
async function pageAudit() {
  const logs = await api('/api/system/audit?limit=100');
  const rows = logs.map((l) =>
    '<tr class="border-b border-outline-variant last:border-0">' +
    '<td class="py-sm px-lg text-label-sm text-muted whitespace-nowrap">' + fmtDate(l.created_at) + '</td>' +
    '<td class="py-sm px-lg text-body-lg text-on-surface">' + esc(l.actor) + '</td>' +
    '<td class="py-sm px-lg"><span class="px-sm py-xs rounded-full text-label-sm bg-surface-container text-on-surface whitespace-nowrap">' + esc(l.action) + '</span></td>' +
    '<td class="py-sm px-lg text-body-lg text-muted">' + esc(l.detail) + '</td></tr>').join('') ||
    '<tr><td colspan="4" class="py-lg text-center text-muted text-body-lg">Belum ada jejak audit.</td></tr>';

  return {
    title: 'Audit Log',
    subtitle: logs.length + ' catatan terakhir',
    body: '<div class="bg-surface rounded-xl border border-outline-variant shadow-sm overflow-x-auto"><table class="w-full min-w-[44rem]"><thead>' +
      '<tr class="border-b border-outline-variant"><th class="text-left py-sm px-lg text-label-sm text-muted">Waktu</th>' +
      '<th class="text-left py-sm px-lg text-label-sm text-muted">Aktor</th>' +
      '<th class="text-left py-sm px-lg text-label-sm text-muted">Aksi</th>' +
      '<th class="text-left py-sm px-lg text-label-sm text-muted">Detail</th></tr></thead><tbody>' + rows + '</tbody></table></div>',
  };
}

// ---------------------------------------------------------------------------
// Users
// ---------------------------------------------------------------------------
async function pageUsers() {
  const users = await api('/api/auth/users');
  const inputCls = 'mt-xs w-full px-md py-sm rounded-lg border border-outline-variant bg-surface-container-lowest text-body-lg text-on-surface focus:border-primary outline-none';
  const body =
    '<div class="bg-surface rounded-xl border border-outline-variant p-lg shadow-sm mb-lg"><ul class="space-y-sm">' +
    users.map((u) =>
      '<li class="p-md rounded-lg border border-surface-variant flex justify-between items-center gap-md">' +
      '<div class="min-w-0"><span class="text-body-lg font-semibold text-on-surface">' + esc(u.full_name || u.username) + '</span>' +
      '<span class="text-label-sm text-muted ml-sm">@' + esc(u.username) + '</span></div>' +
      '<span class="px-sm py-xs rounded-full text-label-sm bg-primary-container text-on-primary-container font-semibold shrink-0">' + esc(u.role) + '</span></li>').join('') +
    '</ul></div>' +
    '<div class="bg-surface rounded-xl border border-outline-variant p-lg shadow-sm">' +
    '<h2 class="text-headline-md text-on-surface mb-md">Tambah User</h2>' +
    '<form id="u-form" class="grid grid-cols-1 md:grid-cols-2 gap-md">' +
    '<label><span class="text-label-sm text-on-surface font-semibold">Username</span><input name="username" required class="' + inputCls + '"></label>' +
    '<label><span class="text-label-sm text-on-surface font-semibold">Nama Tampilan</span><input name="full_name" required class="' + inputCls + '"></label>' +
    '<label><span class="text-label-sm text-on-surface font-semibold">Role</span><select name="role" class="' + inputCls + '">' +
    ['admin', 'manager', 'operator', 'analyst', 'viewer'].map((r) => '<option>' + r + '</option>').join('') + '</select></label>' +
    '<label><span class="text-label-sm text-on-surface font-semibold">Password</span><input name="password" type="password" minlength="6" required class="' + inputCls + '"></label>' +
    '<div class="md:col-span-2"><button class="bg-primary text-on-primary text-headline-md py-sm px-xl rounded-full hover:bg-surface-tint transition-colors shadow-sm">Simpan</button></div>' +
    '</form></div>';

  return { title: 'Manajemen User', subtitle: users.length + ' akun terdaftar', body };
}

function bindUsers() {
  const f = document.getElementById('u-form');
  if (f) f.onsubmit = async (e) => {
    e.preventDefault();
    try { await api('/api/auth/users', { method: 'POST', json: Object.fromEntries(new FormData(f).entries()) }); toast('User dibuat'); render(); }
    catch (err) { toast(err.message, 'err'); }
  };
}

// ---------------------------------------------------------------------------
// Router
// ---------------------------------------------------------------------------
const ROUTES = {
  '#/dashboard': { page: pageDashboard, roles: ['admin', 'manager', 'operator', 'analyst', 'viewer'] },
  '#/wizard': { page: pageWizard, bind: bindWizard, roles: ['admin', 'manager', 'operator', 'analyst'] },
  '#/riwayat': { page: pageRiwayat, roles: ['admin', 'manager', 'operator', 'analyst', 'viewer'] },
  '#/learning': { page: pageLearning, roles: ['admin', 'manager', 'analyst'] },
  '#/master': { page: pageMaster, bind: bindMaster, roles: ['admin', 'manager'] },
  '#/audit': { page: pageAudit, roles: ['admin', 'manager'] },
  '#/users': { page: pageUsers, bind: bindUsers, roles: ['admin'] },
};

/** Set true sebelum render() bila posisi scroll harus dipertahankan. */
let KEEP_SCROLL = false;

/** Tampilkan halaman lengkap dengan sidebar, lalu pasang handler-nya. */
function mount(page, bind) {
  const y = window.scrollY;
  app.innerHTML = shell(page);
  document.title = (page.title ? page.title + ' · ' : '') + 'DSS GEMARIKAN';
  bindShell();
  if (bind) bind();
  if (KEEP_SCROLL) { window.scrollTo(0, y); KEEP_SCROLL = false; } else { window.scrollTo(0, 0); }
}

async function render() {
  const user = store.user();
  const hash = location.hash || '#/dashboard';

  if (!user || !store.token()) { document.title = 'Masuk · DSS GEMARIKAN'; renderLogin(); return; }
  if (hash === '#/login' || hash === '#/') { location.hash = '#/dashboard'; return; }

  try {
    if (hash.startsWith('#/hasil/')) {
      const id = decodeURIComponent(hash.split('/')[2] || '');
      mount(await pageResult(id), () => bindResult(id));
      return;
    }

    const route = ROUTES[hash] || ROUTES['#/dashboard'];
    if (!route.roles.includes(user.role)) {
      mount({
        title: 'Akses Ditolak',
        body: '<div class="bg-surface rounded-xl p-xxl border border-outline-variant text-center">' +
          '<span class="material-symbols-outlined text-danger text-5xl">lock</span>' +
          '<h2 class="text-display-lg text-on-surface mt-md mb-sm">403</h2>' +
          '<p class="text-body-lg text-muted">Halaman ini tidak tersedia untuk peran <strong>' + esc(user.role) + '</strong>.</p>' +
          '<a href="#/dashboard" class="text-primary font-semibold mt-lg inline-block">← Kembali ke dashboard</a></div>',
      });
      return;
    }
    mount(await route.page(), route.bind);
  } catch (e) {
    mount({
      title: 'Terjadi Kesalahan',
      body: '<div class="bg-surface rounded-xl p-xxl border border-outline-variant text-center">' +
        '<span class="material-symbols-outlined text-danger text-5xl">error</span>' +
        '<h2 class="text-display-lg text-on-surface mt-md mb-sm">Terjadi kesalahan</h2>' +
        '<p class="text-body-lg text-danger mb-lg">' + esc(e.message) + '</p>' +
        '<a href="#/dashboard" class="text-primary font-semibold">← Kembali ke dashboard</a></div>',
    });
  }
}

window.addEventListener('hashchange', render);
render();

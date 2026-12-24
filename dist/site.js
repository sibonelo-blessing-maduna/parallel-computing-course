// Progress lives in this browser only. YouTube is contacted only after the viewer presses play.
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d } catch { return d } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)) } catch {} },
};
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];

function paint() {
  const seen = new Set(store.get('watched', []));
  $$('[data-id]').forEach(x => x.classList.toggle('seen', seen.has(x.dataset.id)));
  $$('.done').forEach(x => {
    const ids = x.dataset.ids.split(' '), n = ids.filter(i => seen.has(i)).length;
    x.textContent = n ? (n === ids.length ? 'all watched' : `${n} watched`) : '';
  });
}
function mark(id, on) {
  const seen = new Set(store.get('watched', []));
  on ? seen.add(id) : seen.delete(id);
  store.set('watched', [...seen]);
  paint();
}

// Google Analytics loads only if a Measurement ID was built in and the visitor said yes. Until then nothing is sent.
const GA = $('meta[name=analytics]')?.content;
let track = () => {};
function startAnalytics() {
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { dataLayer.push(arguments); };
  gtag('consent', 'default', { analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
  gtag('js', new Date());
  gtag('config', GA, { allow_google_signals: false, allow_ad_personalization_signals: false });
  const s = document.createElement('script');
  s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA;
  document.head.append(s);
  track = (name, data) => gtag('event', name, data);
}
function askAnalytics() {
  $('#consent')?.remove();
  const box = document.createElement('section');
  box.id = 'consent'; box.setAttribute('aria-label', 'Analytics choice');
  box.innerHTML = '<p>May we count your visit? Google Analytics uses cookies to show which chapters get watched and for how long. No ads.</p><div><button type="button" class="quiet" data-say="no">No thanks</button><button type="button" class="quiet" data-say="yes">Allow</button></div>';
  box.addEventListener('click', ev => {
    const say = ev.target.dataset.say;
    if (!say) return;
    const before = store.get('analytics', null);
    store.set('analytics', say); box.remove();
    if (say === 'yes' && before !== 'yes') startAnalytics();
    if (say === 'no' && before === 'yes') {
      const host = location.hostname, up = host.split('.').slice(-2).join('.');
      for (const c of document.cookie.split('; ').map(x => x.split('=')[0]).filter(x => x.startsWith('_ga')))
        for (const d of ['', `;domain=${host}`, `;domain=.${host}`, `;domain=.${up}`]) document.cookie = `${c}=;path=/;max-age=0${d}`;
      location.reload();
    }
  });
  document.body.append(box);
}
function analytics() {
  if (!GA) return;
  $('#choices').addEventListener('click', askAnalytics);
  const said = store.get('analytics', null);
  if (said === 'yes') startAnalytics(); else if (said !== 'no') askAnalytics();
}

function home() {
  const last = store.get('last', null), start = $('#start');
  if (last && /^\/lecture-\d+\/[\w-]+\/$/.test(last.path)) { start.href = last.path; start.textContent = `Continue: ${last.title}`; }
  const q = $('#q');
  const filter = () => {
    const words = q.value.toLowerCase().split(/\s+/).filter(Boolean);
    let n = 0;
    $$('li[data-find]').forEach(li => { const hit = words.every(w => li.dataset.find.includes(w)); li.hidden = !hit; n += hit; });
    $$('.lecture').forEach(a => { a.hidden = !$('li:not([hidden])', a); });
    $$('.part').forEach(p => { p.hidden = !$('.lecture:not([hidden])', p); });
    $('#found').textContent = !words.length ? '' : n ? `${n} chapter${n > 1 ? 's' : ''}` : 'No chapter covers that. Try a shorter word.';
  };
  q.addEventListener('input', filter);
  filter();
}

function watch(root) {
  const id = root.dataset.video, buttons = $$('.sections button'), markBtn = $('#mark');
  let player, ready = false, wanted = null, timer, last = -1;
  const showMark = () => {
    const on = store.get('watched', []).includes(id);
    markBtn.setAttribute('aria-pressed', on);
    markBtn.textContent = on ? 'Watched ✓' : 'Mark as watched';
  };
  markBtn.addEventListener('click', () => { mark(id, markBtn.getAttribute('aria-pressed') !== 'true'); showMark(); });
  showMark();

  // Share of the chapter reached. Jumping ahead counts, so read these as "got as far as", not minutes watched.
  const about = { chapter: `${root.dataset.chapter} ${root.dataset.title}` }, reached = new Set();
  const progress = share => { for (const p of [25, 50, 75]) if (share >= p && !reached.has(p)) { reached.add(p); track('chapter_progress', { ...about, percent: p }); } };

  const tick = () => {
    const t = player.getCurrentTime();
    progress(t / player.getDuration() * 100);
    let now = -1;
    buttons.forEach((b, i) => {
      const a = +b.dataset.t, z = +b.dataset.end;
      if (t >= a) now = i;
      b.style.setProperty('--p', Math.max(0, Math.min(100, (t - a) / (z - a) * 100)) + '%');
    });
    if (now !== last) {
      last = now;
      buttons.forEach((b, i) => { b.classList.toggle('now', i === now); i === now ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current'); });
      const list = $('.sections ol'), li = buttons[now]?.parentElement;
      if (li) list.scrollTop = li.offsetTop - list.offsetTop - list.clientHeight / 3;
    }
    const all = store.get('at', {}); all[id] = Math.floor(t); store.set('at', all);
  };
  const state = ev => {
    clearInterval(timer);
    if (ev.data === 1) { if (!reached.has(0)) { reached.add(0); track('chapter_start', about); } store.set('last', { path: location.pathname, title: root.dataset.title }); timer = setInterval(tick, 500); }
    if (ev.data === 0) {
      if (!reached.has(100)) { reached.add(100); track('chapter_complete', about); }
      mark(id, true); showMark();
      const all = store.get('at', {}); delete all[id]; store.set('at', all);
      $('.pager .next')?.classList.add('up');
    }
  };
  const create = () => {
    const box = document.createElement('div'), asked = wanted;
    $('#screen').replaceChildren(box);
    player = new YT.Player(box, {
      videoId: id, host: 'https://www.youtube-nocookie.com', width: '100%', height: '100%',
      playerVars: { autoplay: 1, rel: 0, playsinline: 1, start: Math.floor(wanted), origin: location.origin },
      events: { onReady: ev => { ready = true; if (wanted !== asked) ev.target.seekTo(wanted, true); }, onStateChange: state },
    });
  };
  const play = t => {
    if (ready) { player.seekTo(t, true); player.playVideo(); return; }
    const first = wanted === null;
    wanted = t;
    if (!first) return;
    window.onYouTubeIframeAPIReady = create;
    const s = document.createElement('script');
    s.src = 'https://www.youtube.com/iframe_api';
    s.onerror = () => { location.href = `https://www.youtube.com/watch?v=${id}&t=${Math.floor(wanted)}s`; };
    document.head.append(s);
  };
  $('#play').addEventListener('click', ev => {
    if (ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
    ev.preventDefault();
    play(store.get('at', {})[id] || 0);
  });
  $$('button[data-t]').forEach(b => b.addEventListener('click', () => {
    play(+b.dataset.t);
    if (b.closest('.asks, .book') || innerWidth <= 960) $('#screen').scrollIntoView({ block: 'start' });
  }));
}

// Back returns to the page the visitor came from, at the same scroll position. Its href (the parent page) is the fallback.
$$('.back').forEach(a => a.addEventListener('click', ev => {
  if (ev.ctrlKey || ev.metaKey || ev.shiftKey || !document.referrer.startsWith(location.origin + '/') || history.length < 2) return;
  ev.preventDefault();
  history.back();
}));

analytics();
paint();
if ($('#start')) home();
if ($('.watch')) watch($('.watch'));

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

  const tick = () => {
    const t = player.getCurrentTime();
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
    if (ev.data === 1) { store.set('last', { path: location.pathname, title: root.dataset.title }); timer = setInterval(tick, 500); }
    if (ev.data === 0) {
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
    if (b.closest('.asks') || innerWidth <= 960) $('#screen').scrollIntoView({ block: 'start' });
  }));
}

// Back returns to the page the visitor came from, at the same scroll position. Its href (the parent page) is the fallback.
$$('.back').forEach(a => a.addEventListener('click', ev => {
  if (ev.ctrlKey || ev.metaKey || ev.shiftKey || !document.referrer.startsWith(location.origin + '/') || history.length < 2) return;
  ev.preventDefault();
  history.back();
}));

paint();
if ($('#start')) home();
if ($('.watch')) watch($('.watch'));

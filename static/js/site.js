/* TruthGrid site behaviour. Vanilla JS, no dependencies. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------- Theme ---------- */
  var root = document.documentElement;
  var themeBtn = $('[data-theme-toggle]');
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      var next = root.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
      root.setAttribute('data-theme', next);
      var meta = $('meta[name="theme-color"]');
      if (meta) meta.setAttribute('content', next === 'light' ? '#faf7ef' : '#0a0a0a');
      try { localStorage.setItem('tg-theme', next); } catch (e) {}
    });
  }
  if (root.getAttribute('data-theme') === 'light') {
    var m = $('meta[name="theme-color"]'); if (m) m.setAttribute('content', '#faf7ef');
  }

  /* ---------- Mobile nav ---------- */
  var navBtn = $('[data-nav-toggle]'), nav = $('#main-nav');
  if (navBtn && nav) {
    navBtn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      navBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  /* ---------- Dialog helpers ---------- */
  function openDialog(d) {
    if (typeof d.showModal === 'function') d.showModal(); else d.setAttribute('open', '');
  }
  function closeDialog(d) {
    if (typeof d.close === 'function') d.close(); else d.removeAttribute('open');
  }
  $$('dialog').forEach(function (d) {
    d.addEventListener('click', function (e) { if (e.target === d) closeDialog(d); }); // backdrop click
  });

  /* ---------- Video player ---------- */
  var player = $('#player');
  if (player) {
    var frame = $('#player-frame'), ptitle = $('#player-title'), pyt = $('#player-yt');
    player.addEventListener('close', function () { frame.innerHTML = ''; });
    $$('[data-dialog-close]', player).forEach(function (b) { b.addEventListener('click', function () { closeDialog(player); frame.innerHTML = ''; }); });
    document.addEventListener('click', function (e) {
      var card = e.target.closest ? e.target.closest('[data-video]') : null;
      if (!card || e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1) return;
      e.preventDefault();
      var id = card.getAttribute('data-video');
      var short = card.getAttribute('data-short') === '1';
      player.classList.toggle('wide', !short);
      frame.innerHTML = '';
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=1&rel=0&playsinline=1';
      f.title = card.getAttribute('data-title') || 'Video';
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      f.setAttribute('allowfullscreen', '');
      frame.appendChild(f);
      ptitle.textContent = card.getAttribute('data-title') || '';
      pyt.href = card.href;
      openDialog(player);
    });
  }

  /* ---------- Search ---------- */
  var sdlg = $('#search'), sin = $('#search-input'), sres = $('#search-results');
  var index = null, loading = false;
  function loadIndex(cb) {
    if (index) return cb();
    if (loading) return;
    loading = true;
    fetch('/search-index.json').then(function (r) { return r.json(); })
      .then(function (j) { index = j; loading = false; cb(); })
      .catch(function () { index = []; loading = false; cb(); });
  }
  function esc(s) { var d = document.createElement('div'); d.textContent = s; return d.innerHTML; }
  function runSearch() {
    var q = sin.value.trim().toLowerCase();
    if (!q) { sres.innerHTML = ''; return; }
    var terms = q.split(/\s+/);
    var hits = (index || []).filter(function (it) {
      var hay = (it.t + ' ' + (it.s || '')).toLowerCase();
      return terms.every(function (t) { return hay.indexOf(t) !== -1; });
    }).slice(0, 25);
    if (!hits.length) { sres.innerHTML = '<li><a href="#" tabindex="-1">No results for “' + esc(sin.value.trim()) + '”.</a></li>'; return; }
    sres.innerHTML = hits.map(function (it) {
      var ext = it.u.indexOf('http') === 0;
      return '<li><a href="' + esc(it.u) + '"' + (ext ? ' target="_blank" rel="noopener"' : '') + '><span class="k">' + esc(it.k) + '</span>' + esc(it.t) +
        (it.s ? '<small>' + esc(it.s.slice(0, 120)) + '</small>' : '') + '</a></li>';
    }).join('');
  }
  $$('[data-search-open]').forEach(function (b) {
    b.addEventListener('click', function () {
      openDialog(sdlg); sin.focus(); loadIndex(runSearch);
    });
  });
  if (sin) sin.addEventListener('input', function () { loadIndex(runSearch); });
  document.addEventListener('keydown', function (e) {
    var tag = (document.activeElement && document.activeElement.tagName) || '';
    if (e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test(tag) && sdlg) {
      e.preventDefault(); openDialog(sdlg); sin.focus(); loadIndex(runSearch);
    }
  });

  /* ---------- News category filter ---------- */
  var filters = $$('.filter');
  if (filters.length) {
    var cards = $$('#article-list .acard'), none = $('#no-match');
    var apply = function (cat) {
      var shown = 0;
      cards.forEach(function (c) {
        var show = cat === 'all' || c.getAttribute('data-cat') === cat;
        c.hidden = !show; if (show) shown++;
      });
      filters.forEach(function (f) { f.setAttribute('aria-pressed', f.getAttribute('data-filter') === cat ? 'true' : 'false'); });
      if (none) none.hidden = shown !== 0;
    };
    filters.forEach(function (f) {
      f.addEventListener('click', function () {
        var c = f.getAttribute('data-filter');
        apply(c);
        history.replaceState(null, '', c === 'all' ? location.pathname : '#' + c);
      });
    });
    var h = location.hash.replace('#', '');
    if (h && filters.some(function (f) { return f.getAttribute('data-filter') === h; })) apply(h);
  }

  /* ---------- Forms ---------- */
  function setMsg(form, text, ok) {
    var m = $('.form-msg', form) || $('.form-msg', form.parentNode);
    if (!m) return;
    m.textContent = text; m.className = 'form-msg ' + (ok ? 'ok' : 'err');
  }
  function validEmail(v) { return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v); }

  // Newsletter
  $$('form[data-newsletter]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var email = form.elements.email.value.trim();
      if (!validEmail(email)) return setMsg(form, 'Please enter a valid email address.', false);
      var endpoint = form.getAttribute('data-endpoint');
      if (!endpoint) return setMsg(form, 'The newsletter is launching soon. Follow us on YouTube and X in the meantime.', false);
      var body = new FormData(); body.append('email', email);
      fetch(endpoint, { method: 'POST', body: body, mode: 'no-cors' })
        .then(function () { form.reset(); setMsg(form, 'Thanks! Check your inbox to confirm your subscription.', true); })
        .catch(function () { setMsg(form, 'Something went wrong. Please try again.', false); });
    });
  });

  // Contact
  var contact = $('form[data-contact]');
  if (contact) {
    var topic = new URLSearchParams(location.search).get('topic');
    if (topic && contact.elements.topic.querySelector('option[value="' + topic + '"]')) contact.elements.topic.value = topic;
    contact.addEventListener('submit', function (e) {
      e.preventDefault();
      var f = contact.elements;
      if (f.botcheck && f.botcheck.value) return; // honeypot
      if (!f.name.value.trim() || !validEmail(f.email.value.trim()) || !f.message.value.trim()) {
        return setMsg(contact, 'Please fill in your name, a valid email and a message.', false);
      }
      var endpoint = contact.getAttribute('data-endpoint');
      var email = contact.getAttribute('data-email');
      var topicLabel = f.topic.options[f.topic.selectedIndex].text;
      if (endpoint) {
        var payload = { name: f.name.value.trim(), email: f.email.value.trim(), topic: topicLabel, message: f.message.value.trim(), subject: 'TruthGrid website: ' + topicLabel };
        var key = contact.getAttribute('data-key'); if (key) payload.access_key = key;
        fetch(endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(payload) })
          .then(function (r) { if (!r.ok) throw new Error(); contact.reset(); setMsg(contact, 'Thank you. Your message has been sent.', true); })
          .catch(function () { setMsg(contact, 'Sorry, the message could not be sent. Please try again or reach us on X.', false); });
      } else if (email) {
        // No form service connected: open a Gmail compose window with everything pre-filled.
        var subject = 'TruthGrid website: ' + topicLabel;
        var text = f.message.value.trim();
        var make = function (t) {
          return 'Name: ' + f.name.value.trim() + '\nEmail: ' + f.email.value.trim() + '\nTopic: ' + topicLabel + '\n\n' + t;
        };
        var gmail = function (t) {
          return 'https://mail.google.com/mail/?view=cm&fs=1&to=' + encodeURIComponent(email) +
            '&su=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(make(t));
        };
        while (gmail(text).length > 7500 && text.length > 100) text = text.slice(0, Math.floor(text.length * 0.9));
        var url = gmail(text);
        var win = window.open(url, '_blank', 'noopener');
        if (!win) location.href = url; // popup blocked: continue in this tab
        var m = $('.form-msg', contact);
        m.className = 'form-msg ok';
        m.textContent = 'Gmail is opening in a new tab with your message filled in. Just press Send there. ';
        var alt = document.createElement('a');
        alt.href = 'mailto:' + email + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(make(text));
        alt.textContent = 'Not using Gmail? Open in your email app.';
        m.appendChild(alt);
      } else {
        setMsg(contact, 'The contact form is not connected yet. Please message us on X (@TruthGrid) for now.', false);
      }
    });
  }

  /* ---------- Copy link ---------- */
  $$('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var url = b.getAttribute('data-copy'), label = b.innerHTML;
      var done = function () { b.textContent = 'Copied!'; setTimeout(function () { b.innerHTML = label; }, 1600); };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { window.prompt('Copy this link:', url); });
      else window.prompt('Copy this link:', url);
    });
  });

  /* ---------- UPI amount ---------- */
  var amt = $('#amt'), upi = $('#upi-link');
  if (amt && upi) {
    amt.addEventListener('input', function () {
      var base = upi.getAttribute('data-base'), n = parseInt(amt.value, 10);
      upi.href = n > 0 ? base + '&am=' + n : base;
    });
  }
})();

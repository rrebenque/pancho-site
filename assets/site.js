(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function slug(s) { return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
  var CREDIT = 'Mula kay Pancho Pandesal: facebook.com/PanchoPandesalPH';

  // ---------- personalized cards: redraw the label line ("PARA KAY ...") with the typed name, in the browser only
  var cache = {};
  async function personalized(fig) {
    var input = $('input', fig);
    var name = input ? input.value.trim() : '';
    if (!name) return null;
    var key = fig.dataset.png + '|' + name;
    if (cache[key]) return cache[key];
    var img = new Image();
    img.src = fig.dataset.png;
    await img.decode();
    var c = document.createElement('canvas');
    c.width = img.naturalWidth; c.height = img.naturalHeight;
    var x = c.getContext('2d');
    x.drawImage(img, 0, 0);
    var s = c.width / 1080;
    // cover the old label with plain background from just above it, then write the new one
    x.drawImage(img, 80 * s, 40 * s, 920 * s, 46 * s, 80 * s, 100 * s, 920 * s, 46 * s);
    try { await document.fonts.load('800 26px Nunito'); } catch (e) {}
    var label = /^para\s/i.test(name) ? name : ((/,|\sat\s/i.test(name) ? 'Para kina ' : 'Para kay ') + name);
    x.font = '800 ' + Math.round(26 * s) + 'px Nunito, sans-serif';
    x.fillStyle = fig.dataset.accent;
    x.textBaseline = 'alphabetic';
    x.fillText(label.toUpperCase(), 90 * s, 130 * s, 900 * s);
    var blob = await new Promise(function (r) { c.toBlob(r, 'image/png'); });
    var out = { blob: blob, url: URL.createObjectURL(blob), name: fig.dataset.file + '-' + slug(name) + '.png' };
    cache[key] = out;
    return out;
  }

  $$('figure.card[data-png]').forEach(function (fig) {
    var input = $('input', fig);
    var imgEl = $('img', fig);
    var srcEl = $('source', fig);
    var original = imgEl.src;
    var t;
    if (input) input.addEventListener('input', function () {
      clearTimeout(t);
      t = setTimeout(async function () {
        var p = await personalized(fig);
        if (p) { if (srcEl) srcEl.srcset = p.url; imgEl.src = p.url; }
        else { if (srcEl) srcEl.srcset = original.replace(/\.jpg$/, '.webp'); imgEl.src = original; }
      }, 350);
    });
    var dl = $('[data-dl]', fig);
    if (dl) dl.addEventListener('click', async function (ev) {
      var p = await personalized(fig).catch(function () { return null; });
      if (!p) return;
      ev.preventDefault();
      var a = document.createElement('a'); a.href = p.url; a.download = p.name; document.body.appendChild(a); a.click(); a.remove();
    });
  });

  // ---------- download: "Save as" window on computers that support it, a short notice everywhere else
  var toastEl, toastT;
  function toast(msg) {
    if (!toastEl) { toastEl = document.createElement('div'); toastEl.className = 'toast'; toastEl.setAttribute('role', 'status'); document.body.appendChild(toastEl); }
    toastEl.textContent = msg; toastEl.classList.add('on');
    clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove('on'); }, 7000);
  }
  var ua = navigator.userAgent;
  var inApp = /FBAN|FBAV|FB_IAB|Instagram|Messenger/i.test(ua);
  var iOS = /iPhone|iPad|iPod/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var phone = iOS || /Android/i.test(ua);
  document.addEventListener('click', async function (ev) {
    var link = ev.target.closest && ev.target.closest('a[download]');
    if (!link || link.href.indexOf('blob:') === 0 || link.href.indexOf('data:') === 0) return;
    var name = link.getAttribute('download') || decodeURIComponent(link.pathname.split('/').pop());
    if (window.showSaveFilePicker && !phone && !inApp) {
      ev.preventDefault(); ev.stopPropagation();
      var handle;
      try { handle = await window.showSaveFilePicker({ suggestedName: name }); }
      catch (e) { if (e.name !== 'AbortError') { toast('Hindi mabuksan ang "Save as". Subukan ulit.'); } return; }
      try {
        toast('Sine-save...');
        var fig = link.closest('figure.card[data-png]');
        var p = fig ? await personalized(fig).catch(function () { return null; }) : null;
        var blob = p ? p.blob : await (await fetch(link.href)).blob();
        var w = await handle.createWritable(); await w.write(blob); await w.close();
        toast('Na-save na: ' + handle.name);
      } catch (e) { toast('Hindi na-save. Subukan ulit.'); }
      return;
    }
    if (inApp) toast('Kung walang na-download, i-tap ang ⋯ sa itaas at piliin ang "Open in browser".');
    else if (iOS) toast('Na-download na: nasa Files > Downloads. Para mapunta sa Photos, i-tap ang Share, tapos Save Image.');
    else if (phone) toast('Na-download na. Tingnan sa Downloads o Gallery mo.');
    else toast('Na-download na: ' + name + '. Nasa Downloads folder mo.');
  }, true);

  // ---------- share a file (personalized when a name is set)
  $$('[data-share]').forEach(function (btn) {
    btn.addEventListener('click', async function () {
      var url = btn.getAttribute('data-share');
      var name = url.split('/').pop();
      var type = name.endsWith('.pdf') ? 'application/pdf' : (name.endsWith('.jpg') ? 'image/jpeg' : 'image/png');
      var fig = btn.closest('figure.card[data-png]');
      try {
        var blob;
        var p = fig ? await personalized(fig) : null;
        if (p) { blob = p.blob; name = p.name; type = 'image/png'; } else { blob = await (await fetch(url)).blob(); }
        var file = new File([blob], name, { type: type });
        if (navigator.canShare && navigator.canShare({ files: [file] })) {
          await navigator.share({ files: [file], text: CREDIT });
          return;
        }
        var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); a.remove();
      } catch (e) {
        if (e && e.name === 'AbortError') return;
        var b = document.createElement('a'); b.href = url; b.download = name; document.body.appendChild(b); b.click(); b.remove();
      }
    });
  });

  // ---------- home feature follows the calendar (Manila date); greetings mark today's image
  var now = new Date(Date.now() + 8 * 3600000), md = now.toISOString().slice(5, 10);
  var feats = $$('.feature[data-from]');
  if (feats.length) {
    var pick = feats.filter(function (f) { var a = f.dataset.from, b = f.dataset.to; return a && (a <= b ? md >= a && md <= b : md >= a || md <= b); })[0] || feats[feats.length - 1];
    feats.forEach(function (f) { f.hidden = f !== pick; });
  }
  // seasonal items: in season they lead their list, after it they go to the end
  var moves = [];
  $$('[data-season]').forEach(function (el) {
    var r = el.dataset.season.split(':'), a = r[0], b = r[1];
    moves.push({ el: el, on: a <= b ? md >= a && md <= b : md >= a || md <= b });
  });
  moves.filter(function (m) { return !m.on; }).forEach(function (m) { m.el.parentNode.appendChild(m.el); });
  moves.filter(function (m) { return m.on; }).reverse().forEach(function (m) { m.el.parentNode.insertBefore(m.el, m.el.parentNode.firstChild); });
  $$('figure[data-day="' + now.getUTCDay() + '"]').forEach(function (f) { f.classList.add('today'); });

  // ---------- copy text with credit, page share / copy link
  async function copyText(t) {
    try { await navigator.clipboard.writeText(t); return true; } catch (e) {
      var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); document.execCommand('copy'); a.remove(); return true;
    }
  }
  document.addEventListener('click', async function (ev) {
    var b = ev.target.closest('[data-copy]');
    if (!b) return;
    await copyText(b.getAttribute('data-copy') + '\n— Pancho Pandesal (facebook.com/PanchoPandesalPH)');
    var old = b.textContent; b.textContent = 'Copied!'; setTimeout(function () { b.textContent = old; }, 1600);
  });
  $$('[data-copylink]').forEach(function (b) {
    b.addEventListener('click', async function () {
      await copyText(location.href.split('#')[0]);
      var old = b.textContent; b.textContent = 'Link copied!'; setTimeout(function () { b.textContent = old; }, 1600);
    });
  });
  $$('[data-pageshare]').forEach(function (b) {
    b.addEventListener('click', async function () {
      var url = location.href.split('#')[0];
      if (navigator.share) { try { await navigator.share({ title: document.title, url: url }); return; } catch (e) { if (e.name === 'AbortError') return; } }
      await copyText(url);
      var old = b.textContent; b.textContent = 'Link copied!'; setTimeout(function () { b.textContent = old; }, 1600);
    });
  });
})();

// homepage card finder: choose one or both, then Go
(function () {
  var form = document.querySelector('.finder'); if (!form) return;
  var occ = form.querySelector('#f-okasyon'), who = form.querySelector('#f-kanino'), go = form.querySelector('button');
  function cards(o) { return o && o.dataset.cards ? JSON.parse(o.dataset.cards) : null; }
  function sync() {
    var o = occ.value, map = cards(who.options[who.selectedIndex]);
    // only offer pairs that have a card
    Array.prototype.forEach.call(who.options, function (x) { var m = cards(x); x.disabled = !!(o && m && !m[o]); });
    Array.prototype.forEach.call(occ.options, function (x) { x.disabled = !!(x.value && map && !map[x.value]); });
    go.disabled = !(occ.value || who.value);
  }
  form.addEventListener('change', sync);
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var o = occ.value, w = who.value, map = cards(who.options[who.selectedIndex]);
    if (o && w) location.href = '/cards/' + o + '/#' + o + '-' + map[o];
    else if (o) location.href = '/cards/' + o + '/';
    else if (w) location.href = '/para-kanino/#' + w;
  });
  window.addEventListener('pageshow', sync);
  sync();
})();

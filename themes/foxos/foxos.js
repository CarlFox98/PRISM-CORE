/* ============================================================
   PRISM FOXOS: the desktop behind the standby scenes.
   Load after prism-config.js and BEFORE prism-engine.js (the engine fills
   the Dock's .socials from the config).

     <body data-desk="wall menubar chat dock" data-boot data-scene="brb">

   data-desk    which shared pieces to build
   data-boot    play the start-up screen first
   data-sfx     sounds to fetch ahead of time
   Glass panes (.glass) get the blurred wallpaper lined up behind them.

   URL:  ?still   everything in its finished state, nothing moves, no sound
         ?noboot  skip the start-up screen
         ?wait=ms how long to hold the entrance back (default 1500). OBS loads
                  the next scene as the stinger starts, so without this the
                  windows would open while the stinger still covers them
         ?mute    no sound          ?vol=0..100  louder or quieter
   Volume otherwise comes from sfxVolume in prism-config.js.
   ============================================================ */
(function(){
  "use strict";
  var Q = new URLSearchParams(location.search), CFG = window.PRISM_CONFIG || {};
  var root = document.documentElement, body = document.body;
  var still = Q.has('still') || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  if(still) root.classList.add('still');
  function $(s, el){ return (el || document).querySelector(s); }
  function $$(s, el){ return Array.prototype.slice.call((el || document).querySelectorAll(s)); }
  function make(html){ var t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstChild; }
  function later(fn, ms){ return setTimeout(fn, ms); }

  /* ---------- art ---------- */
  var FOX = '<svg viewBox="0 0 100 100" aria-hidden="true"><defs><linearGradient id="fo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffa64d"/><stop offset="1" stop-color="#e2611c"/></linearGradient><linearGradient id="fc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6ea"/><stop offset="1" stop-color="#f0d6bb"/></linearGradient></defs>' +
    '<path d="M19 15 Q17 9 23 13 L46 33 L24 52 Q17 34 19 15Z" fill="#5d4138" stroke="#a07a66" stroke-width="1.2"/><path d="M81 15 Q83 9 77 13 L54 33 L76 52 Q83 34 81 15Z" fill="#5d4138" stroke="#a07a66" stroke-width="1.2"/>' +
    '<path d="M26 24 L39 36 L28 44Z" fill="#f0c9ae"/><path d="M74 24 L61 36 L72 44Z" fill="#f0c9ae"/>' +
    '<path d="M50 30 C66 30 77 38 81 50 L90 60 L77 66 C70 78 58 88 50 88 C42 88 30 78 23 66 L10 60 L19 50 C23 38 34 30 50 30Z" fill="url(#fo)"/>' +
    '<path d="M10 60 C24 56 38 60 44 70 Q50 66 56 70 C62 60 76 56 90 60 L77 66 C70 78 58 88 50 88 C42 88 30 78 23 66Z" fill="url(#fc)"/>' +
    '<g fill="#ffffff2e" stroke="#1b1718" stroke-width="4.4"><rect x="23" y="45" width="22" height="17" rx="6"/><rect x="55" y="45" width="22" height="17" rx="6"/><path d="M45 51 Q50 47 55 51" fill="none"/></g>' +
    '<circle cx="35" cy="54" r="3.6" fill="#1f8a5b"/><circle cx="65" cy="54" r="3.6" fill="#1f8a5b"/><path d="M45.5 70 Q50 68 54.5 70 Q53 75 50 75.5 Q47 75 45.5 70Z" fill="#1b1718"/>' +
    '<path d="M50 75.5v2.5M50 78q-3.5 3.5-7 1M50 78q3.5 3.5 7 1" fill="none" stroke="#1b1718" stroke-width="1.8" stroke-linecap="round"/></svg>';
  var PAW = '<svg viewBox="0 0 64 64" fill="#fff" aria-hidden="true"><ellipse cx="14" cy="27" rx="6.5" ry="8.5"/><ellipse cx="25.5" cy="15" rx="6.5" ry="8.5"/><ellipse cx="39" cy="15" rx="6.5" ry="8.5"/><ellipse cx="50" cy="27" rx="6.5" ry="8.5"/><path d="M32 30c-9 0-17 10-17 18 0 6 5 8 9 8 3 0 5-2 8-2s5 2 8 2c4 0 9-2 9-8 0-8-8-18-17-18z"/></svg>';
  var LIGHTS = '<div class="tl"><i></i><i></i><i></i></div>';
  $$('[data-art]').forEach(function(el){ el.innerHTML = { fox:FOX, paw:PAW, lights:LIGHTS }[el.getAttribute('data-art')] || ''; });

  /* ---------- sound ---------- */
  var vol = Q.has('vol') ? parseFloat(Q.get('vol')) : CFG.sfxVolume;
  vol = Math.max(0, Math.min(1, (isNaN(vol) || vol == null ? 60 : vol) / 100));
  var silent = still || Q.has('mute') || !vol, AC = null, gain = null, bank = {};
  function fetchSound(name){
    if(!bank[name]) bank[name] = fetch('sfx-' + name + '.ogg').then(function(r){ if(!r.ok) throw 0; return r.arrayBuffer(); })
      .then(function(b){ return AC.decodeAudioData(b); }).catch(function(){ return null; });
    return bank[name];
  }
  if(!silent){
    try{ AC = new (window.AudioContext || window.webkitAudioContext)(); gain = AC.createGain(); gain.gain.value = vol; gain.connect(AC.destination); }
    catch(e){ silent = true; }
  }
  function play(name, level){
    document.dispatchEvent(new CustomEvent('foxos:sound', { detail:{ name:name, level:level || 1 } }));
    if(silent) return;
    if(AC.state === 'suspended') AC.resume();
    var asked = Date.now();
    fetchSound(name).then(function(buf){
      /* too late is worse than never: a browser that holds audio back until a
         click would otherwise play everything it missed at once */
      if(!buf || AC.state !== 'running' || Date.now() - asked > 400) return;
      var s = AC.createBufferSource(), g = AC.createGain();
      s.buffer = buf; g.gain.value = level || 1; s.connect(g); g.connect(gain); s.start();
    });
  }
  if(!silent) (body.getAttribute('data-sfx') || '').split(/\s+/).forEach(function(n){ if(n) fetchSound(n); });

  /* ---------- shared pieces ---------- */
  var desk = (body.getAttribute('data-desk') || '').split(/\s+/);
  function has(n){ return desk.indexOf(n) >= 0; }
  if(has('menubar')){
    body.prepend(make('<div class="menubar in soft" style="--from:translateY(-42px)"><span class="logo js-cd-settings">' + FOX + '</span><b>StreamFox</b><span>Den</span><span>Chat</span><span>Window</span><span class="sp"></span><span class="live"><i></i>LIVE</span><span class="time"></span></div>'));
    var timeEl = $('.menubar .time');
    var clock = function(){
      var d = new Date(), h = d.getHours();
      var t = d.toLocaleDateString('en-US', { weekday:'short' }) + ' ' + d.toLocaleDateString('en-US', { month:'short', day:'numeric' }) + '\u2002' + (h % 12 || 12) + ':' + ('0' + d.getMinutes()).slice(-2) + (h < 12 ? ' AM' : ' PM');
      if(timeEl.textContent !== t) timeEl.textContent = t;
    };
    clock(); setInterval(clock, 1000);
  }
  if(has('chat')) body.prepend(make('<div class="win chat in" style="--d:.1s;--from:translate(-120px,80px) scale(.8)"><div class="bar">' + LIGHTS + '<b>Stream Chat</b></div></div>'));
  if(has('dock')) body.append(make('<div class="dock glass in" style="--d:.28s;--from:translateY(190px)"><div class="slot"><div class="app fox">' + FOX + '</div><em></em></div><div class="slot"><div class="app paw">' + PAW + '</div><em></em></div><div class="sep"></div><div class="socials" data-prism-socials></div></div>'));
  if(has('notes')) body.append(make('<div class="notes"></div>'));
  if(body.hasAttribute('data-dim')) body.prepend(make('<div class="dim in soft" style="--from:none;--d:.1s"></div>'));
  if(body.hasAttribute('data-boot') && !still && !Q.has('noboot')) body.append(make('<div class="boot"></div>'));   /* black until it starts */
  if(has('wall')) body.prepend(make('<div class="wall"><i></i><i></i><i></i><i></i><i></i></div>'));

  /* ---------- glass: put the blurred wallpaper where the real one is ---------- */
  function glaze(){
    $$('.glass').forEach(function(el){
      var x = 0, y = 0;
      for(var p = el; p; p = p.offsetParent){ x += p.offsetLeft; y += p.offsetTop; }
      el.style.setProperty('--gx', -x + 'px'); el.style.setProperty('--gy', -y + 'px');
    });
  }

  /* ---------- names of any length: shrink, never wrap ---------- */
  function fit(el){
    var max = parseFloat(el.getAttribute('data-fit')), min = Math.max(22, max * .42), fs = max;
    el.style.fontSize = fs + 'px';
    while(el.scrollWidth > el.clientWidth && fs > min){ fs -= 2; el.style.fontSize = fs + 'px'; }
  }
  function fitAll(){ $$('[data-fit]').forEach(fit); glaze(); }
  $$('[data-fit]').forEach(function(el){ new MutationObserver(function(){ fitAll(); }).observe(el, { childList:true, characterData:true, subtree:true }); });

  /* ---------- the Dock swells under a pointer nobody can see ---------- */
  function dock(){
    var d = $('.dock'); if(!d) return;
    $$('.social-item', d).forEach(function(s){
      var t = document.createElement('div'); t.className = 'app'; t.appendChild($('.ico', s)); s.insertBefore(t, s.firstChild);
    });
    var slots = $$('.slot,.social-item', d), at = -1, shown = $$('.social-item', d);
    /* growth in px of the icon under the pointer and of its neighbours */
    var GROW = [25, 10, 3];
    function wave(c){
      var g = slots.map(function(_, i){ return c < 0 ? 0 : (GROW[Math.abs(i - c)] || 0); });
      slots.forEach(function(s, i){
        var x = 0;                       /* everyone steps aside for what grew between them and the pointer */
        for(var k = Math.min(i, c); c >= 0 && i !== c && k <= Math.max(i, c); k++) x += (k === i || k === c) ? g[k] / 2 : g[k];
        var dot = $('em', s);
        if(dot) dot.style.transform = c < 0 ? '' : 'translateX(' + (i < c ? -x : x).toFixed(1) + 'px)';
        $('.app', s).style.transform = c < 0 ? '' : 'translateX(' + (i < c ? -x : x).toFixed(1) + 'px) scale(' + (1 + g[i] / 72).toFixed(4) + ')';
        s.classList.toggle('up', i === c);
      });
    }
    function step(){
      at = (at + 1) % shown.length;
      wave(slots.indexOf(shown[at]));          /* silent: it does this all stream long */
      later(function(){ if(at === shown.length - 1) wave(-1); }, 3000);
      later(step, at === shown.length - 1 ? 7000 : 3200);
    }
    if(still){ wave(slots.indexOf(shown[1])); return; }
    ready.push(function(){ later(step, 2600); });
  }
  function hop(sel){
    var el = $(sel); if(!el || still) return;
    el = el.parentNode; el.classList.remove('hop'); void el.offsetWidth; el.classList.add('hop');
  }

  /* ---------- notifications ---------- */
  var queue = [], showing = false;
  function notify(n){ queue.push(n); if(queue.length > 6) queue.shift(); if(!showing) nextNote(); }
  function nextNote(){
    var box = $('.notes'), n = queue.shift();
    if(!box || !n){ showing = false; return; }
    showing = true;
    var el = make('<div class="note glass"><div class="app ' + (n.icon ? '' : 'hot') + '"></div><div><b></b><span></span></div></div>');
    if(n.icon) $('.app', el).textContent = n.icon; else $('.app', el).innerHTML = PAW;
    $('b', el).textContent = n.title; $('span', el).textContent = n.text || '';
    box.appendChild(el); glaze(); void el.offsetWidth;
    el.classList.add('show'); play(n.sound || 'notify'); hop('.dock .app.paw');
    later(function(){ el.classList.add('bye'); el.classList.remove('show'); later(function(){ el.remove(); nextNote(); }, 520); }, n.stay || 6000);
  }
  /* follows, subs, bits and raids, as Stream Manager reports them: the
     summary opens with an emoji, which becomes the icon */
  if(has('notes') && window.EventSource && /^http/.test(location.protocol) && !still){
    try{
      new EventSource('/api/stream').onmessage = function(e){
        var ev; try{ ev = JSON.parse(e.data); }catch(_){ return; }
        if(ev.channel !== 'hype' || !ev.summary) return;
        var m = /^(\p{Extended_Pictographic}\uFE0F?)\s*(.*)$/u.exec(ev.summary) || [0, '', ev.summary];
        notify({ icon:m[1], title:'From the den', text:m[2] });
      };
    }catch(_){}
  }

  /* ---------- start ---------- */
  var ready = [];
  function on(){ if(root.classList.contains('on')) return; root.classList.add('on'); ready.forEach(function(f){ f(); }); }
  function start(){
    dock(); fitAll();
    if(document.fonts && document.fonts.ready) document.fonts.ready.then(fitAll);
    window.addEventListener('load', fitAll);
    var w = parseInt(Q.get('wait'), 10);
    if(still) on(); else later(enter, isNaN(w) ? 1500 : w);
  }
  function enter(){
    var boot = body.hasAttribute('data-boot') && !Q.has('noboot');
    if(!boot){ on(); return; }
    $('.boot').innerHTML = FOX + '<div class="track"><i></i></div>';
    play('boot');
    later(function(){ on(); later(function(){ $('.boot').remove(); }, 700); }, 2750);
  }
  if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();

  window.FOXOS = { play:play, notify:notify, hop:hop, still:still, later:later, glaze:glaze, art:{ fox:FOX, paw:PAW },
    wait:function(){ var w = parseInt(Q.get('wait'), 10); return isNaN(w) ? 1500 : w; },
    ready:function(f){ if(root.classList.contains('on')) f(); else ready.push(f); } };
})();

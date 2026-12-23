/* ============================================================
   PRISM LINOCUT: the hand-printed winter every Linocut scene shares.

   Everything you see was carved, inked and pulled in Blender
   (blender/linocut_print.py, linocut_fox.py) and ships as WebP: one
   static backdrop per scene, plus small sprites that move. This file
   places them and moves them, everything at 60 fps or whatever OBS runs
   at: the fox is a 60 fps loop, the rest are transform and opacity
   animations the compositor runs on its own, one small layer per mover.
   No filters, no blend modes, nothing on the main thread per frame.

   On .stage:
     data-linocut="startingsoon|brb|ending|tech|wallpaper"  the backdrop
     data-fox="sit|sleep|lookup|trotin"   the fox (trotin: follows the
                 printed tracks in, prints appearing behind it, then sits)
     data-snow="40"                       falling flakes (0 for none)
     data-wind="1"                        blow the snow sideways (squall)
     data-stars="16" data-sky="430"       twinkling stars above y 430
     data-clear="x0,y0,x1,y1"             no stars here (the moon)
     data-shoot="26"                      a shooting star every 26 s
     data-smoke="x,y"  data-window="x,y"  chimney smoke, a lit window
     data-sleigh="y,seconds"              a fox tows presents past at y
   On .stage or any box:
     data-lights="5"                      string lights along its top, in
                 5 swags ("auto": as many as fit); data-size scales them
   Fox placement (px, on .stage as CSS custom properties):
     --fox-x  --fox-y   where the paws touch the snow
     --fox-scale        1 = the size it sits at on Starting Soon (max 1.25)
     --fox-flip: 1      face left

   Every page, scenery or not, gets:
     .cut              a knife-cut edge (clip-path, re-cut on resize)
     [data-fit="38,22"] text that shrinks from 38px to 22px, then wraps
                        (after an underscore or between CamelCase words)
     [data-nye="..."]  text swapped in from Dec 26 (LINOCUT.mode())
   URL flags:
     ?still            freezes everything (so does Windows' reduce motion)
     ?fps              shows the frame rate this source really gets
     ?slots            outlines what OBS puts on top (chat, Spotify, webcam)
     ?mode=christmas|nye   force a mode (otherwise the date, ET: NYE from Dec 26
                           through January, Christmas before)
   window.LINOCUT = { mode(), setBackdrop(name), rehome() }
   ============================================================ */
(function(){
  "use strict";
  var Q = new URLSearchParams(location.search);
  var root = document.documentElement;
  var still = Q.has('still') || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  if(still) root.classList.add('l-still');
  var SP = window.LINOCUT_SPRITES || { fox:{}, scenes:{}, design:{ w:480, h:420, ground:372, feet:230 } };

  /* ---- Christmas, then New Year's: by the date in ET ------------------- */
  function mode(now){
    var forced = Q.get('mode');
    if(forced === 'christmas' || forced === 'nye') return forced;
    now = now || new Date();
    var p = {};
    try {
      new Intl.DateTimeFormat('en-US', { timeZone:'America/New_York', month:'numeric', day:'numeric' })
        .formatToParts(now).forEach(function(x){ p[x.type] = +x.value; });
    } catch(e){ p.month = now.getMonth() + 1; p.day = now.getDate(); }
    if(p.month === 12 && p.day >= 26) return 'nye';
    if(p.month === 1) return 'nye';   /* the set is switched back by hand; until then, New Year's beats Christmas */
    return 'christmas';
  }
  /* checked again every minute, so a stream that runs past midnight on
     Christmas turns over by itself, without reloading (and restarting the
     countdown) */
  var MODE = '';
  function applyMode(){
    var m = mode(); if(m === MODE) return;
    root.classList.remove('l-' + MODE); root.classList.add('l-' + m); MODE = m;
    Array.prototype.forEach.call(document.querySelectorAll('[data-nye]'), function(el){
      if(el._xmas === undefined) el._xmas = el.innerHTML;
      if(m === 'nye') el.textContent = el.getAttribute('data-nye'); else el.innerHTML = el._xmas;
    });
  }
  applyMode(); setInterval(applyMode, 60000);

  /* ---- knife-cut edges: every .cut gets a slightly crooked outline ------
     A clip-path polygon (via --cut on its ::before), seeded from its size so
     it is stable, and re-cut when the box changes (a long name, a new game). */
  function cut(el){
    var w = el.offsetWidth, h = el.offsetHeight;
    if(!w || !h) return;
    var seed = (el.dataset.seed | 0) || ((w * 7 + h * 13) % 997) + 1;
    function lr(){ seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }
    var j = 3.2, pts = [], x, y, step = 46;
    for(x = 0; x < w; x += step + lr() * 30) pts.push(x.toFixed(1) + 'px ' + (lr() * j).toFixed(1) + 'px');
    for(y = 0; y < h; y += step + lr() * 30) pts.push((w - lr() * j).toFixed(1) + 'px ' + y.toFixed(1) + 'px');
    for(x = w; x > 0; x -= step + lr() * 30) pts.push(x.toFixed(1) + 'px ' + (h - lr() * j).toFixed(1) + 'px');
    for(y = h; y > 0; y -= step + lr() * 30) pts.push((lr() * j).toFixed(1) + 'px ' + y.toFixed(1) + 'px');
    el.style.setProperty('--cut', 'polygon(' + pts.join(',') + ')');
  }
  function cutAll(){ Array.prototype.forEach.call(document.querySelectorAll('.cut'), cut); }

  /* ---- names shrink, then wrap ---------------------------------------- */
  function fit(el){
    var a = (el.getAttribute('data-fit') || '').split(','), max = +a[0] || 38, min = +a[1] || 22;
    var fs = max;
    el.style.whiteSpace = 'nowrap'; el.style.fontSize = fs + 'px';
    while(el.scrollWidth > el.clientWidth + 1 && fs > min){ fs -= 2; el.style.fontSize = fs + 'px'; }
    if(el.scrollWidth > el.clientWidth + 1){
      var t = el.textContent;
      if(t.indexOf('​') < 0){
        var nt = t.replace(/_/g, '_​').replace(/([a-z])([A-Z])/g, '$1​$2');
        if(nt !== t){ el._fit = nt.replace(/\u200b/g, ''); el.textContent = nt; }
      }
      el.style.whiteSpace = 'normal'; el.style.overflowWrap = 'anywhere';
    }
  }
  function fitAll(){ Array.prototype.forEach.call(document.querySelectorAll('[data-fit]'), fit); }
  Array.prototype.forEach.call(document.querySelectorAll('[data-fit]'), function(el){
    new MutationObserver(function(){
      /* the engine rewrites the same name every minute: only a new one needs fitting */
      var t = el.textContent.replace(/\u200b/g, ''); if(t === el._fit) return;
      el._fit = t; fit(el);
    }).observe(el, { childList:true, characterData:true, subtree:true });
  });

  function settle(){ fitAll(); cutAll(); }
  settle();
  if(document.fonts && document.fonts.ready) document.fonts.ready.then(settle);
  if(window.ResizeObserver){
    var ro = new ResizeObserver(function(es){ es.forEach(function(e){ cut(e.target); }); });
    Array.prototype.forEach.call(document.querySelectorAll('.cut'), function(el){ ro.observe(el); });
  }

  /* ---- goal bars: the engine sets a width; grow by transform instead ---- */
  Array.prototype.forEach.call(document.querySelectorAll('.goal .js-goal-fill'), function(el){
    function set(){ var p = (parseFloat(el.style.width) || 0) / 100; if(p !== el._p){ el._p = p; el.style.setProperty('--p', p); } }
    new MutationObserver(set).observe(el, { attributes:true, attributeFilter:['style'] }); set();
  });

  /* ---- ?fps ---------------------------------------------------------------- */
  if(Q.has('fps')){
    var meter = document.createElement('div'); meter.className = 'l-fps'; meter.textContent = '...'; document.body.appendChild(meter);
    var n = 0, t0 = 0, last = 0, worst = 0;
    requestAnimationFrame(function tick(t){
      if(!t0) t0 = t; else { n++; worst = Math.max(worst, t - last); }
      last = t;
      if(t - t0 >= 1000){ meter.textContent = (n * 1000 / (t - t0)).toFixed(0) + ' fps\nslowest frame ' + worst.toFixed(0) + ' ms'; n = 0; t0 = t; worst = 0; }
      requestAnimationFrame(tick);
    });
  }

  /* ---- endless loops start after the page settles ----------------------
     (OBS starts the page while it is still loading; pausing and replaying
     the loops once it has settled hands them to the compositor.) */
  function rehome(){
    if(!document.getAnimations) return;
    document.getAnimations().forEach(function(a){
      var t = a.effect && a.effect.getTiming && a.effect.getTiming();
      if(t && t.iterations === Infinity && a.playState === 'running'){ a.pause(); a.play(); }
    });
  }
  window.addEventListener('load', function(){ setTimeout(rehome, 2600); });

  /* a small seeded dice, so a scene looks the same every time it is shown */
  function dice(seed){ seed = seed * 7919 % 2147483647 || 1; return function(a, b){ seed = (seed * 16807) % 2147483647; return a + (seed - 1) / 2147483646 * (b - a); }; }
  function el(tag, cls, parent){ var d = document.createElement(tag); if(cls) d.className = cls; (parent || document.querySelector('.stage')).appendChild(d); return d; }

  /* ---- string lights ------------------------------------------------------ */
  Array.prototype.forEach.call(document.querySelectorAll('[data-lights]'), function(host){
    var size = +host.dataset.size || .5, W = host.offsetWidth; if(!W) return;
    var n = host.dataset.lights === 'auto' ? Math.max(1, Math.round(W / 384)) : +host.dataset.lights;
    var onStage = host.classList.contains('stage'), box = el('div', 'l-lights', host), sw = W / n, sag = 26, r = dice(41), k = 0;
    if(!onStage) box.style.position = 'absolute';
    for(var i = 0; i < n; i++){
      var top = onStage ? -13 : -8, w = el('div', 'l-wire', box);
      w.style.cssText = 'left:' + (i * sw).toFixed(1) + 'px;top:' + top + 'px;width:' + (sw + .5).toFixed(1) + 'px;height:44px';
      var per = Math.max(3, Math.round(sw / 76));
      for(var j = 0; j < per; j++, k++){
        var t = (j + .5) / per, b = el('div', 'l-bulb', box), g = el('div', 'l-swing', b), lit = el('div', 'l-lit', g);
        b.style.cssText = 'left:' + ((i + t) * sw).toFixed(1) + 'px;top:' + (top + 8 + sag * 4 * t * (1 - t)).toFixed(1) + 'px;transform:scale(' + size + ');--bx:' + (-72 * (k % 3)) + 'px';
        g.style.setProperty('--d', r(2.3, 3.4).toFixed(2) + 's'); g.style.animationDelay = (-r(0, 7)).toFixed(2) + 's';
        lit.style.animationDelay = (-1.2 * (k % 3) - r(0, .5)).toFixed(2) + 's';    /* the three colours take turns */
        if(still && k % 2) lit.style.opacity = 0;
      }
    }
  });

  var stage = document.querySelector('.stage');
  window.LINOCUT = { mode:mode, rehome:rehome, setBackdrop:function(){} };
  if(!stage) return;
  var cs = getComputedStyle(stage);
  function knob(n, d){ var v = parseFloat(cs.getPropertyValue(n)); return isNaN(v) ? d : v; }
  var r = dice(+stage.dataset.seed || 7);
  function nums(k){ return (stage.dataset[k] || '').split(',').map(Number); }

  /* ---- backdrop ------------------------------------------------------- */
  var SCENE = SP.scenes[stage.dataset.linocut] || null;
  var bgA = null;
  function setBackdrop(name){
    var sc = SP.scenes[name]; if(!sc) return;
    var b = el('div', 'l-bg');
    b.style.backgroundImage = 'url("' + sc.bg + '")';
    stage.insertBefore(b, stage.firstChild);
    if(bgA){
      var old = bgA; b.classList.add('in');
      setTimeout(function(){ old.remove(); }, 2400);
    }
    bgA = b;
  }
  window.LINOCUT.setBackdrop = setBackdrop;
  if(SCENE) setBackdrop(stage.dataset.linocut);

  /* ---- sprite: a sheet stepped through its frames, transform only ------ */
  function sprite(meta, parent, cls){
    var s = el('div', 'l-spr ' + (cls || ''), parent);
    s.style.cssText = '--cols:' + meta.cols + ';--rows:' + meta.rows + ';--fps:' + meta.fps + ';--frames:' + (meta.cols * meta.rows);
    s.innerHTML = '<div class="l-rows"><img alt="" src="' + meta.src + '"></div>';
    s.querySelector('img').addEventListener('error', function(){ s.classList.add('missing'); });
    return s;
  }

  /* ---- the fox ---------------------------------------------------------- */
  var D = SP.design, FOXS = 0.4;   /* design units -> stage px at --fox-scale 1 */
  function foxBox(pose){
    var m = SP.fox[pose]; if(!m) return null;
    var f = el('div', 'l-fox ' + pose);
    f.style.width = (D.w * FOXS) + 'px'; f.style.height = (D.h * FOXS) + 'px';
    f.style.transformOrigin = (D.feet * FOXS) + 'px ' + (D.ground * FOXS) + 'px';
    sprite(m, f);
    return f;
  }
  function place(f, x, y, sc, flip){
    /* the box's own origin is at the paws; put the paws on (x, y) */
    return 'translate(' + (x - D.feet * FOXS).toFixed(1) + 'px,' + (y - D.ground * FOXS).toFixed(1) + 'px) scale(' + ((flip ? -1 : 1) * sc).toFixed(3) + ',' + sc.toFixed(3) + ')';
  }
  var foxMode = stage.dataset.fox, fx = knob('--fox-x', 1180), fy = knob('--fox-y', 790), fsc = knob('--fox-scale', 1), flip = knob('--fox-flip', 0) > 0;

  if(foxMode === 'sit' || foxMode === 'sleep' || foxMode === 'lookup'){
    var f0 = foxBox(foxMode);
    if(f0) f0.style.transform = place(f0, fx, fy, fsc, flip);
  }

  if(foxMode === 'trotin' && SCENE && SCENE.prints && SCENE.prints_src){
    /* Starting Soon: the tracks were printed on their own sheet. The prints
       out under the chat column are already there; from there on, the fox
       trots the trail and each print appears as it steps off it. */
    var P = SCENE.prints, last = P[P.length - 1];
    var first = 0; while(first < P.length - 1 && P[first].x < 760) first++;
    var layer = el('div', 'l-prints');
    P.forEach(function(p, i){
      var d = el('div', 'l-print', layer), half = Math.ceil(p.r * 1.25);
      d.style.cssText = 'left:' + (p.x - half) + 'px;top:' + (p.y - half) + 'px;width:' + (2 * half) + 'px;height:' + (2 * half) + 'px;'
        + 'background-image:url("' + SCENE.prints_src + '");background-position:' + (-(p.x - half)) + 'px ' + (-(p.y - half)) + 'px';
      if(i < first || still) d.classList.add('shown');
      p.el = d;
    });
    var trot = foxBox('trot'), sit = foxBox('sit');
    if(trot && sit){
      var endX = last.x + 14, endY = last.y + 4;
      sit.style.transform = place(sit, endX, endY, fsc, false);
      if(still){
        trot.remove();
      } else {
        sit.style.opacity = 0;
        /* the prints fall left and right of the trail; the fox walks the line between them */
        var STEP = 250, n = P.length - first, kf = [];
        for(var k = 0; k <= n; k++){
          var c = Math.min(first + k, P.length - 1), a0 = P[Math.max(c - 1, 0)], a1 = P[c], a2 = P[Math.min(c + 1, P.length - 1)];
          var x = (a0.x + 2 * a1.x + a2.x) / 4 + 14, y = (a0.y + 2 * a1.y + a2.y) / 4 + 4;
          if(k >= n - 1){ x = endX; y = endY; }
          var sc = fsc * (1 + 0.6 * (a1.r / last.r - 1));      /* nearer the viewer, a bit bigger */
          kf.push({ transform: place(trot, x, y, sc, false), offset: k / n });
        }
        kf[n - 2] && (kf[n - 2].easing = 'ease-out');
        /* the prints run on the same clock as the walk, so a hiccup in OBS can't part them */
        var DELAY = 900, walk = trot.animate(kf, { duration: n * STEP, delay: DELAY, fill: 'both' });
        P.forEach(function(p, i){
          if(i < first) return;
          p.el.animate([{ opacity:0 }, { opacity:1 }], { duration:280, delay: DELAY + (i - first + 1) * STEP, fill:'both', easing:'ease-out' })
            .onfinish = function(){ p.el.classList.add('shown'); this.cancel(); };
        });
        walk.onfinish = function(){ sit.style.opacity = 1; trot.style.opacity = 0; setTimeout(function(){ trot.remove(); }, 600); };
      }
    }
  }

  /* ---- stars, a shooting star, smoke, the window ------------------------- */
  var sky = null; function skyBox(){ return sky || (sky = el('div', 'l-sky')); }
  if(stage.dataset.stars){
    var top = +stage.dataset.sky || 430, clear = [[790, 80, 1500, 450], [1480, 30, 1880, 700]], c4 = nums('clear'); if(c4.length === 4) clear.push(c4);
    for(var si = 0, tries = 0; si < +stage.dataset.stars && tries < 900; tries++){
      var sx = r(30, 1890), sy = r(96, top);
      if(clear.some(function(b){ return sx > b[0] - 20 && sx < b[2] + 20 && sy > b[1] - 20 && sy < b[3] + 20; })) continue;
      var d = r(3.4, 6.8), st = el('div', 'l-star', skyBox());
      st.style.cssText = 'left:' + sx.toFixed(0) + 'px;top:' + sy.toFixed(0) + 'px;--bx:' + (-48 * Math.floor(r(0, 3.99))) + 'px;--s:' + r(.55, 1.1).toFixed(2) + ';--d:' + d.toFixed(2) + 's;animation-delay:-' + r(0, d).toFixed(2) + 's';
      si++;
    }
  }
  if(stage.dataset.window){
    var wp = nums('window'), win = el('div', 'l-window', skyBox()); win.style.left = wp[0] + 'px'; win.style.top = wp[1] + 'px';
  }
  if(stage.dataset.smoke && !still){
    var sp = nums('smoke');
    for(var m = 0; m < 5; m++){
      var pf = el('div', 'l-smoke', skyBox());
      pf.style.cssText = 'left:' + sp[0] + 'px;top:' + sp[1] + 'px;--bx:' + (-96 * (m % 4)) + 'px;animation-delay:-' + (m * 1.5).toFixed(1) + 's';
    }
  }
  if(stage.dataset.shoot && !still){
    var every = +stage.dataset.shoot, f1 = 1.1 / every, hop = [[900, 90, 14], [60, 110, 18], [1180, 470, 12]];
    hop.forEach(function(h, i){        /* three paths in turn, none across the title */
      var a = h[2] * Math.PI / 180, L = 620, far = 'translate(' + (h[0] + L * Math.cos(a)).toFixed(0) + 'px,' + (h[1] + L * Math.sin(a)).toFixed(0) + 'px) rotate(' + h[2] + 'deg)';
      var near = 'translate(' + h[0] + 'px,' + h[1] + 'px) rotate(' + h[2] + 'deg) scaleX(.3)', g = f1 / 3;
      el('div', 'l-shoot', skyBox()).animate([{ transform:near, opacity:0, offset:0, easing:'cubic-bezier(.3,.1,.6,1)' }, { opacity:1, offset:g * .25 }, { opacity:1, offset:g * .6 },
        { transform:far, opacity:0, offset:g }, { transform:far, opacity:0, offset:1 }], { duration: every * 3000, delay: 6000 + i * every * 1000, iterations: Infinity, fill:'backwards' });
    });
  }

  /* ---- the present sleigh ------------------------------------------------- */
  if(stage.dataset.sleigh && SP.fox.trot && !still){
    var sl = nums('sleigh'), sled = el('div', 'l-sled'), cross = 21, period = sl[1] || 60, q = cross / period, path = [];
    el('div', 'l-cart', sled);
    var tow = foxBox('trot'); sled.appendChild(tow); tow.style.transform = place(tow, 398, 186, 1.12, false);
    for(var h = 0; h <= 16; h++)          /* over the drifts: a slow rise and fall */
      path.push({ transform:'translate(' + (-660 + (2620 * h / 16)).toFixed(1) + 'px,' + (sl[0] - 186 - 9 * Math.sin(h * .9)).toFixed(1) + 'px) rotate(' + (-.5 * Math.cos(h * .9)).toFixed(2) + 'deg)', offset: q * h / 16 });
    path.push({ transform: path[16].transform, offset: 1 });
    sled.animate(path, { duration: period * 1000, delay: 7000, iterations: Infinity, fill:'backwards' });
  }

  /* ---- falling snow -------------------------------------------------------
     Three depths: far flakes small, slow and faint, near ones big and quick,
     a few of them crystals. One layer and one animation per flake: the fall,
     the sway and the slow turn are baked into its keyframes. */
  var nSnow = +(stage.dataset.snow || 0), flat = stage.offsetHeight;
  if(nSnow && SP.flakes && !still){
    var F = SP.flakes, wind = stage.dataset.wind === '1', snow = el('div', 'l-snow'), H = snow.offsetHeight || flat;
    for(var f = 0; f < nSnow; f++){
      var z = f / nSnow, depth = z < .4 ? 0 : z < .8 ? 1 : 2, crystal = !wind && r(0, 1) < (depth ? .5 : .15);
      var col = Math.floor(r(depth * 3, depth * 3 + 5.99)), row = crystal ? 1 : r(0, 1) < .5 ? 0 : 2;
      var sz = [r(.3, .42), r(.42, .6), r(.6, .85)][depth] * (wind ? .8 : 1) * (crystal ? .85 : 1);
      var T = (wind ? [r(3.6, 4.8), r(2.8, 3.8), r(2.1, 2.8)] : [r(22, 30), r(15, 21), r(10, 14)])[depth] * (H < 400 ? .35 : 1);
      var x0 = r(wind ? -900 : -40, 1920), dx = wind ? r(700, 1100) : r(-50, 50), amp = wind ? r(4, 14) : r(14, 40) * (1 + depth * .35);
      var waves = wind ? 1 : Math.max(1, Math.round(T / r(5, 8))), phase = r(0, 6.28), spin = (r(0, 1) < .5 ? -1 : 1) * r(60, 200) * (crystal ? 1 : .6), N = waves * 8, kfs = [];
      for(var u = 0; u <= N; u++){
        var v = u / N;
        kfs.push({ transform:'translate(' + (x0 + dx * v + amp * Math.sin(phase + v * waves * 6.2832)).toFixed(1) + 'px,' + (-70 + (H + 140) * v).toFixed(1) + 'px) rotate(' + (spin * v).toFixed(1) + 'deg) scale(' + sz.toFixed(2) + ')' });
      }
      var fl = el('div', 'l-flake', snow);
      fl.style.cssText = 'width:' + F.cell + 'px;height:' + F.cell + 'px;opacity:' + [.7, .9, 1][depth] + ';background-image:url("' + F.src + '");background-size:' + (F.cell * F.cols) + 'px ' + (F.cell * F.rows) + 'px;background-position:' + (-col * F.cell) + 'px ' + (-row * F.cell) + 'px';
      fl.animate(kfs, { duration: T * 1000, delay: -r(0, T) * 1000, iterations: Infinity });
    }
  }

  /* ---- ?slots: outline what OBS puts on top of these scenes --------------- */
  if(Q.has('slots')){
    [['chat column', 40, 240, 700, 800], ['featured viewers', 40, 16, 700, 216], ['spotify', 700, 925, 520, 155], ['base webcam', 1620, 880, 300, 200]].forEach(function(s){
      var d = el('div', 'l-slot'); d.textContent = s[0];
      d.style.cssText = 'left:' + s[1] + 'px;top:' + s[2] + 'px;width:' + s[3] + 'px;height:' + s[4] + 'px';
    });
  }
})();

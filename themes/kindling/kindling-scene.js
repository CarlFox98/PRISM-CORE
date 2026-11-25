/* ============================================================
   PRISM KINDLING: the cut-paper diorama every Kindling scene shares.
   Builds the backdrop into .stage[data-kindle] so scene files only carry
   their own content. Everything is flat paper: straight scissor cuts,
   one soft shadow under each layer, no gloss and no glow.

   Pick layers with space-separated words in data-kindle:
     sun | moon | stars    a layered paper sun, a punched paper moon, cut stars
     clouds                paper clouds drifting very slowly
     hills                 five hand-cut ridges (always wanted, really)
     birches | pines       trees standing on the ridges
     fox | foxsleep        the fox, sitting on a ridge / curled up asleep
     fire                  a campfire: logs, three paper flames, sparks
     mug                   a steaming mug on a stump (Be Right Back)
     leaves                paper leaves falling and flipping
     wind                  leaves blown sideways instead (Tech Difficulties)
     geese                 a skein of geese crosses now and then
   data-sky="golden|dusk|night|storm"  sky bands and hill colours
   data-seed="n"                       a different cut of the same scene

   Placement knobs (CSS custom properties on .stage, px unless noted):
     --sun-x --sun-y --sun-size   --moon-x --moon-y --moon-size
     --fox-x --fox-scale --fox-layer (0-4) --fox-flip (1 faces right)
     --fire-x --fire-scale --mug-x   --birch-from --birch-to   --pines-at
     --hills-y (top of the farthest ridge)  --hills-gap
   Anything standing on a ridge is placed ON that ridge's cut line, so moving
   the fox along x keeps its paws on the paper.

   Motion: transform and opacity only, each mover on its own small layer.
     ?still   freezes everything (so does Windows' "reduce motion")
     ?calm    keeps the drift, drops the geese and the sparks
     ?slots   outlines the zones OBS covers (chat column, Spotify, webcam)
   window.KINDLING.rebuild() re-cuts the scenery from the stage's current
   data-sky / data-kindle and crossfades to it (the wallpaper uses it when the
   sky changes). Each layer draws from its own random stream, so the hills are
   the same cut whatever the sky and the crossfade lines up.
   Pages without scenery (webcam frame, in-game layer) load this file too,
   for the torn paper edges (.deckle) and the frozen-motion flags.
   ============================================================ */
(function(){
  "use strict";
  var Q = new URLSearchParams(location.search);
  var still = Q.has('still') || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var calm = Q.has('calm');
  var root = document.documentElement;
  if(still) root.classList.add('k-still');
  if(calm) root.classList.add('k-calm');

  /* Shared by every Kindling page, scenery or not (the webcam frame and the
     in-game layer load this file for these two alone). */
  /* ---- deckled paper: every .deckle gets a torn edge cut to its size ----
     A clip-path polygon on its ::before (via --deckle), rebuilt when the box
     changes size (a long follower name, a new game title). */
  function deckle(el){
    var w = el.offsetWidth, h = el.offsetHeight;
    if(!w || !h) return;
    var round = el.classList.contains('round'), local = (el.dataset.seed | 0) || ((w * 7 + h * 13) % 997) + 1;
    function lr(){ local = (local * 16807) % 2147483647; return (local - 1) / 2147483646; }
    var pts = [], j = round ? 3 : 2.4;
    if(round){
      var n = Math.max(48, Math.round((w + h) / 9));
      for(var i = 0; i < n; i++){
        var a = i / n * Math.PI * 2, rr2 = 0.5 - lr() * j / w;
        pts.push(((0.5 + Math.cos(a) * rr2) * 100).toFixed(2) + '% ' + ((0.5 + Math.sin(a) * rr2) * 100).toFixed(2) + '%');
      }
    } else {
      var step = 11, x, y;
      for(x = 0; x < w; x += step + lr() * 8) pts.push(x.toFixed(1) + 'px ' + (lr() * j).toFixed(1) + 'px');
      for(y = 0; y < h; y += step + lr() * 8) pts.push((w - lr() * j).toFixed(1) + 'px ' + y.toFixed(1) + 'px');
      for(x = w; x > 0; x -= step + lr() * 8) pts.push(x.toFixed(1) + 'px ' + (h - lr() * j).toFixed(1) + 'px');
      for(y = h; y > 0; y -= step + lr() * 8) pts.push((lr() * j).toFixed(1) + 'px ' + y.toFixed(1) + 'px');
    }
    el.style.setProperty('--deckle', 'polygon(' + pts.join(',') + ')');
  }
  function deckleAll(){ Array.prototype.forEach.call(document.querySelectorAll('.deckle'), deckle); }
  deckleAll();
  if(document.fonts && document.fonts.ready) document.fonts.ready.then(deckleAll);
  if(window.ResizeObserver){
    var ro = new ResizeObserver(function(es){ es.forEach(function(e){ deckle(e.target); }); });
    Array.prototype.forEach.call(document.querySelectorAll('.deckle'), function(el){ ro.observe(el); });
  }

  /* ---- hand the endless loops to the compositor ----
     Chrome decides once, when an animation starts, whether the compositor can
     run it. A loop that starts while the page is still settling (web fonts
     swapping in, an entrance still running on the same element) can be left
     on the main thread for good: Tech Difficulties' gusting title cost
     ~30-50ms of style work every second that way, all stream long
     (scripts/perf-kindling.mjs). Pausing and resuming in the same frame makes
     Chrome decide again without moving the animation a single frame. Only
     infinite loops: entrances and swings are short and end on their own. */
  function rehome(){
    if(!document.getAnimations) return;
    document.getAnimations().forEach(function(a){
      var t = a.effect && a.effect.getTiming && a.effect.getTiming();
      if(t && t.iterations === Infinity && a.playState === 'running'){ a.pause(); a.play(); }
    });
  }
  if(!still){
    var settled = function(){ setTimeout(rehome, 2600); };   /* after the last .land (d6 = .85s + 1s) */
    if(document.readyState === 'complete') settled(); else window.addEventListener('load', settled);
    if(document.fonts && document.fonts.ready) document.fonts.ready.then(function(){ setTimeout(rehome, 2600); });
  }

  /* ---- an image that fails (avatar service down, a dead link) shows an
     empty mat, never the browser's broken-image icon. Capture phase: error
     and load don't bubble. A later successful load clears it. ---- */
  document.addEventListener('error', function(e){ if(e.target && e.target.tagName === 'IMG') e.target.classList.add('k-broken'); }, true);
  document.addEventListener('load', function(e){ if(e.target && e.target.tagName === 'IMG') e.target.classList.remove('k-broken'); }, true);
  /* any that already failed before this script ran */
  Array.prototype.forEach.call(document.images, function(im){ if(im.getAttribute('src') && im.complete && !im.naturalWidth) im.classList.add('k-broken'); });

  /* ---- numbers that change: the tag they hang on gives a little swing ---- */
  if(!still && window.MutationObserver){
    Array.prototype.forEach.call(document.querySelectorAll('.js-roll'), function(el){
      var last = el.textContent;
      new MutationObserver(function(){
        if(el.textContent === last) return;
        var first = last === '-' || last === '';
        last = el.textContent;
        if(first) return;
        el.classList.remove('roll'); void el.offsetWidth; el.classList.add('roll');
      }).observe(el, { childList:true, characterData:true, subtree:true });
    });
  }


  var stage = document.querySelector('.stage[data-kindle]');
  if(!stage) return;
  var want = [], seed = 11, cs = null;
  function has(k){ return want.indexOf(k) >= 0; }
  function rnd(){ seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }
  function r(a, b){ return a + rnd() * (b - a); }
  function pick(a){ return a[(rnd() * a.length) | 0]; }
  var W = 1920, H = 1080, NS = 'http://www.w3.org/2000/svg';
  function knob(n, d){ var v = parseFloat(cs.getPropertyValue(n)); return isNaN(v) ? d : v; }

  /* Sky bands top to bottom, then the five ridges far to near. Flat colours
     only: depth comes from the cut edges and the shadow each layer casts. */
  var PALETTES = {
    golden: { sky:['#4E3150','#6B3D5B','#904C67','#B8626C','#DA8273','#F0A67D'],
              hills:['#A9677A','#83566A','#C2843F','#3E4B3B','#262920'], cloud:'#E59C86', pines:['#6E4E62','#2E3F35'] },
    dusk:   { sky:['#2A2242','#3E2C55','#5C3960','#814869','#A85D6D','#CB7C74'],
              hills:['#7C5068','#5E445C','#8E5E36','#2F3A36','#1C1F1A'], cloud:'#9A5A6E', pines:['#4E3A52','#222E29'] },
    night:  { sky:['#121731','#171D3B','#1E2445','#262B4F','#303258','#3D3A60'],
              hills:['#3A3858','#2E3049','#4A3A33','#1B2329','#101418'], cloud:'#2E3557', pines:['#262A42','#141B20'] },
    storm:  { sky:['#2A2734','#363140','#433B4B','#524656','#625360','#73626A'],
              hills:['#665763','#504A57','#7A5A3A','#2C3633','#1C2220'], cloud:'#5A4E5E', pines:['#433E4A','#1F2A27'] }
  };

  /* The scenery is built by build(), so it can be built again: the wallpaper
     re-picks its sky as the day goes on and crossfades to the new one.
     `built` holds the nodes the last build put on the stage. */
  var built = [], builds = 0;
  function build(fade){
  builds++;
  want = (stage.getAttribute('data-kindle') || '').split(/\s+/);
  var base = parseInt(stage.getAttribute('data-seed') || '11', 10) || 11;
  /* every layer draws from its own stream, so turning one layer on (night's
     stars) never re-cuts the hills: a crossfade between skies lines up */
  function reseed(k){ seed = (base * 7919 + k * 104729) % 2147483647 || 1; }
  reseed(0);
  cs = getComputedStyle(stage);
  var SKY = stage.getAttribute('data-sky') || 'golden';
  var PALETTE = PALETTES[SKY];
  if(!PALETTE) return false;
  stage.style.setProperty('--cloud', PALETTE.cloud);

  var frag = document.createDocumentFragment();
  function div(cls, html){ var d = document.createElement('div'); d.className = cls; if(html) d.innerHTML = html; frag.appendChild(d); return d; }
  function pt(x, y){ return (Math.round(x * 10) / 10) + ',' + (Math.round(y * 10) / 10); }

  /* A hand-cut line: straight segments of uneven length with a slight wander,
     like scissors following a pencil line. Returns [[x,y]...] across W. */
  function cutLine(base, amp, waves){
    var ph = [r(0, 6.28), r(0, 6.28), r(0, 6.28)], pts = [], x = -20;
    while(x < W + 40){
      var y = base
        + Math.sin(x / W * Math.PI * waves + ph[0]) * amp
        + Math.sin(x / W * Math.PI * waves * 2.3 + ph[1]) * amp * 0.35
        + Math.sin(x / W * Math.PI * waves * 5.1 + ph[2]) * amp * 0.12
        + r(-2.2, 2.2);
      pts.push([x, y]);
      x += r(22, 58);
    }
    return pts;
  }
  function yAt(line, x){
    for(var i = 1; i < line.length; i++){
      if(line[i][0] >= x){ var a = line[i - 1], b = line[i], t = (x - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * t; }
    }
    return line[line.length - 1][1];
  }
  /* one paper layer, boxed to the height it covers */
  function sheet(cls, line, color, z){
    var top = Math.floor(Math.min.apply(null, line.map(function(p){ return p[1]; }))) - 4;
    var hgt = H - top;
    var d = div('k-sheet ' + cls);
    d.style.cssText = 'top:' + top + 'px;height:' + hgt + 'px;z-index:' + z;
    var pts = line.map(function(p){ return pt(p[0], p[1] - top); }).join(' ');
    d.innerHTML = '<svg viewBox="0 0 ' + W + ' ' + hgt + '" preserveAspectRatio="none" aria-hidden="true">'
      + '<polygon fill="' + color + '" points="-40,' + (hgt + 4) + ' ' + pts + ' ' + (W + 60) + ',' + (hgt + 4) + '"/></svg>';
    return d;
  }

  /* ---- sky: flat bands with gently cut lower edges ---- */
  var sky = div('k-sky'); sky.style.background = PALETTE.sky[0];
  var bands = PALETTE.sky.length - 1, horizon = knob('--hills-y', 600);
  for(var b = 1; b <= bands; b++){
    var by = horizon * (b / (bands + 0.35));
    sheet('k-band', cutLine(by, 10 + b * 3, r(1.2, 2.4)), PALETTE.sky[b], 1);
  }

  reseed(1);
  /* ---- stars (night) ---- */
  if(has('stars')){
    var st = '';
    for(var s = 0; s < 46; s++){
      var sx = r(30, W - 30) | 0, sy = r(20, horizon - 40) | 0, big = rnd() < 0.22;
      st += big
        ? '<i class="k-star big" style="left:' + sx + 'px;top:' + sy + 'px;--tw:' + r(3, 7).toFixed(1) + 's;animation-delay:' + r(-7, 0).toFixed(1) + 's"></i>'
        : '<i class="k-star" style="left:' + sx + 'px;top:' + sy + 'px"></i>';
    }
    div('k-stars', st);
  }

  reseed(2);
  /* ---- sun: three discs of paper stacked, the low November sun ---- */
  if(has('sun')){
    var sxs = knob('--sun-x', 1150), sys = knob('--sun-y', 640), ss = knob('--sun-size', 420);
    var sun = div('k-sun', '<b class="s1"></b><b class="s2"></b><b class="s3"></b>');
    sun.style.cssText = 'left:' + (sxs - ss / 2) + 'px;top:' + (sys - ss / 2) + 'px;width:' + ss + 'px;height:' + ss + 'px';
    var rays = div('k-rays');
    rays.style.cssText = 'left:' + (sxs - ss * 0.95) + 'px;top:' + (sys - ss * 0.95) + 'px;width:' + (ss * 1.9) + 'px;height:' + (ss * 1.9) + 'px';
    var rr = '';
    for(var k = 0; k < 14; k++) rr += '<polygon points="0,-0.52 0.035,-0.94 -0.035,-0.94" transform="rotate(' + (k * 360 / 14) + ')"/>';
    rays.innerHTML = '<svg viewBox="-1 -1 2 2" aria-hidden="true">' + rr + '</svg>';
  }
  reseed(3);
  /* ---- moon: a disc with three punched craters ---- */
  if(has('moon')){
    var mx = knob('--moon-x', 1500), my = knob('--moon-y', 260), ms = knob('--moon-size', 220);
    var moon = div('k-moon', '<b class="c1"></b><b class="c2"></b><b class="c3"></b>');
    moon.style.cssText = 'left:' + (mx - ms / 2) + 'px;top:' + (my - ms / 2) + 'px;width:' + ms + 'px;height:' + ms + 'px';
  }

  reseed(4);
  /* ---- clouds: a few bumps of paper, flat-bottomed ---- */
  if(has('clouds')){
    for(var c = 0; c < 3; c++){
      var cw = r(260, 420), ch = cw * 0.3, cl = div('k-cloud');
      var bumps = '', n = 5 + (rnd() * 2 | 0);
      for(var j = 0; j < n; j++){
        /* big in the middle, small at the ends, so the cloud tapers */
        var bx = cw * (0.14 + j / (n - 1) * 0.72), mid = Math.max(0, 1 - Math.abs(j / (n - 1) - 0.5) * 1.8), br = ch * (0.24 + mid * 0.66) * r(0.9, 1.08);
        bumps += '<circle cx="' + bx.toFixed(1) + '" cy="' + (ch - br * 0.3).toFixed(1) + '" r="' + br.toFixed(1) + '"/>';
      }
      var cid = 'kc' + builds + '_' + c;   /* unique per build: two builds coexist during a crossfade */
      cl.innerHTML = '<svg viewBox="0 0 ' + cw.toFixed(0) + ' ' + (ch + 4).toFixed(0) + '" aria-hidden="true"><clipPath id="' + cid + '"><rect width="' + cw.toFixed(0) + '" height="' + (ch + 4).toFixed(1) + '"/></clipPath>'
        + '<g clip-path="url(#' + cid + ')"><g class="sh" transform="translate(0,4)">' + bumps + '</g>' + bumps + '</g></svg>';
      cl.style.cssText = 'top:' + r(60, horizon - 280).toFixed(0) + 'px;width:' + cw.toFixed(0) + 'px;height:' + (ch + 4).toFixed(0) + 'px;'
        + '--dur:' + r(240, 360).toFixed(0) + 's;animation-delay:-' + r(0, 300).toFixed(0) + 's';
    }
  }

  reseed(5);
  /* ---- the five ridges ---- */
  var gap = knob('--hills-gap', 78), ridges = [];
  for(var h = 0; h < 5; h++){
    var line = cutLine(horizon + h * gap, 40 - h * 5 + r(-4, 6), r(1.3, 3.0));
    ridges.push(line);
    sheet('k-hill h' + h, line, PALETTE.hills[h], 10 + h * 10);
  }
  function onRidge(layer, x){ return yAt(ridges[Math.max(0, Math.min(4, layer))], x); }

  reseed(6);
  /* the near ground is never a bare slab: tufts along the cut line and a
     scatter of fallen leaves. One static layer per ridge. */
  (function(){
    var LC = ['#B4532A', '#D99A3E', '#8E2C3A', '#C9692E'];
    [3, 4].forEach(function(layer){
      var line = ridges[layer], top = Math.min.apply(null, line.map(function(p){ return p[1]; })) - 30, g = '';
      var tuft = layer === 4 ? '#3A3F2E' : '#56603F';
      for(var x = r(0, 60); x < W; x += r(40, 120)){
        var y = yAt(line, x) - top + 2, hgt = r(10, 26), n = 3 + (rnd() * 3 | 0), pts = [];
        for(var k = 0; k < n; k++){
          var bx = x + (k - n / 2) * 5;
          g += '<polygon fill="' + tuft + '" points="' + pt(bx - 3, y + 3) + ' ' + pt(bx + r(-8, 8), y - hgt * r(0.6, 1)) + ' ' + pt(bx + 3, y + 3) + '"/>';
        }
      }
      if(layer === 4){
        for(var i = 0; i < 20; i++){
          var lx = r(0, W), ly = yAt(line, lx) - top + r(24, H - yAt(line, lx) - 10), sc = r(1.3, 2);
          g += '<g transform="translate(' + pt(lx, ly) + ') rotate(' + r(0, 360).toFixed(0) + ') scale(' + sc.toFixed(2) + ',' + (sc * r(0.45, 0.6)).toFixed(2) + ')" fill="' + pick(LC) + '" opacity=".55">'
            + '<polygon points="0,-10 3,-4 9,-6 6,0 10,3 3,4 0,10 -3,4 -10,3 -6,0 -9,-6 -3,-4"/></g>';
        }
      }
      var d = div('k-ground');
      d.style.cssText = 'top:' + top.toFixed(0) + 'px;height:' + (H - top).toFixed(0) + 'px;z-index:' + (12 + layer * 10);
      d.innerHTML = '<svg viewBox="0 0 ' + W + ' ' + (H - top).toFixed(0) + '" preserveAspectRatio="none" aria-hidden="true">' + g + '</svg>';
    });
  })();

  /* ---- trees ---- */
  function birch(x, layer, ht){
    var base = onRidge(layer, x), w = layer >= 3 ? r(34, 42) : r(22, 28), lean = r(-1.2, 1.2);
    var t = div('k-tree k-birch');
    /* lenticels: short dark dashes, thicker low on the trunk, plus a few
       black chevrons where old branches fell away */
    var marks = '', y0 = 0;
    while(y0 < ht){
      y0 += r(14, 46);
      /* the svg overflows (for the branches), so a mark past the foot of the
         trunk would float on the ground below it. Still draw the same random
         numbers, so every tree after this one keeps its cut. */
      var mw = r(0.25, 0.7) * w, edge = rnd() < 0.5, mh = r(2, 3.6 + y0 / ht * 3);
      if(y0 + mh < ht - 14) marks += '<rect x="' + (edge ? 0 : w - mw).toFixed(1) + '" y="' + y0.toFixed(1) + '" width="' + mw.toFixed(1) + '" height="' + mh.toFixed(1) + '"/>';
      if(rnd() < 0.14){
        var cx = w * r(0.3, 0.7), cy = y0 + 10;
        if(cy + 3 < ht - 14) marks += '<polygon points="' + pt(cx - w * 0.28, cy - 7) + ' ' + pt(cx, cy + 3) + ' ' + pt(cx + w * 0.28, cy - 7) + ' ' + pt(cx, cy - 1) + '"/>';
      }
    }
    var br = '';
    for(var q = 0; q < 4; q++){
      var by2 = r(0.04, 0.55) * ht, side = rnd() < 0.5 ? -1 : 1, bl = r(40, 110), bx2 = side < 0 ? 0 : w;
      br += '<polygon class="br" points="' + pt(bx2, by2 + 8) + ' ' + pt(bx2 + side * bl, by2 - bl * 0.6) + ' ' + pt(bx2 + side * (bl - 4), by2 - bl * 0.6 + 6) + ' ' + pt(bx2, by2 + 15) + '"/>';
    }
    t.innerHTML = '<svg viewBox="-120 0 ' + (w + 240).toFixed(1) + ' ' + ht + '" aria-hidden="true">' + br
      + '<polygon class="trunk" points="' + pt(w * 0.12, 0) + ' ' + pt(w * 0.88, 0) + ' ' + pt(w, ht) + ' ' + pt(0, ht) + '"/>'
      + '<g class="mk">' + marks + '</g></svg>';
    t.style.cssText = 'left:' + (x - 120 - w / 2).toFixed(0) + 'px;top:' + (base - ht + 12).toFixed(0) + 'px;width:' + (w + 240).toFixed(0) + 'px;height:' + ht.toFixed(0) + 'px;'
      + 'z-index:' + (11 + layer * 10) + ';transform:rotate(' + lean.toFixed(2) + 'deg);transform-origin:50% 100%';
    return t;
  }
  function pine(x, layer, ht, color){
    var base = onRidge(layer, x), w = ht * 0.5, tiers = 4, poly = '';
    for(var i = 0; i < tiers; i++){
      var ty = ht * (i / tiers) * 0.8, tw = w * (0.45 + i / tiers * 0.55);
      poly += '<polygon points="' + pt(w / 2, ty) + ' ' + pt(w / 2 + tw / 2, ty + ht * 0.34) + ' ' + pt(w / 2 - tw / 2, ty + ht * 0.34) + '"/>';
    }
    poly += '<rect x="' + (w / 2 - ht * 0.03).toFixed(1) + '" y="' + (ht * 0.9).toFixed(1) + '" width="' + (ht * 0.06).toFixed(1) + '" height="' + (ht * 0.12).toFixed(1) + '"/>';
    var t = div('k-tree k-pine');
    t.innerHTML = '<svg viewBox="0 0 ' + w.toFixed(1) + ' ' + (ht * 1.02).toFixed(1) + '" fill="' + color + '" aria-hidden="true">' + poly + '</svg>';
    t.style.cssText = 'left:' + (x - w / 2).toFixed(0) + 'px;top:' + (base - ht + 8).toFixed(0) + 'px;width:' + w.toFixed(0) + 'px;height:' + (ht * 1.02).toFixed(0) + 'px;z-index:' + (11 + layer * 10);
  }
  reseed(7);
  if(has('birches')){
    var bf = knob('--birch-from', 70), bt = knob('--birch-to', 640);
    for(var i = 0; i < 4; i++){
      var bxp = bf + (bt - bf) * (i / 3) + r(-30, 30), bl2 = i % 2 ? 2 : 3;
      /* tall enough to leave the top of the frame: these are the near trees */
      birch(bxp, bl2, onRidge(bl2, bxp) + r(40, 120));
    }
  }
  reseed(8);
  if(has('pines')){
    var pa = knob('--pines-at', 1700);
    for(var p = 0; p < 7; p++){
      var px = pa + r(-210, 210), pl = p < 3 ? 1 : 2;
      pine(px, pl, pl === 1 ? r(110, 170) : r(170, 250), PALETTE.pines[pl - 1]);
    }
  }

  /* ---- the fox ---- */
  var FOX_SIT =
    /* tail first: it curls round in front of the paws */
    '<polygon class="rust" points="100,122 124,128 142,146 146,162 136,171 86,172 64,170 70,160 98,158 112,150"/>' +
    '<polygon class="cream" points="70,160 54,163 50,172 72,172"/>' +
    /* body and haunch */
    '<polygon class="rust" points="50,58 72,46 86,60 102,88 114,124 110,152 94,166 46,166 46,140 40,110 40,88"/>' +
    /* forelegs in dark socks */
    '<polygon class="tail" points="54,126 63,128 64,170 52,170"/>' +
    '<polygon class="sock" points="52,148 63.5,148 64,170 52,170"/>' +
    '<polygon class="rust" points="38,110 51,113 52,170 32,170 36,150"/>' +
    '<polygon class="sock" points="35,144 51.6,144 52,170 32,170 35,150"/>' +
    /* white bib */
    '<polygon class="cream" points="22,58 40,64 58,62 52,84 44,108 36,90 28,72"/>' +
    /* head and ears */
    '<polygon class="rust" points="6,53 28,38 38,6 50,25 61,3 69,30 73,46 61,61 40,65 18,60"/>' +
    '<polygon class="sock" points="39,13 46,26 41,27"/><polygon class="sock" points="61,10 65,29 59,28"/>' +
    '<polygon class="cream" points="6,53 18,60 32,60 22,55"/>' +
    '<polygon class="sock" points="4,52 9,50 10,55"/>' +
    '<polygon class="sock" points="26,45 33,43 31,47"/>';
  var FOX_SLEEP =
    /* curled nose-to-tail: the back is a low hump, the brush wraps round the
       front with its cream tip under the chin, one ear up */
    '<polygon class="rust" points="30,70 38,52 56,38 80,30 106,30 128,38 146,52 154,70 152,86 138,94 40,94"/>' +
    '<polygon class="tail" points="152,74 156,88 146,98 120,102 70,102 34,100 14,94 10,86 24,86 48,90 96,92 128,88 144,82"/>' +
    '<polygon class="cream" points="10,86 14,94 30,99 36,92 24,86"/>' +
    '<polygon class="rust" points="14,76 20,62 32,52 50,50 62,58 62,72 52,82 34,86 20,84"/>' +
    '<polygon class="rust" points="34,54 28,30 48,50"/><polygon class="sock" points="34,50 31,37 43,49"/>' +
    '<polygon class="cream" points="14,76 20,84 34,86 26,76"/>' +
    '<polygon class="sock" points="12,74 17,72 16,78"/>' +
    '<polygon class="sock" points="26,66 36,68 26,69"/>';
  /* The fox is a paper model built and rendered in Blender
     (blender/kindling_fox.py) and shipped as a stop-motion sprite sheet
     (scripts/kindling-sprites.py). `box` is the rendered frame in the same
     units as the SVG cut shapes above, `ground` the paw line in them. Keep in
     step with those two scripts. If a sheet fails to load, the flat SVG fox
     takes its place, so a missing file never leaves the ridge empty. */
  var FOX_SPRITES = {
    sit:   { src:'fox-sit.webp',   cols:8, rows:6, fps:8, x0:-10, y0:-14, w:170, h:196, ground:172, mid:75 },
    /* the same model lit by a campfire on its right, for night skies */
    night: { src:'fox-sit-night.webp', cols:8, rows:6, fps:8, x0:-10, y0:-14, w:170, h:196, ground:172, mid:75 },
    sleep: { src:'fox-sleep.webp', cols:6, rows:4, fps:8, x0:-8,  y0:-10, w:176, h:122, ground:104, mid:80 }
  };
  function fox(kind){
    var fx0 = knob('--fox-x', 1330), fs = knob('--fox-scale', 1), fl = knob('--fox-layer', 3), flip = knob('--fox-flip', 0) ? -1 : 1;
    var sleep = kind === 'sleep', S = FOX_SPRITES[sleep ? 'sleep' : SKY === 'night' ? 'night' : 'sit'], u = 1.25 * fs;
    var groundY = onRidge(fl, fx0) + 4 * fs;
    var f = div('k-fox' + (sleep ? ' sleep' : ''));
    f.style.cssText = 'left:' + (fx0 + (S.x0 - S.mid) * u).toFixed(1) + 'px;top:' + (groundY - (S.ground - S.y0) * u).toFixed(1) + 'px;'
      + 'width:' + (S.w * u).toFixed(1) + 'px;height:' + (S.h * u).toFixed(1) + 'px;z-index:' + (15 + fl * 10) + ';'
      + '--cols:' + S.cols + ';--rows:' + S.rows + ';--fps:' + S.fps + ';--frames:' + (S.cols * S.rows)
      + (flip < 0 ? ';transform:scaleX(-1)' : '');
    f.innerHTML = '<div class="k-spr"><div class="k-rows"><img alt="" src="' + S.src + '"></div></div>';
    f.querySelector('img').addEventListener('error', function(){
      var vw = sleep ? 160 : 150, vh = sleep ? 104 : 174;
      f.innerHTML = '<svg viewBox="' + (S.x0) + ' ' + (S.y0) + ' ' + S.w + ' ' + S.h + '" aria-hidden="true"><g class="body">' + (sleep ? FOX_SLEEP : FOX_SIT) + '</g></svg>';
      f.classList.add('flat');
    });
    return f;
  }
  if(has('fox')) fox('sit');
  if(has('foxsleep')) fox('sleep');

  reseed(9);
  /* ---- campfire ---- */
  if(has('fire')){
    var fxp = knob('--fire-x', 1250), fsc = knob('--fire-scale', 1), fyl = onRidge(4, fxp);
    var fw = 220 * fsc, fh = 260 * fsc;
    var fire = div('k-fire');
    var sparks = '';
    for(var z = 0; z < 7; z++) sparks += '<i style="left:' + r(38, 62).toFixed(0) + '%;--dx:' + r(-40, 40).toFixed(0) + 'px;animation-delay:-' + r(0, 3).toFixed(1) + 's;animation-duration:' + r(2.2, 3.6).toFixed(1) + 's"></i>';
    fire.innerHTML =
      '<div class="glow"></div>' +
      '<div class="flame f1"><svg viewBox="0 0 100 140"><polygon points="50,0 64,30 80,22 86,64 98,96 80,138 20,138 2,96 14,62 26,74 30,34 40,46"/></svg></div>' +
      '<div class="flame f2"><svg viewBox="0 0 100 140"><polygon points="52,20 62,50 74,46 78,84 84,112 70,138 30,138 16,110 24,82 34,90 40,56"/></svg></div>' +
      '<div class="flame f3"><svg viewBox="0 0 100 140"><polygon points="50,56 58,78 66,76 68,104 62,138 38,138 32,106 40,94"/></svg></div>' +
      '<div class="sparks">' + sparks + '</div>' +
      '<svg class="logs" viewBox="0 0 220 60"><polygon class="l1" points="18,40 196,8 204,24 26,56"/><polygon class="l2" points="24,10 200,46 194,60 16,26"/>' +
      '<circle class="end" cx="22" cy="48" r="9"/><circle class="end" cx="200" cy="52" r="8"/></svg>';
    fire.style.cssText = 'left:' + (fxp - fw / 2).toFixed(0) + 'px;top:' + (fyl - fh + 14 * fsc).toFixed(0) + 'px;width:' + fw.toFixed(0) + 'px;height:' + fh.toFixed(0) + 'px;z-index:56';
  }

  /* ---- a mug on a stump ---- */
  if(has('mug')){
    var mgx = knob('--mug-x', 1520), mgy = onRidge(4, mgx);
    var mug = div('k-mug',
      '<div class="steam"><i></i><i></i><i></i></div>' +
      '<svg viewBox="0 0 160 150" aria-hidden="true">' +
      '<polygon class="stump" points="10,96 150,96 144,150 16,150"/><ellipse class="ring" cx="80" cy="96" rx="70" ry="12"/>' +
      '<ellipse class="ring2" cx="80" cy="96" rx="40" ry="6"/>' +
      '<path class="mugh" d="M104 52 h12 a14 14 0 0 1 0 28 h-12" fill="none" stroke-width="8"/>' +
      '<polygon class="mugb" points="52,40 108,40 104,92 56,92"/><polygon class="band" points="54,58 106,58 105,68 55,68"/></svg>');
    mug.style.cssText = 'left:' + (mgx - 80) + 'px;top:' + (mgy - 160).toFixed(0) + 'px;z-index:57';
  }

  reseed(10);
  /* ---- falling (or blown) leaves ---- */
  var LEAF = [
    '<polygon points="0,-10 3,-4 9,-6 6,0 10,3 3,4 0,10 -3,4 -10,3 -6,0 -9,-6 -3,-4"/>',     /* maple */
    '<polygon points="0,-10 5,-6 4,-1 7,2 3,6 0,10 -3,6 -7,2 -4,-1 -5,-6"/>',                 /* oak */
    '<polygon points="0,-11 6,-3 4,6 0,11 -4,6 -6,-3"/>'                                      /* birch */
  ];
  var LEAFC = ['#B4532A', '#D99A3E', '#8E2C3A', '#F6C35B', '#C9692E'];
  if(has('leaves') || has('wind')){
    var lh = div('k-leaves' + (has('wind') ? ' wind' : '')), ls = '', count = has('wind') ? 26 : 16;
    for(var li = 0; li < count; li++){
      var size = r(18, 34), dur = has('wind') ? r(5, 9) : r(16, 28);
      ls += '<i style="left:' + r(-40, W).toFixed(0) + 'px;top:' + (has('wind') ? r(80, 900).toFixed(0) + 'px' : '-50px') + ';'
        + '--sway:' + r(30, 90).toFixed(0) + 'px;--spin:' + (rnd() < 0.5 ? '-' : '') + r(200, 540).toFixed(0) + 'deg;'
        + 'animation-duration:' + dur.toFixed(1) + 's;animation-delay:-' + r(0, dur).toFixed(1) + 's">'
        + '<b style="width:' + size.toFixed(0) + 'px;height:' + size.toFixed(0) + 'px;animation-duration:' + r(2.4, 4.6).toFixed(1) + 's">'
        + '<svg viewBox="-11 -11 22 22" fill="' + pick(LEAFC) + '">' + pick(LEAF) + '<line x1="0" y1="-7" x2="0" y2="11"/></svg></b></i>';
    }
    lh.innerHTML = ls;
  }

  /* ---- grain + vignette: one static layer each ---- */
  div('k-grain'); div('k-vignette');

  var nodes = Array.prototype.slice.call(frag.childNodes), old = built;
  built = nodes;
  if(fade && old.length && !still){
    /* same z-indexes, later in the DOM: the new scenery lands on top of the
       old one, fades in, and only then is the old one removed */
    /* a Web Animation, not a class: a class's `animation` would replace the
       clouds' and leaves' own drift instead of adding to it */
    nodes.forEach(function(n){ if(n.animate) n.animate([{ opacity:0 }, { opacity:1 }], { duration:3000, easing:'ease-in-out' }); });
    stage.insertBefore(frag, old[old.length - 1].nextSibling);
    setTimeout(function(){ old.forEach(function(n){ n.remove(); }); rehome(); }, 3200);
  } else {
    old.forEach(function(n){ n.remove(); });
    stage.insertBefore(frag, stage.firstChild);
  }
  return true;
  }
  if(!build(false)) return;
  window.KINDLING = { rebuild:function(){ return build(true); } };

  /* ---- geese: a skein crosses every minute or so ---- */
  if(has('geese') && !still && !calm){
    var GOOSE = '<svg viewBox="0 0 40 16"><polygon points="0,9 14,4 19,0 22,5 40,2 24,9 20,14 16,9"/></svg>';
    var flyGeese = function(){
      setTimeout(flyGeese, r(50000, 95000));
      /* an OBS source that is hidden can pause animations, so animationend
         never fires and skeins would pile up: never keep more than one */
      Array.prototype.forEach.call(stage.querySelectorAll('.k-geese'), function(old){ old.remove(); });
      var g = document.createElement('div');
      g.className = 'k-geese';
      var n2 = 5 + (rnd() * 4 | 0), html = '';
      for(var gi = 0; gi < n2; gi++){
        var row = Math.ceil(gi / 2), side = gi % 2 ? -1 : 1;
        html += '<i style="left:' + (row * 34) + 'px;top:' + (gi ? side * row * 18 : 0) + 'px;animation-delay:-' + r(0, .6).toFixed(2) + 's">' + GOOSE + '</i>';
      }
      g.innerHTML = html;
      g.style.cssText = 'top:' + r(70, 300).toFixed(0) + 'px;--dur:' + r(26, 34).toFixed(0) + 's';
      stage.appendChild(g);
      g.addEventListener('animationend', function(e){ if(e.target === g) g.remove(); });
    };
    setTimeout(flyGeese, r(5000, 12000));
  }

  /* ---- ?slots: outline what OBS puts on top of these scenes ---- */
  if(Q.has('slots')){
    [['chat column', 40, 240, 700, 800], ['spotify', 700, 925, 520, 155], ['base webcam', 1630, 890, 290, 190]].forEach(function(s){
      var d = document.createElement('div');
      d.className = 'k-slot'; d.textContent = s[0];
      d.style.cssText = 'left:' + s[1] + 'px;top:' + s[2] + 'px;width:' + s[3] + 'px;height:' + s[4] + 'px';
      stage.appendChild(d);
    });
  }
})();

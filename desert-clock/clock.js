/* Desert Clock: the 3D version of p2p1 (set the clock to 6:29 and hold it).
   The hallway never moves and the camera is fixed, so Blender drew it once and
   it is used as a picture. The game is always sideways (see #stage in index.html). Only the hands, their shadow and the lantern light
   are live. That is what keeps it light on a phone.
   Solving it fades to a third picture, the win state.
   scene.js holds the hands and the camera, written by desert-clock-src/export.py. */
(() => {
  const TARGET_H = 6, TARGET_M = 29, HOLD_MS = 3000, START = 10 * 60 + 10;
  const $ = id => document.getElementById(id), cv = $('c'), D = DESERT_CLOCK;
  const gl = cv.getContext('webgl', { antialias: true, alpha: false, stencil: true });
  if (!gl) { $('fail').textContent = 'This browser can’t show the 3D clock.'; return; }

  // ── shaders ──
  const program = (vs, fs) => {
    const p = gl.createProgram();
    for (const [t, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, 'precision highp float;' + fs]]) {
      const s = gl.createShader(t); gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(s));
      gl.attachShader(p, s);
    }
    gl.bindAttribLocation(p, 0, 'a'); gl.bindAttribLocation(p, 1, 'n'); gl.linkProgram(p);
    const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); }
    return { p, u };
  };
  // the room: lanterns low mixed with lanterns full
  const room = program(
    'attribute vec3 a;uniform vec2 crop;uniform vec2 off;varying vec2 v;void main(){v=a.xy*.5+.5;gl_Position=vec4(a.xy*crop+off,0.,1.);}',
    `uniform sampler2D full,dim,won;uniform float glow;uniform float win;varying vec2 v;
     void main(){gl_FragColor=vec4(mix(mix(texture2D(dim,v).rgb,texture2D(full,v).rgb,glow),texture2D(won,v).rgb,win),1.);}`);
  // hands: turned about the clock's centre, then through Blender's own camera
  const VS = `attribute vec3 a;attribute vec3 n;uniform mat4 mvp;uniform vec3 centre;uniform vec2 rot;uniform vec3 shift;uniform vec2 crop;uniform vec2 off;
     varying vec3 N;varying vec3 P;varying vec3 L;
     void main(){L=a;vec3 q=vec3(a.x*rot.x+a.z*rot.y,a.y,-a.x*rot.y+a.z*rot.x);N=vec3(n.x*rot.x+n.z*rot.y,n.y,-n.x*rot.y+n.z*rot.x);
     P=q+centre+shift;gl_Position=mvp*vec4(P,1.);gl_Position.xy=gl_Position.xy*crop+off*gl_Position.w;}`;
  const metal = program(VS,   // flat cartoon gold: the same hard steps as desert-clock-src/cartoon.py
    `uniform float win;varying vec3 N;varying vec3 P;varying vec3 L;
     void main(){vec3 n=normalize(N);float lit=step(.30,dot(n,normalize(vec3(-2.,-3.4,3.)))),band=step(.45,sin(n.x*5.5+.6));
       vec3 c=vec3(.969,.769,.263)*mix(vec3(.77,.56,.65),vec3(1.,.94,.82),lit)*(1.-.2*band);
       gl_FragColor=vec4(mix(c,c*.35+vec3(.65,.60,.38),win*.4),1.);}`);
  const flat = program(VS, 'uniform vec3 k;void main(){gl_FragColor=vec4(k,1.);}');

  // ── shapes ──
  const buffer = data => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.STATIC_DRAW); return b; };
  const solid = (V, F, smooth) => {
    const face = F.map(f => { const [p, q, r] = f.map(i => V[i]), a = q.map((x, i) => x - p[i]), b = r.map((x, i) => x - p[i]);
      let n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; const l = Math.hypot(...n) || 1; n = n.map(x => x / l);
      return n[1] > 0 ? n.map(x => -x) : n; }); // everything faces the player
    const sum = smooth && V.map(() => [0, 0, 0]);
    if (smooth) F.forEach((f, k) => f.forEach(i => face[k].forEach((x, j) => { sum[i][j] += x; })));
    const out = []; F.forEach((f, k) => f.forEach(i => out.push(...V[i], ...(smooth ? sum[i] : face[k]))));
    return { b: buffer(out), n: F.length * 3 };
  };
  const lift = ([x, z, h]) => [x, -h, z];
  const hourHand = solid(D.hour[0].map(lift), D.hour[1]), minuteHand = solid(D.minute[0].map(lift), D.minute[1]), cap = solid(D.cap[0], D.cap[1], true);
  const quad = { b: buffer([-1, -1, 0, 0, 0, 0, 1, -1, 0, 0, 0, 0, -1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0]), n: 4 };
  const drawShape = (s, mode = gl.TRIANGLES) => {
    gl.bindBuffer(gl.ARRAY_BUFFER, s.b); gl.enableVertexAttribArray(0); gl.enableVertexAttribArray(1);
    gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12); gl.drawArrays(mode, 0, s.n);
  };

  // ── pictures ── the bright one is shown as soon as it arrives; the dim one, for the flicker, joins later
  const stage = $('stage'), cam = D.camera; let tex = null, won = null;
  stage.style.backgroundImage = `url(${D.blur})`;   // a tiny blurred copy fills the wait
  const load = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
  const texture = img => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; };
  load(D.pictures[0]).then(im => { const t = texture(im); tex = [t, t]; cv.classList.add('on'); wake(); return load(D.pictures[1]).then(d => { tex = [t, texture(d)]; wake(); }, () => {}).then(() => load(D.pictures[2])).then(w => { won = texture(w); wake(); }, () => {}); },
    () => { $('fail').textContent = 'The picture didn’t load. Check the connection and refresh.'; });

  // project a point of the wall with Blender's camera
  const project = p => { const r = cam.mvp.map(m => m[0] * p[0] + m[1] * p[1] + m[2] * p[2] + m[3]); return [r[0] / r[3], r[1] / r[3]]; };
  let W = 1, H = 1, turned = false, crop = [1, 1], off = [0, 0];
  const RES = 2;   // sharpness limit: more is hard to see and costs battery
  function layout() {
    turned = innerHeight > innerWidth; W = turned ? innerHeight : innerWidth; H = turned ? innerWidth : innerHeight;
    stage.classList.toggle('turned', turned); Object.assign(stage.style, { width: W + 'px', height: H + 'px', transform: turned ? `translateX(${H}px) rotate(90deg)` : 'none' });
    const s = Math.min(devicePixelRatio || 1, RES), cw = Math.round(W * s), ch = Math.round(H * s); if (cv.width !== cw || cv.height !== ch) { cv.width = cw; cv.height = ch; }
    // fill the screen, keeping the clock as close to the middle as the picture allows
    const k = W / H / cam.aspect; crop = k > 1 ? [1, k] : [1 / k, 1];
    const c = project(D.clock); off = crop.map((q, i) => Math.max(1 - q, Math.min(q - 1, -c[i] * q)));
  }
  // where the clock's centre is on the stage, and where a touch is on the stage
  const centre = () => { const c = project([D.clock[0], D.ym, D.clock[2]]); return [(c[0] * crop[0] + off[0] + 1) / 2 * W, (1 - (c[1] * crop[1] + off[1])) / 2 * H]; };
  const onStage = (x, y) => turned ? [y, H - x] : [x, y];

  // ── the puzzle ──
  let total = START, solved = false, holdSince = 0, drag = false, winAt = 0, holdTimer = 0;
  const atTarget = () => total === TARGET_H * 60 + TARGET_M;
  function changed() {
    cv.setAttribute('aria-valuenow', total); cv.setAttribute('aria-valuetext', `${Math.floor(total / 60) || 12}:${String(total % 60).padStart(2, '0')}`);
    // no hint while it is being held: the wait stays invisible
    if (!atTarget()) { clearTimeout(holdTimer); holdSince = 0; }
    else if (!holdSince) { holdSince = performance.now(); holdTimer = setTimeout(win, HOLD_MS); }
    wake();
  }
  function win() {
    solved = true; drag = false; cv.classList.remove('drag'); winAt = performance.now(); $('msg').textContent = 'انفتح القفل!'; $('msg').classList.add('on');
    if (parent !== window) parent.postMessage({ type: 'puzzle-solved', chunk: 'p2p1' }, '*'); wake();
  }
  function reset() { clearTimeout(holdTimer); solved = false; holdSince = 0; winAt = 0; total = START; $('msg').classList.remove('on'); $('msg').textContent = ''; changed(); }
  const step = d => { if (!solved && d) { total = (total + d + 720) % 720; changed(); } };
  const pointerDeg = e => { const [x, y] = onStage(e.clientX, e.clientY), c = centre(); return (Math.atan2(y - c[1], x - c[0]) * 180 / Math.PI + 450) % 360; };
  const move = e => { let d = Math.round(pointerDeg(e) / 6) % 60 - total % 60; if (d > 30) d -= 60; else if (d < -30) d += 60; step(d); };
  cv.addEventListener('pointerdown', e => { if (solved || !tex) return; drag = true; cv.setPointerCapture(e.pointerId); cv.classList.add('drag'); move(e); });
  cv.addEventListener('pointermove', e => { if (drag) move(e); });
  for (const t of ['pointerup', 'pointercancel']) cv.addEventListener(t, () => { drag = false; cv.classList.remove('drag'); });
  cv.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1, PageUp: 30, PageDown: -30 }[e.key]; if (d) { e.preventDefault(); step(d); } });
  $('reset').onclick = reset;

  // ── drawing: only as often as needed ──
  // moving hands: every frame. Lanterns alone: 12 a second. Hidden page: never.
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let shownM = START, queued = 0, timer = 0, frames = 0;
  const wake = () => { clearTimeout(timer); timer = 0; if (!queued && !document.hidden) queued = requestAnimationFrame(frame); };
  const flicker = t => .55 + .25 * Math.sin(t * 2.1) + .12 * Math.sin(t * 5.3 + 1) + .08 * Math.sin(t * 11.7 + 2);
  function place(s, y, deg, mvp, shift) {
    const a = deg * Math.PI / 180; gl.useProgram(s.p); gl.uniformMatrix4fv(s.u.mvp, false, mvp); gl.uniform3fv(s.u.centre, D.clock); gl.uniform2f(s.u.rot, Math.cos(a), Math.sin(a));
    gl.uniform2fv(s.u.crop, crop); gl.uniform2fv(s.u.off, off); gl.uniform3fv(s.u.shift, shift);
  }
  // one crisp shadow on the dial for both hands together; the stencil keeps overlaps from darkening twice
  function shadows(hands, mvp) {
    gl.enable(gl.BLEND); gl.blendFunc(gl.ZERO, gl.SRC_COLOR); gl.enable(gl.STENCIL_TEST); gl.clear(gl.STENCIL_BUFFER_BIT); gl.stencilFunc(gl.EQUAL, 0, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.INCR);
    for (const [shape, y, deg] of hands) { const h = -.0945 - y; place(flat, y, deg, mvp, [h * .59, -.0965, -h * .88]); gl.uniform3f(flat.u.k, .62, .48, .74); drawShape(shape); }
    gl.disable(gl.STENCIL_TEST); gl.disable(gl.BLEND);
  }
  function frame(now) {
    queued = 0; layout(); if (!tex) return; frames++;
    // hands glide to the minute they were set to, the short way round
    let d = ((total - shownM) % 720 + 1080) % 720 - 360; const moving = Math.abs(d) > .01; shownM = moving ? (shownM + d * .4 + 720) % 720 : total;
    const w = winAt ? Math.min((now - winAt) / 1400, 1) : 0, winGlow = w * w * (3 - 2 * w), glow = still ? .8 : flicker(now / 1000);
    gl.viewport(0, 0, cv.width, cv.height); gl.disable(gl.DEPTH_TEST);
    gl.useProgram(room.p); gl.uniform2fv(room.u.crop, crop); gl.uniform2fv(room.u.off, off); gl.uniform1f(room.u.glow, glow); gl.uniform1f(room.u.win, won ? winGlow : 0);
    [...tex, won || tex[0]].forEach((t, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); }); gl.uniform1i(room.u.full, 0); gl.uniform1i(room.u.dim, 1); gl.uniform1i(room.u.won, 2);
    drawShape(quad, gl.TRIANGLE_STRIP);
    const m = cam.mvp, mvp = new Float32Array([0, 1, 2, 3].flatMap(c => m.map(r => r[c])));
    const hands = [[hourHand, D.yh, shownM / 2], [minuteHand, D.ym, shownM % 60 * 6]]; shadows(hands, mvp);
    for (const [shape, y, deg] of hands) { place(metal, y, deg, mvp, [0, y, 0]); gl.uniform1f(metal.u.win, winGlow); drawShape(shape); }
    // the cap keeps its own depth so its rim hides behind its dome
    gl.enable(gl.DEPTH_TEST); gl.clear(gl.DEPTH_BUFFER_BIT); gl.useProgram(metal.p); gl.uniform2f(metal.u.rot, 1, 0); gl.uniform3f(metal.u.shift, 0, 0, 0); drawShape(cap);
    if (moving || (winAt && w < 1)) wake(); else if (!still && !document.hidden) timer = setTimeout(wake, 80);
  }
  addEventListener('resize', wake); document.addEventListener('visibilitychange', wake);
  cv.addEventListener('webglcontextlost', () => location.reload());

  window.__clockTest = (h, m) => { if (h != null) { total = (h % 12) * 60 + m; changed(); }
    return { total, solved, holding: !!holdSince, frames, ready: !!won, turned, size: [W, H], centre: centre() }; };
  changed();
})();

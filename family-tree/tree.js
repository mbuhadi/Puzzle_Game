/* Family Tree: the 3D version of p1p1. Names on rocks are carried from the table to the stands of the painting.
   The camera is fixed, so Blender drew the room once. Only the rocks and their shadows are live 3D, and a picture
   is drawn only when something moves, which keeps it light on a phone.
   scene.js holds the camera, the stands and the rocks, written by family-tree-src/export.py.

   To change the painting's background, replace background.webp (any size; it is cropped to fit, and shown at 80%). */
(() => {
  const BACKGROUND = 'background.webp';
  // The name each stand wants, in the order of `nodes` in family-tree-src/layout.json. Same answer as TREE_CORRECT in puzzles_curated.html.
  const ANSWER = ['عيسى', 'فيصل', 'عبدالعزيز', null, 'غازي', 'مشاري', 'عيسى', 'رزان', 'عيسى', null];   // null: P1 gives this name
  const $ = id => document.getElementById(id), cv = $('c'), D = FAMILY_TREE, [EX, EY, EZ] = D.eye;
  const gl = cv.getContext('webgl', { antialias: true, alpha: false });
  if (!gl) { $('fail').textContent = 'This browser can’t show this 3D puzzle.'; return; }

  // ── shaders ──
  const LIGHTS = `const vec3 SUN=vec3(-.4037,-.6862,.6055);const vec3 SOFT=vec3(-.4174,-.5217,.7441);
    vec2 along(vec3 p,vec3 s){return p.xz-s.xz*(p.y/s.y);}                         // where a light's ray through p meets the wall
    vec4 onMap(vec3 p,vec3 s){return vec4(along(p,s)/vec2(3.,1.5)-vec2(0.,1.2667),-p.y/.7*2.-1.,1.);}`;
  const SHADE = LIGHTS + `uniform sampler2D sunMap,softMap;
    float cover(sampler2D m,vec3 p,vec3 s,float gap){vec2 t=(onMap(p,s).xy*.5+.5)*vec2(2048.,1024.)-.5,f=fract(t);t=(floor(t)+.5)/vec2(2048.,1024.);vec2 e=vec2(1./2048.,1./1024.);float h=-p.y/.7+gap;
      vec4 k=vec4(step(h,texture2D(m,t).r),step(h,texture2D(m,t+vec2(e.x,0.)).r),step(h,texture2D(m,t+vec2(0.,e.y)).r),step(h,texture2D(m,t+e).r));
      return smoothstep(.3,.7,mix(mix(k.x,k.y,f.x),mix(k.z,k.w,f.x),f.y));}
    vec3 tone(float a,float b){return mix(mix(vec3(.541,.373,.604),vec3(.773,.565,.651),b),vec3(1.,.94,.82),a);}`;   // the same hard steps as p1.py
  const program = (vs, fs) => {
    const p = gl.createProgram();
    for (const [t, src] of [[gl.VERTEX_SHADER, 'precision highp float;' + vs], [gl.FRAGMENT_SHADER, 'precision highp float;' + fs]]) {
      const s = gl.createShader(t); gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(s));
      gl.attachShader(p, s);
    }
    ['a', 'n', 't'].forEach((n, i) => gl.bindAttribLocation(p, i, n)); gl.linkProgram(p);
    const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); }
    return { p, u };
  };
  const PLACE = `attribute vec3 a;attribute vec3 n;attribute vec2 t;uniform vec3 at;uniform vec2 turn,tilt;
    vec3 spin(vec3 p){p=vec3(p.x*tilt.x+p.z*tilt.y,p.y,p.z*tilt.x-p.x*tilt.y);return vec3(p.x*turn.x-p.y*turn.y,p.x*turn.y+p.y*turn.x,p.z);}`;
  const shadow = program(LIGHTS + PLACE + 'uniform float soft;varying float h;void main(){vec3 p=spin(a*.25*2.048)+at;h=-p.y/.7;gl_Position=onMap(p,soft>.5?SOFT:SUN);gl_Position.z*=-1.;}',
    'varying float h;void main(){gl_FragColor=vec4(h,0.,0.,1.);}');
  const room = program('attribute vec3 a;uniform vec2 crop,off;varying vec2 v;void main(){v=(a.xy-off)/crop;gl_Position=vec4(a.xy,0.,1.);}',
    SHADE + `uniform sampler2D room,light,depth,back;uniform vec3 eye;uniform vec3 view;uniform vec4 rect;uniform vec2 fit;uniform float opacity,win;varying vec2 v;
     void main(){vec2 q=v*.5+.5;vec3 l=texture2D(light,q).rgb;float y=-texture2D(depth,q).r*.7;
       vec3 wall=vec3(v.x*view.x*.5,0.,view.z+v.y*view.y*.5),p=eye+(wall-eye)*((y-eye.y)/-eye.y);          // the real place this pixel shows
       vec3 was=tone(l.r,l.g),now=tone(min(l.r,1.-cover(sunMap,p,SUN,.012)),min(l.g,1.-cover(softMap,p,SOFT,.012)));
       vec2 b=(p.xz-rect.xy)/rect.zw;vec3 paint=mix(vec3(1.,.945,.816),texture2D(back,(b-.5)*fit+.5).rgb,opacity);
       vec3 c=mix(paint*now,texture2D(room,q).rgb*now/was,l.b);
       gl_FragColor=vec4(c+(1.-c)*vec3(.16,.13,.05)*win*(1.-l.b*.6),1.);}`);
  const rock = program(PLACE + `uniform mat4 mvp;uniform vec2 crop,off;varying vec3 N,P;varying vec2 T;
     void main(){P=spin(a*.25*2.048)+at;N=spin(n);T=t*2.048;gl_Position=mvp*vec4(P,1.);gl_Position.xy=gl_Position.xy*crop+off*gl_Position.w;}`,
    SHADE + `uniform sampler2D names,depth;uniform vec2 cell,size,crop,off;uniform float win;varying vec3 N,P;varying vec2 T;
     float hard(float e,float x){return smoothstep(e-.02,e+.02,x);}
     void main(){vec2 v=(gl_FragCoord.xy/size*2.-1.-off)/crop;if(-P.y/.7+.012<texture2D(depth,v*.5+.5).r)discard;   // behind something in the room
       vec3 n=normalize(N);vec3 c=texture2D(names,(cell+clamp(T,.01,.99))/vec2(2.,3.)).rgb;
       float ink=1.-smoothstep(.25,.5,c.g);c=mix(c,mix(c*.58,vec3(1.,.843,.4),ink),win);                  // solved: they turn into set stones
       float a=hard(.30,dot(n,SUN))*(1.-cover(sunMap,P,SUN,.06)),b=hard(.26,dot(n,SOFT))*(1.-cover(softMap,P,SOFT,.06)),up=dot(n,vec3(-.351,-.251,.902));
       c*=tone(a,b);c+=(1.-c)*hard(.62,up)*.38;c*=1.-.22*hard(.12,-up);gl_FragColor=vec4(c,1.);}`);

  // ── shapes and pictures ──
  const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;
  const fill = (kind, data) => { const b = gl.createBuffer(); gl.bindBuffer(kind, b); gl.bufferData(kind, data, gl.STATIC_DRAW); return b; };
  const quad = fill(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0]));
  const rocks = D.rocks.map((r, i) => { const f = new Uint16Array(bytes(r.f)); return { i, name: r.name, cell: [r.cell % 2, 2 - (r.cell >> 1)], v: fill(gl.ARRAY_BUFFER, new Int16Array(bytes(r.v))), f: fill(gl.ELEMENT_ARRAY_BUFFER, f), n: f.length }; });
  const spots = D.rocks.map(r => ({ at: r.home, turn: r.turn }));                                     // places on the table
  D.stands.forEach((at, i) => { if (ANSWER[i]) spots.push({ at, turn: 0, wants: ANSWER[i] }); });      // then the empty stands
  const load = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error(src)); i.src = src; });
  const texture = (img, filter = gl.LINEAR) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    if (img) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 2048, 1024, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, filter], [gl.TEXTURE_MAG_FILTER, filter], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; };
  const maps = [0, 1].map(() => { const t = texture(null, gl.NEAREST), fb = gl.createFramebuffer(), d = gl.createRenderbuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
    gl.bindRenderbuffer(gl.RENDERBUFFER, d); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, 2048, 1024); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, d); return { t, fb }; });
  let pics = null, fit = [1, 1];
  Promise.all(['room.webp', 'light.webp', 'depth.webp', BACKGROUND, 'names.webp'].map(load)).then(im => {
    pics = im.map((m, i) => texture(m, i === 2 ? gl.NEAREST : gl.LINEAR));
    const k = im[3].width / im[3].height / (D.canvas[2] / D.canvas[3]); fit = k > 1 ? [1 / k, 1] : [1, k];   // crop, never stretch
    cv.classList.add('on'); wake();
  }).catch(() => { $('fail').textContent = 'The picture didn’t load. Check the connection and refresh.'; });

  // ── the view ── Blender's camera: it looks straight at the wall
  const NEAR = 1, FAR = 10, hx = D.vw / 2 / -EY, hz = D.vh / 2 / -EY, sx = -EX / -EY, sz = (D.cz - EZ) / -EY;   // slopes per step away from the eye
  // clip = mvp * (x, y, z, 1), written column by column
  const A = (FAR + NEAR) / (FAR - NEAR), B = -2 * FAR * NEAR / (FAR - NEAR);
  const mvp = new Float32Array([1 / hx, 0, 0, 0, -sx / hx, -sz / hz, A, 1, 0, 1 / hz, 0, 0, (-EX + sx * EY) / hx, (-EZ + sz * EY) / hz, B - A * EY, -EY]);
  const project = p => { const d = p[1] - EY; return [((p[0] - EX) / d - sx) / hx, ((p[2] - EZ) / d - sz) / hz]; };
  let W = 1, H = 1, turned = false, crop = [1, 1], off = [0, 0];
  const RES = 2, KEEP = .85;   // sharpness limit; and the middle part of the width that always has to show (all the rocks)
  function layout() {
    turned = innerHeight > innerWidth; W = turned ? innerHeight : innerWidth; H = turned ? innerWidth : innerHeight;
    $('stage').classList.toggle('turned', turned); Object.assign($('stage').style, { width: W + 'px', height: H + 'px', transform: turned ? `translateX(${H}px) rotate(90deg)` : 'none' });
    const s = Math.min(devicePixelRatio || 1, RES), cw = Math.round(W * s), ch = Math.round(H * s); if (cv.width !== cw || cv.height !== ch) { cv.width = cw; cv.height = ch; }
    const k = W / H / (D.vw / D.vh), x = Math.max(1, Math.min(1 / k, 1 / KEEP)); crop = [x, x * k];
    off = [0, crop[1] < 1 ? -(1 - crop[1]) : 0];   // on a squarer screen the table stays at the bottom and the wall goes on above
  }
  const pointer = e => { const [x, y] = turned ? [e.clientY, H - e.clientX] : [e.clientX, e.clientY]; return [(x / W * 2 - 1 - off[0]) / crop[0], (1 - y / H * 2 - off[1]) / crop[1]]; };
  const along = ([u, v], y) => [EX + (u * hx + sx) * (y - EY), y, EZ + (v * hz + sz) * (y - EY)];   // the point under the finger, at a distance

  // ── the puzzle ──
  const RW = .405, RH = .205, CARRY = -.50, MID = RH / 2;
  const now = () => performance.now(), ease = t => 1 - (1 - t) ** 3, still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let held = null, solved = false, winAt = 0;
  // pose: where a rock is now. It travels from `from` to its spot.
  const pose = (r, t) => { const s = spots[r.spot]; if (r === held) { const k = Math.min((t - r.since) / 130, 1); return { at: r.hand.map((c, i) => r.from.at[i] + (c - r.from.at[i]) * (i === 1 ? ease(k) : 1)), turn: r.from.turn * (1 - k), tilt: .05 * k, busy: k < 1 }; }
    const k = still ? 1 : Math.min((t - r.since) / r.time, 1), e = ease(k); return { at: s.at.map((c, i) => r.from.at[i] + (c - r.from.at[i]) * e), turn: r.from.turn + (s.turn - r.from.turn) * e, tilt: r.from.tilt * (1 - e), busy: k < 1 }; };
  const go = (r, spot, time) => { const p = pose(r, now()); r.from = p; r.spot = spot; r.since = now(); r.time = time; };
  function reset() {
    const first = rocks[0].spot === undefined; held = null; solved = false; winAt = 0; $('msg').classList.remove('on'); $('msg').textContent = ''; cv.classList.remove('drag');
    rocks.forEach((r, i) => { if (first) { r.spot = i; r.from = { ...spots[i], tilt: 0 }; r.since = -1e9; r.time = 1; } else go(r, i, 380); }); wake();
  }
  const pick = m => { let best = null, near = 1; const t = now(); for (const r of rocks) { const p = pose(r, t).at, c = project([p[0], p[1] - .1, p[2] + MID]), s = -EY / (p[1] - .1 - EY), d = Math.max(Math.abs(m[0] - c[0]) * D.vw / 2 / (RW * s * .56), Math.abs(m[1] - c[1]) * D.vh / 2 / (RH * s * .72)); if (d < near) { near = d; best = r; } } return best; };
  function carry(m) { const p = along([m[0] + held.grip[0], m[1] + held.grip[1]], CARRY); held.hand = [Math.max(-2.1, Math.min(2.1, p[0])), CARRY, Math.max(D.table + .02, Math.min(2.72, p[2] - MID))]; wake(); }
  cv.addEventListener('pointerdown', e => {
    if (solved || held || !pics || (e.pointerType === 'mouse' && e.button)) return; const m = pointer(e), r = pick(m); if (!r) return; e.preventDefault();
    const p = pose(r, now()), c = project([p.at[0], p.at[1], p.at[2] + MID]); r.from = p; r.since = now(); r.grip = [c[0] - m[0], c[1] - m[1]]; held = r; held.id = e.pointerId; cv.setPointerCapture(e.pointerId); cv.classList.add('drag'); carry(m);
  });
  cv.addEventListener('pointermove', e => { const m = pointer(e); if (held) { if (e.pointerId === held.id) carry(m); } else if (e.pointerType === 'mouse') cv.classList.toggle('over', !solved && !!pick(m)); });
  function drop(e) {
    if (!held || e.pointerId !== held.id) return; const r = held, c = project([r.hand[0], CARRY, r.hand[2] + MID]), was = r.spot; cv.classList.remove('drag');
    let to = -1, near = 1;
    if (e.type === 'pointerup') spots.forEach((s, i) => { if (!s.wants) return; const q = project([s.at[0], s.at[1], s.at[2] + MID]), d = Math.hypot((c[0] - q[0]) * D.vw / 2 / .27, (c[1] - q[1]) * D.vh / 2 / .20); if (d < near) { near = d; to = i; } });
    const other = to >= 0 && rocks.find(o => o !== r && o.spot === to);
    if (to < 0) { near = 1e9; spots.forEach((s, i) => { if (s.wants || rocks.some(o => o !== r && o.spot === i)) return; const d = Math.abs(project(s.at)[0] - c[0]); if (d < near) { near = d; to = i; } }); }   // anywhere else: down onto the table
    go(r, to, spots[to].wants ? 150 : 260); held = null;
    if (other) go(other, was, 300);   // the two change places
    if (spots.every((s, i) => !s.wants || rocks.some(o => o.spot === i && o.name === s.wants))) win();
    wake();
  }
  for (const t of ['pointerup', 'pointercancel']) cv.addEventListener(t, drop);
  function win() { solved = true; winAt = now() + 200; cv.classList.remove('over'); $('msg').textContent = 'تم حل الأحجية!'; $('msg').classList.add('on'); if (parent !== window) parent.postMessage({ type: 'puzzle-solved', chunk: 'p1p1' }, '*'); }
  $('reset').onclick = reset;

  // ── drawing: only when something moves ──
  let queued = 0, frames = 0;
  function wake() { if (!queued && !document.hidden) queued = requestAnimationFrame(frame); }
  function shape(r, p, s) {
    gl.bindBuffer(gl.ARRAY_BUFFER, r.v); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, r.f); [[3, 0], [3, 6], [2, 12]].forEach(([n, o], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.SHORT, true, 16, o); });
    gl.uniform3fv(s.u.at, p.at); gl.uniform2f(s.u.turn, Math.cos(p.turn), Math.sin(p.turn)); gl.uniform2f(s.u.tilt, Math.cos(p.tilt), Math.sin(p.tilt)); gl.drawElements(gl.TRIANGLES, r.n, gl.UNSIGNED_SHORT, 0);
  }
  const use = (s, tex) => { gl.useProgram(s.p); Object.entries(tex).forEach(([n, t], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(s.u[n], i); }); };
  function frame() {
    queued = 0; layout(); if (!pics) return; frames++;
    const t = now(), P = rocks.map(r => pose(r, t)), w = winAt ? Math.max(0, Math.min((t - winAt) / 700, 1)) : 0, glow = w * w * (3 - 2 * w);
    gl.enable(gl.DEPTH_TEST); gl.useProgram(shadow.p); gl.viewport(0, 0, 2048, 1024); for (let i = 0; i < 3; i++) { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, null); } gl.clearColor(0, 0, 0, 1);
    maps.forEach((m, i) => { gl.bindFramebuffer(gl.FRAMEBUFFER, m.fb); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.uniform1f(shadow.u.soft, i); rocks.forEach((r, k) => shape(r, P[k], shadow)); });
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, cv.width, cv.height); gl.clear(gl.DEPTH_BUFFER_BIT); gl.disable(gl.DEPTH_TEST);
    use(room, { room: pics[0], light: pics[1], depth: pics[2], back: pics[3], sunMap: maps[0].t, softMap: maps[1].t });
    gl.uniform3fv(room.u.eye, D.eye); gl.uniform3f(room.u.view, D.vw, D.vh, D.cz); gl.uniform4fv(room.u.rect, D.canvas); gl.uniform2fv(room.u.fit, fit); gl.uniform1f(room.u.opacity, D.opacity); gl.uniform1f(room.u.win, glow); gl.uniform2fv(room.u.crop, crop); gl.uniform2fv(room.u.off, off);
    gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.disableVertexAttribArray(1); gl.disableVertexAttribArray(2); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    gl.enable(gl.DEPTH_TEST); use(rock, { names: pics[4], depth: pics[2], sunMap: maps[0].t, softMap: maps[1].t });
    gl.uniformMatrix4fv(rock.u.mvp, false, mvp); gl.uniform2fv(rock.u.crop, crop); gl.uniform2fv(rock.u.off, off); gl.uniform2f(rock.u.size, cv.width, cv.height); gl.uniform1f(rock.u.win, glow);
    rocks.forEach((r, k) => { gl.uniform2fv(rock.u.cell, r.cell); shape(r, P[k], rock); });
    if (P.some(p => p.busy) || (winAt && w < 1)) wake();
  }
  addEventListener('resize', wake); document.addEventListener('visibilitychange', wake);
  cv.addEventListener('webglcontextlost', () => location.reload());

  // for tests: what is where, and the screen place of each rock and spot
  window.__treeTest = () => { const page = p => { const c = project([p[0], p[1] - .06, p[2] + MID]), x = (c[0] * crop[0] + off[0] + 1) / 2 * W, y = (1 - c[1] * crop[1] - off[1]) / 2 * H; return turned ? [H - y, x] : [x, y]; };
    return { ready: !!pics, solved, turned, frames, rocks: rocks.map(r => ({ name: r.name, spot: r.spot, xy: page(pose(r, now()).at) })), spots: spots.map(s => ({ wants: s.wants || null, xy: page(s.at) })) }; };
  reset();
})();

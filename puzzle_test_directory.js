/* Puzzle Test Page: every given / problem with a tag (p11g1, p11p1…) in the
   Puzzle Directory, to try and to edit. Nothing is stored here. "Try it" shows
   puzzles_curated.html?chunk=<tag> (what the game shows) and "Edit" shows
   puzzles_curated.html?edit=<tag> (the Directory's own editor), so an edit made
   on either page is the same edit. */
(() => {
  const $ = id => document.getElementById(id);
  const make = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };

  // pictures: a copy this browser saved in the last few minutes wins (the site takes a minute to catch up)
  const pictures = (() => {
    try { const j = JSON.parse(localStorage.getItem('puzzlePicturesSaved') || 'null'); if (j && Date.now() - j.at < 10 * 60 * 1000) return j.map; } catch (e) {}
    return typeof PUZZLE_PICTURES !== 'undefined' ? PUZZLE_PICTURES : {};
  })();
  // 'ready' (something to play or read), 'picture' (only art so far) or 'none'
  function statusOf(chunk, id) {
    const own = [...chunk.childNodes].filter(n => (n.nodeType === 1 ? !n.matches('.clabel') && !(n.matches('.studio-board') && !n.children.length) : n.nodeType === 3 && n.textContent.trim()));
    const text = own.map(n => n.textContent).join('').trim();
    if (own.length && !/^(this is a placeholder for \S+|not yet implemented\.?)$/i.test(text)) return 'ready';
    return (pictures[id] || []).length ? 'picture' : 'none';
  }
  const STATUS = { ready: 'Ready to try', picture: 'Picture only', none: 'Not made yet' };

  const drawThumb = (canvas, id) => TH.load(id).then(e => { if (e && e.canvas) canvas.getContext('2d').drawImage(e.canvas, 0, 0); });
  const byTag = {};
  for (const p of PUZZLES) {
    const holder = document.createElement('template');   // read without loading its pictures
    holder.innerHTML = (p.given || '') + (p.problem || '');
    const chunks = [...holder.content.querySelectorAll('.chunk')].filter(c => c.querySelector('.clabel'));
    if (!chunks.length) continue;
    const group = make('details', 'group'), head = make('summary'), grid = make('div', 'items'), name = make('span', 'name', p.name || '؟؟؟');
    name.dir = 'auto';
    head.append(make('span', 'num', p.num), name, make('span', 'count', `${chunks.length} tag${chunks.length > 1 ? 's' : ''}`));
    const thumbs = [];
    for (const c of chunks) {
      const id = c.querySelector('.clabel').textContent.trim(), status = statusOf(c, id);
      const b = make('button', 'item'), canvas = make('canvas'), line = make('span');
      b.type = 'button'; b.dataset.tag = id; canvas.width = TH.W; canvas.height = TH.H;
      line.append(make('span', 'chip', id), /^p\d+p/.test(id) ? 'Puzzle' : 'Given');
      b.append(canvas, line, make('span', 'status ' + status, STATUS[status]));
      b.onclick = () => openWork(id);
      grid.append(b); thumbs.push([canvas, id]);
      byTag[id] = { puzzle: p, status, group };
    }
    // its thumbnails load the first time it's opened
    group.addEventListener('toggle', () => { if (group.open) thumbs.splice(0).forEach(t => drawThumb(...t)); });
    group.append(head, grid); $('directory').append(group);
  }

  // ── One given / problem, over the page ──
  const work = $('work'), frame = $('workFrame');
  let tag = null, mode = null, before = '', closing = false, force = false;
  const saves = () => { try { return Object.keys(localStorage).filter(k => /Saved$|^thumbSaved:/.test(k)).sort().map(k => k + (JSON.parse(localStorage.getItem(k)) || {}).at).join(); } catch (e) { return ''; } };
  function show(next) {
    mode = next; force = false; $('workNote').textContent = '';
    $('tryBtn').setAttribute('aria-pressed', mode === 'try'); $('editBtn').setAttribute('aria-pressed', mode === 'edit');
    const nothing = mode === 'try' && byTag[tag].status === 'none' && saves() === before;
    $('workEmpty').hidden = !nothing; frame.hidden = nothing;
    // replace, so the browser's Back button isn't filled with frames
    frame.contentWindow.location.replace(nothing ? 'about:blank' : `puzzles_curated.html?${mode === 'try' ? 'chunk' : 'edit'}=${encodeURIComponent(tag)}`);
  }
  function openWork(id) {
    tag = id; before = saves();
    $('workTag').textContent = id; $('workName').textContent = byTag[id].puzzle.name || '؟؟؟';
    work.showModal(); show(byTag[id].status === 'none' ? 'edit' : 'try');
  }
  // Saves whatever is still open in the editor; true once nothing is left unsaved
  async function settle() {
    if (mode !== 'edit' || force) return true;
    const page = () => { try { return frame.contentWindow; } catch (e) { return null; } };
    if (!page()?.editState) return true;   // still loading: nothing was typed yet
    if (page().editState() !== 'idle') { $('workNote').textContent = 'Saving…'; page().finishEdits(); }
    for (let open = 0, n = 0; n < 200; n++) {
      const state = page()?.editState?.() ?? 'busy';   // the editor reloads itself after some saves
      if (state === 'idle') { $('workNote').textContent = ''; return true; }
      open = state === 'open' ? open + 1 : 0;
      if (open > 4) break;
      await new Promise(r => setTimeout(r, 150));
    }
    $('workNote').textContent = 'Your last change isn’t saved yet. Try again, or press the same button once more to leave without it.';
    force = true;
    return false;
  }
  async function go(next) {
    if (closing || next === mode) return;
    closing = true;
    try { if (await settle()) next ? show(next) : leave(); } finally { closing = false; }
  }
  function leave() {
    work.close(); mode = null; frame.contentWindow.location.replace('about:blank');
    if (saves() !== before) { history.replaceState(null, '', '#' + tag); location.reload(); }   // show what changed
  }
  $('tryBtn').onclick = () => go('try'); $('editBtn').onclick = () => go('edit'); $('workClose').onclick = () => go(null);
  work.addEventListener('keydown', e => { if (e.key === 'Escape') { e.preventDefault(); go(null); } });
  work.addEventListener('cancel', e => { e.preventDefault(); go(null); });
  window.addEventListener('message', e => { if (e.source === frame.contentWindow && e.data?.type === 'puzzle-solved') $('workNote').textContent = 'Solved!'; });
  window.addEventListener('beforeunload', e => { try { if (mode === 'edit' && frame.contentWindow.editState?.() !== 'idle') { e.preventDefault(); e.returnValue = ''; } } catch (err) {} });

  window.addEventListener('blur', () => { force = false; });   // back to work in the editor: ask again next time

  // come back to where you were after an edit
  const back = byTag[location.hash.slice(1)];
  if (back) { back.group.open = true; back.group.scrollIntoView({ block: 'center' }); }
})();

/* ═══════════════ Curated puzzle content — single source of truth ═══════════════
   Loaded by puzzles_curated.html (renders it), map-editor.html and maps.html
   (derive the interactables list from it). Every chunk labeled here shows up
   1:1 in the editor's INTERACTABLE dropdown and the game's panel — add or
   remove a chunk below and all three pages pick it up automatically. */

/* ───────────────── Puzzle content ───────────────── */
const TV_HTML=`
  <div class="tv"><div class="tv-screen">
    <div class="tv-title">─── MORSE CODE REFERENCE ───</div>
    <table class="tv-table"><tr>
      <td class="d">DIGIT</td><td class="d">MORSE</td><td style="width:40px"></td><td class="d">DIGIT</td><td class="d">MORSE</td></tr>
      <tr><td>0:</td><td>-----</td><td></td><td>5:</td><td>.....</td></tr>
      <tr><td>1:</td><td>.----</td><td></td><td>6:</td><td>-....</td></tr>
      <tr><td>2:</td><td>..---</td><td></td><td>7:</td><td>--...</td></tr>
      <tr><td>3:</td><td>...--</td><td></td><td>8:</td><td>---..</td></tr>
      <tr><td>4:</td><td>....-</td><td></td><td>9:</td><td>----.</td></tr>
    </table>
  </div></div>`;

// Same reference as the TV, handwritten on a scrap of notebook paper (p3g6)
const PAPER_HTML=`
  <div class="paper-wrap"><div class="paper">
    <div class="paper-title">Morse Code Reference</div>
    <table class="paper-table">
      <tr><td class="d">Digit</td><td class="d">Morse</td><td class="gap"></td><td class="d">Digit</td><td class="d">Morse</td></tr>
      <tr><td>0:</td><td class="m">-----</td><td></td><td>5:</td><td class="m"><i class="dt">.</i><i class="dt">.</i><i class="dt">.</i><i class="dt">.</i><i class="dt">.</i></td></tr>
      <tr><td>1:</td><td class="m"><i class="dt">.</i>----</td><td></td><td>6:</td><td class="m">-<i class="dt">.</i><i class="dt">.</i><i class="dt">.</i><i class="dt">.</i></td></tr>
      <tr><td>2:</td><td class="m"><i class="dt">.</i><i class="dt">.</i>---</td><td></td><td>7:</td><td class="m">--<i class="dt">.</i><i class="dt">.</i><i class="dt">.</i></td></tr>
      <tr><td>3:</td><td class="m"><i class="dt">.</i><i class="dt">.</i><i class="dt">.</i>--</td><td></td><td>8:</td><td class="m">---<i class="dt">.</i><i class="dt">.</i></td></tr>
      <tr><td>4:</td><td class="m"><i class="dt">.</i><i class="dt">.</i><i class="dt">.</i><i class="dt">.</i>-</td><td></td><td>9:</td><td class="m">----<i class="dt">.</i></td></tr>
    </table>
  </div></div>`;

const PUZZLES = [
  {
    num:'1', name:'عائلتنا الكريمة', loc:'At the Gate', build:'tree',
    given:`
      <div class="chunk"><span class="clabel">p1g1</span>
        <div class="clue arabic">
          <div class="head">عبدالرحمن يقول:</div>
          • الاكبر الى الاصغر من اليسار لي اليمين<br>
          • ابوي عنده 3 اولاد، انا واخواني<br>
          • اكبرنا بوغازي ودايما يقول "طول عمري وانا يسموني بوغازي، عيب ما اسمي ولدي غازي"<br>
          • يحليلهم عيسى ومشاري كانو دايما يقلدون اخوهم الكبير<br>
          • لما انولد اخو رزان جا ابوي حق اصغر عيال بوغازي وقال له "مبروك بوعويس جانا السمي"<br>
          • واخر شي لا تنسى سميك
        </div>
      </div>`,
    problem:`<div class="chunk"><span class="clabel">p1p1</span><div class="tree-stage" id="treeStage"></div></div>`,
  },
  {
    num:'2', name:'أمام أعين الجميع', loc:'Study Door · Lock 1', build:'windows',
    given:`
      <div class="chunk"><span class="clabel">p2g2</span>
        <div class="clue arabic">
          <div class="head">ملاحظة ملزوقة يم الشباك:</div>
          اليهال لزقوا ملصق نقطتين ( : ) على قزاز الشباك...<br>
          كل ما ازحلق الشباك، الملصق يتحرك على جدار بيتنا!<br>
          يمكن لو وقف بالمكان الصح، يبين لك شي ينقرا.
        </div>
      </div>
      <div class="chunk"><span class="clabel">p2g1</span>
        <div class="slide-wrap">
          <canvas id="slideWin" width="720" height="424" tabindex="0"></canvas>
        </div>
      </div>`,
    problem:`<div class="chunk"><span class="clabel">p2p1</span>
        <div class="clockset-wrap">
          <canvas id="clockSet" width="420" height="420" tabindex="0"></canvas>
        </div>
      </div>`,
  },
  {
    num:'3', name:'الذكية', loc:'Study Door · Lock 2', build:'puzzle3',
    given:`
      <div class="chunk"><span class="clabel">p3g1</span>
        <div style="
          background: linear-gradient(160deg, #fdf6e3, #f5ead0);
          border: 1.5px solid #c8a96a;
          border-radius: 6px;
          padding: 28px 32px;
          margin: 0 0 22px 0;
          font-family: 'Amiri', 'Scheherazade New', serif;
          font-size: 1.15rem;
          line-height: 2;
          color: #3a2a10;
          direction: rtl;
          text-align: right;
          box-shadow: 2px 4px 18px rgba(0,0,0,0.13), inset 0 0 40px rgba(200,170,100,0.08);
          position: relative;
        ">
          <div style="
            position: absolute;
            top: 10px; left: 10px; right: 10px; bottom: 10px;
            border: 0.5px solid rgba(180,140,60,0.25);
            border-radius: 4px;
            pointer-events: none;
          "></div>
          عزيزه ذكيه و تحب شي اسمه الغاز.<br>
          طاحت على شي يديد اسمه morse code<br>
          وهالايام قامت تفنتق بالاماكن الي تحطلنا فيها الالغاز.<br>
          بس لو تشوف شغلها شغل البيت احسن.
        </div>
      </div>
      <div class="chunk"><span class="clabel">p3g2</span>
        <div class="wardrobe-wrap"><img src="puzzle_images/p3-wardrobe-1.png" alt="Wardrobe 1"></div>
      </div>
      <div class="chunk"><span class="clabel">p3g3</span>
        <div class="wardrobe-wrap"><img src="puzzle_images/p3-wardrobe-2.png" alt="Wardrobe 2"></div>
      </div>
      <div class="chunk"><span class="clabel">p3g4</span>
        <div class="wardrobe-wrap"><img src="puzzle_images/p3-wardrobe-3.png" alt="Wardrobe 3"></div>
      </div>
      <div class="chunk"><span class="clabel">p3g5</span>
        ${TV_HTML}
      </div>
      <div class="chunk"><span class="clabel">p3g6</span>
        ${PAPER_HTML}
      </div>`,
    problem:`<div class="chunk"><span class="clabel">p3p1</span>
        <div class="combo-lock-wrap">
          <svg class="combo-hanger" viewBox="0 0 100 60" xmlns="http://www.w3.org/2000/svg">
            <circle cx="50" cy="10" r="6" fill="none" stroke="currentColor" stroke-width="5"/>
            <path d="M50 16 L50 22" stroke="currentColor" stroke-width="5" stroke-linecap="round" fill="none"/>
            <path d="M50 22 L14 46 Q6 51 12 55 L88 55 Q94 51 86 46 Z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>
          </svg>
          <div class="combo-dials" id="p3lock"></div>
          <div class="combo-status" id="p3lockStatus"></div>
        </div>
      </div>`,
  },
  {
    num:'4', name:'لعب جهال', loc:'The Courtyard',
    given:`
      <div class="chunk"><span class="clabel">p4g1</span>
        <div class="clue arabic" style="direction:rtl;text-align:right;font-size:1.1rem;line-height:2;">
          اليهال يموتون على الحوش في البيت،<br>
          دايما يلعبون هني، بس اشوفهم<br>
          يلفون لفتبن حول الماي ويختفون،<br>
          مادري وين يروحون
        </div>
      </div>
      <div class="chunk"><span class="clabel">p4g2</span>
        <div class="clue arabic" style="direction:rtl;text-align:right;font-size:1.1rem;line-height:2;">
        </div>
      </div>`,
    problem:`<div class="chunk"><span class="clabel">p4p1</span>
        <div class="note">Not yet implemented.</div>
      </div>`,
  },
  {
    num:'5', name:'خيال الاطفال مفتاح الثروة', loc:'The Basement', incomplete:false, build:'puzzle5',
    given:`
      <div class="chunk"><span class="clabel">p5g3</span>
        <div class="shapes-grid">
          <div class="shape-item">
            <svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
              <polygon points="100,30 40,160 160,160" fill="#97D9D2" stroke="none" opacity="0.9"/>
            </svg>
            <div class="shape-label">Triangle</div>
          </div>
          <div class="shape-item">
            <svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
              <polygon points="100,25 175,75 150,160 50,160 25,75" fill="#ECBAA2" stroke="none" opacity="0.9"/>
            </svg>
            <div class="shape-label">Pentagon</div>
          </div>
          <div class="shape-item">
            <svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
              <circle cx="100" cy="100" r="75" fill="#794830" stroke="none" opacity="0.9"/>
            </svg>
            <div class="shape-label">Circle</div>
          </div>
          <div class="shape-item">
            <svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
              <polygon points="100,15 130,70 185,100 130,130 100,185 70,130 15,100 70,70" fill="#942850" stroke="none" opacity="0.9"/>
            </svg>
            <div class="shape-label">Eight-Pointed Star</div>
          </div>
        </div>
      </div>
      <div class="chunk"><span class="clabel">p5g1</span>
        <div class="circles-wrap">
          <canvas id="circlesCanvas" width="600" height="440"></canvas>
        </div>
      </div>
      <div class="chunk"><span class="clabel">p5g2</span>
        <div class="wardrobe-wrap"><img src="puzzle_images/p5-image.png" alt="Puzzle 5"></div>
      </div>`,
    problem:`<div class="chunk"><span class="clabel">p5p1</span>
        <p class="arabic" style="font-size:22px; line-height:2;">خيال الاطفال هو مفتاح الثروة</p>
        <div class="shape-lock" id="shapeLock">
          <div class="lock-row"><div class="position">1:</div><div id="row0"></div></div>
          <div class="lock-row"><div class="position">2:</div><div id="row1"></div></div>
          <div class="lock-row"><div class="position">3:</div><div id="row2"></div></div>
          <div class="lock-row"><div class="position">4:</div><div id="row3"></div></div>
          <div class="lock-row"><div class="position">5:</div><div id="row4"></div></div>
          <div class="lock-status" id="lockStatus"></div>
        </div>
      </div>`,
  },
  {
    num:'6', name:'شهر عسل 89', loc:'Beyond the Basement', build:'puzzle6',
    given:`
      <div class="chunk"><span class="clabel">p6g1</span>
        <div style="
          background: linear-gradient(160deg, #fdf6e3, #f5ead0);
          border: 1.5px solid #c8a96a;
          border-radius: 6px;
          padding: 28px 32px;
          margin: 18px 0;
          font-family: 'Amiri', 'Scheherazade New', serif;
          font-size: 1.18rem;
          line-height: 2;
          color: #3a2a10;
          direction: rtl;
          text-align: right;
          box-shadow: 2px 4px 18px rgba(0,0,0,0.13), inset 0 0 40px rgba(200,170,100,0.08);
          position: relative;
        ">
          <div style="
            position: absolute;
            top: 10px; left: 10px; right: 10px; bottom: 10px;
            border: 0.5px solid rgba(180,140,60,0.25);
            border-radius: 4px;
            pointer-events: none;
          "></div>
          كان اجمل شهر مع اجمل رسامة<br>
          قضينا يومين في صحراء افريقيا وشفنا العجب<br>
          صعدنا جبل وبحياتي ما شفت النجوم جذي!<br>
          رحنا جزيرة هناك عرفت معنى الهدوء<br>
          زرنا قرى بالبرتقال وكلينا طباخهم قبل لا نروح غابات اسبانيا<br>
          ختمنا احلى شهر باحلى شروق
        </div>
      </div>`,
    problem:`<div class="chunk"><span class="clabel">p6p1</span>
        <div id="p6grid" style="margin:20px 0; width:fit-content;"></div>
        <button class="reveal-btn" id="p6reset" style="margin-top:8px;">↺ RESET</button>
      </div>`,
  },
  {
    num:'7', name:'عزيزين على القلب', loc:'Beyond شهر عسل 89', build:'puzzle7',
    given:`
      <div class="chunk"><span class="clabel">p7g1</span></div>
      <div class="chunk"><span class="clabel">p7g2</span></div>`,
    problem:`<div class="chunk"><span class="clabel">p7p1</span>
        <div id="p7grid" style="margin:20px 0; width:fit-content;"></div>
        <button class="reveal-btn" id="p7reset" style="margin-top:8px;">↺ RESET</button>
      </div>`,
  },
  {
    num:'8', name:'؟؟؟', loc:'', build:'puzzle8',
    given:``,
    problem:`<div class="chunk"><span class="clabel">p8p1</span>
        <div id="p8grid" style="margin:20px 0; width:fit-content;"></div>
      </div>`,
  },
  {
    num:'11', name:'؟؟؟', loc:'',
    given:`
      <div class="chunk"><span class="clabel">p11g1</span>
        <div class="clue" style="font-family:sans-serif;">This is a placeholder for p11g1</div>
      </div>
      <div class="chunk"><span class="clabel">p11g2</span>
        <div class="clue" style="font-family:sans-serif;">This is a placeholder for p11g2</div>
      </div>
      <div class="chunk"><span class="clabel">p11g3</span>
        <div class="clue" style="font-family:sans-serif;">This is a placeholder for p11g3</div>
      </div>
      <div class="chunk"><span class="clabel">p11g4</span>
        <div class="clue" style="font-family:sans-serif;">This is a placeholder for p11g4</div>
      </div>
    `,
  },
];

/* Puzzles built in Puzzle Studio (puzzles_studio.js, loaded before this file)
   join the list as ordinary puzzles. Each screen becomes one chunk: a board
   of the puzzle's saved size (sp.board, 1728×960) holding a centered safe
   area (sp.board.safe, 1280×720) that every screen shows in full — the game
   scales by the safe area and shows as much of the bleed around it as the
   screen's shape allows (see puzzles_curated.html). Sprites are positioned
   in percentages so the board scales to any width. A sprite is a crop (x,y,w,h) of image src (iw×ih px)
   placed at bx,by with size bw×bh on the board — a scaled background crop. */
function studioScreenHTML(sc, board) {
  const W = (board && +board.w) || 1280, H = (board && +board.h) || 720;
  const SW = (board && board.safe && +board.safe.w) || W;
  const SH = (board && board.safe && +board.safe.h) || H;
  const pct = v => +v.toFixed(4) + '%';
  const sprites = sc.sprites.map(s => {
    const px = s.iw === s.w ? 0 : s.x / (s.iw - s.w) * 100;
    const py = s.ih === s.h ? 0 : s.y / (s.ih - s.h) * 100;
    return `<div style="position:absolute; left:${pct(s.bx / W * 100)}; top:${pct(s.by / H * 100)};` +
      ` width:${pct(s.bw / W * 100)}; height:${pct(s.bh / H * 100)};` +
      ` background:url('${encodeURI(s.src)}') ${pct(px)} ${pct(py)} / ${pct(s.iw / s.w * 100)} ${pct(s.ih / s.h * 100)} no-repeat;` +
      ` image-rendering:pixelated;"></div>`;
  }).join('');
  return `<div class="chunk"><span class="clabel">${sc.label}</span>` +
    `<div class="studio-board" data-w="${W}" data-h="${H}" data-sw="${SW}" data-sh="${SH}" style="position:relative; width:min(${W}px,100%); aspect-ratio:${W}/${H}; background:#080705;` +
    ` border-radius:6px; overflow:hidden; margin:16px 0;">${sprites}</div></div>`;
}
if (typeof STUDIO_PUZZLES !== 'undefined') {
  for (const sp of STUDIO_PUZZLES) {
    PUZZLES.push({
      num: String(sp.num), name: sp.name || '؟؟؟', loc: sp.loc || '', studio: true,
      given:   sp.screens.filter(s => s.kind === 'given').map(s => studioScreenHTML(s, sp.board)).join(''),
      problem: sp.screens.filter(s => s.kind === 'problem').map(s => studioScreenHTML(s, sp.board)).join(''),
    });
  }
}
/* Puzzle ideas (puzzle_ideas.js, from the Puzzle Directory): a title, idea,
   notes for the artist and category for a puzzle that's already built are
   added to it (a title renames it); any other idea is listed as a puzzle of
   its own until its givens and problems are made.
   A copy this browser saved in the last few minutes wins, since the site
   takes a minute or two to catch up after a save. */
const IDEAS_RECENT_KEY = 'puzzleIdeasSaved';
function currentIdeas() {
  try {
    const j = JSON.parse(localStorage.getItem(IDEAS_RECENT_KEY) || 'null');
    if (j && Date.now() - j.at < 10 * 60 * 1000) return j.list;
  } catch (e) { /* no storage: use the file */ }
  return typeof PUZZLE_IDEAS !== 'undefined' ? PUZZLE_IDEAS : [];
}
for (const p of PUZZLES) p.origName = p.name;
for (const idea of currentIdeas()) {
  const p = PUZZLES.find(q => +q.num === +idea.num);
  if (p) {
    if (idea.idea) p.idea = idea.idea;
    if (idea.title) p.name = idea.title;   // the original name stays in origName
    if (idea.artist) p.artist = idea.artist;
    if (idea.category) p.category = idea.category;
    if (idea.theme) p.theme = idea.theme;
  } else {
    PUZZLES.push({ num: String(idea.num), name: idea.title || '؟؟؟', loc: '', idea: idea.idea || '', ideaOnly: true, given: '', problem: '',
      artist: idea.artist || '', category: idea.category || '', theme: idea.theme || '' });
  }
}
/* Givens and problems added in the Puzzle Directory (puzzle_chunks.js): each
   is a text chunk after the puzzle's own ones (its pictures come from
   puzzle_pictures.js). A puzzle that was only an idea becomes a built one.
   As with ideas, a copy this browser saved in the last few minutes wins. */
const ADDED_CHUNKS_RECENT_KEY = 'puzzleChunksSaved';
function currentAddedChunks() {
  try {
    const j = JSON.parse(localStorage.getItem(ADDED_CHUNKS_RECENT_KEY) || 'null');
    if (j && Date.now() - j.at < 10 * 60 * 1000) return j.map;
  } catch (e) { /* no storage: use the file */ }
  return typeof PUZZLE_ADDED_CHUNKS !== 'undefined' ? PUZZLE_ADDED_CHUNKS : {};
}
const escapeHTML = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
for (const [num, chunks] of Object.entries(currentAddedChunks())) {
  let p = PUZZLES.find(q => +q.num === +num);
  if (!p) PUZZLES.push(p = { num: String(num), name: '؟؟؟', loc: '', given: '', problem: '' });
  p.ideaOnly = false;
  for (const c of chunks) {
    p[c.kind === 'problem' ? 'problem' : 'given'] +=
      `<div class="chunk" data-added="1"><span class="clabel">${escapeHTML(c.id)}</span>` +
      `<div class="clue" style="font-family:sans-serif; white-space:pre-wrap;">${escapeHTML(c.text || '')}</div></div>`;
  }
}
// Every puzzle is in a category: Brainstorm, Ready for Artist or Done
for (const p of PUZZLES) if (!['brainstorm', 'artist', 'done'].includes(p.category)) p.category = 'brainstorm';
// One list in puzzle-number order, whichever page each puzzle was made in
PUZZLES.sort((a, b) => (+a.num || 0) - (+b.num || 0));

/* Every chunk on the curated page, in page order — the shared interactables
   list. The game shows a chunk by loading puzzles_curated.html?chunk=<id>,
   so edits to the chunks above appear in-game with no other changes. */
const PUZZLE_CHUNKS = PUZZLES.flatMap(p =>
  [...((p.given || '') + (p.problem || '')).matchAll(/class="clabel">([^<]+)</g)]
    .map(m => ({ id: m[1], puzzle: +p.num })));

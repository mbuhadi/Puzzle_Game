/* The team password, for every page that saves to the website.

   Saving needs a GitHub token. Instead of pasting one on each computer, you
   can type the team password: it unlocks the token kept scrambled in
   team_token.js (set with the Puzzle Directory's "🔑 Artist password" button)
   and saves it in this browser as 'ghToken', the key all the studios use.
   A real token (ghp_… / github_pat_…) is still accepted as it is.

     TeamUnlock.resolve(text)  → Promise of the token (text itself if it is a token)
     TeamUnlock.ask(why)       → asks for the password; Promise of true once saving works
     TeamUnlock.fromTeam()     → whether the saved token came from the password      */
(function () {
  const looksLikeToken = t => /^(gh[pousr]_|github_pat_)/.test(t);
  const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));

  // The locked token: a copy saved here in the last 10 minutes (just set from the
  // Puzzle Directory, before the site has updated), else team_token.js.
  async function locked() {
    try {
      const s = JSON.parse(localStorage.getItem('teamTokenSaved') || 'null');
      if (s && s.map && Date.now() - s.at < 10 * 60 * 1000) return s.map;
    } catch (e) {}
    if (typeof TEAM_TOKEN !== 'undefined' && TEAM_TOKEN) return TEAM_TOKEN;
    // pages that don't load team_token.js themselves: read it
    for (const url of ['team_token.js', 'https://raw.githubusercontent.com/mbuhadi/Puzzle_Game/main/team_token.js']) {
      try {
        const r = await fetch(url + '?t=' + Date.now(), { cache: 'no-store' });
        if (!r.ok) continue;
        const m = (await r.text()).match(/const TEAM_TOKEN\s*=\s*([\s\S]*?);\s*$/);
        const v = m && JSON.parse(m[1]);
        if (v) return v;
      } catch (e) {}
    }
    return null;
  }

  async function unlock(password, L) {
    const base = await crypto.subtle.importKey('raw', new TextEncoder().encode(password), 'PBKDF2', false, ['deriveKey']);
    const key = await crypto.subtle.deriveKey({ name: 'PBKDF2', salt: bytes(L.salt), iterations: L.iter, hash: 'SHA-256' },
      base, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
    return new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: bytes(L.iv) }, key, bytes(L.data)));
  }

  async function resolve(text) {
    const t = (text || '').trim();
    if (!t || looksLikeToken(t)) return t;
    const L = await locked();
    if (!L) throw new Error('No team password has been set up yet — paste a GitHub token instead');
    try { return await unlock(t, L); } catch (e) { throw new Error('Wrong password'); }
  }

  // Remember a token (or what a password unlocked) as the studios' token.
  function keep(token, fromPassword) {
    try { localStorage.setItem('ghToken', token); localStorage.setItem('ghTokenFromTeam', fromPassword ? '1' : ''); } catch (e) {}
  }

  async function ask(why) {
    const text = (prompt((why ? why + '\n' : '') + 'Type the team password (or paste a GitHub token):') || '').trim();
    if (!text) return false;
    try {
      const token = await resolve(text);
      keep(token, token !== text);
      return true;
    } catch (e) { alert(e.message); return false; }
  }

  const fromTeam = () => { try { return !!localStorage.getItem('ghTokenFromTeam'); } catch (e) { return false; } };

  window.TeamUnlock = { resolve, ask, keep, fromTeam, looksLikeToken };
})();

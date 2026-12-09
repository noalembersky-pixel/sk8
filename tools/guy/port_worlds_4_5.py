"""Port Guy's 5-world game (levels 4 Heaven, 5 Space + his fixes) into the current repo game (_game/index.html),
keeping everything the repo game adds (analytics, share, tries lock, credits, menu music, iOS fixes, 1.8 victory
music, 1.9 rating prompt, embedded fonts). Decision per difference: K keep ours, G take Guy's, or a custom merge."""
import pickle, re, sys
a, b, ops = pickle.load(open('ops.pkl', 'rb'))
G = set(range(24, 25)) | {3, 27, 117, 123, 125, 126, 127} | set(range(28, 51)) | set(range(52, 105))
K = {0,1,2,4,5,6,7,8,10,11,12,13,14,15,16,17,18,19,21,22,23,25,26,105,106,107,108,109,110,111,113,114,115,118,130,131,132,135}
def ours(i): t,i1,i2,j1,j2 = ops[i]; return a[i1:i2]
def guy(i): t,i1,i2,j1,j2 = ops[i]; return b[j1:j2]
C = {}
# title: Guy's level picker + hint + START/SOUND row, then our FEEDBACK / SHARE / CREDITS links
links = re.search(r'<div class="links">.*</div>$', ours(9)[0]).group(0)
C[9] = guy(9) + ['      ' + links]
# videos as files; Guy's extra art (heaven/space sprites) kept in its own script block
g20 = guy(20); assert g20[0].startswith('const CUT_SRC="data') and g20[1].startswith('const CUT5_SRC="data') and g20[1].endswith('";</script>')
C[20] = ['const CUT_SRC="cut.mp4";', 'const CUT5_SRC="cut5.mp4";</script>'] + g20[2:]
C[51] = [guy(51)[0], "  f.st = 'won'; f.t = 0; lastKiller = f.type;", guy(51)[2]]
C[112] = ["function show(id) { ['title', 'over', 'pause', 'win', 'how2', 'how3', 'how4', 'how5', 'how6', 'cut', 'credits'].forEach(s => { if ($(s)) $(s).hidden = s !== id; }); $('controls').hidden = id !== null; $('btnPause').hidden = id !== null; fitCards(); }"]
g116 = guy(116); o116 = ours(116)
C[116] = [g116[0], g116[1], o116[1], o116[2]]   # Guy's input reset + duck class for 5/6; our menu-music start + game_start event
C[119] = guy(119) + ["  noteResult(pubLevel(level), prev, 'win');"]
g120 = guy(120)
C[120] = ["  if (!L3) { l2Reset(); reviewPending = true; }   // beating level 1 gives level 2 back, with fresh tries; and arms the one-time rating prompt",
          "  track('level_win', { level: pubLevel(level), world: pubLevel(level), score, seconds: sec, stomps: stats.kids, best_trick: stats.best || '' });"] + g120
C[121] = guy(121) + ["  noteResult(pubLevel(level), prev, 'over');"]
C[122] = guy(122) + ["  track('game_over', { level: pubLevel(level), world: pubLevel(level), score, distance_m: Math.floor(dist()), seconds: Math.round(tPlay), stomps: stats.kids, best_trick: stats.best || '' });"]
C[124] = guy(124) + ["  maybeAskReview();"]
C[128] = guy(128) + ["  track('cutscene_start', { level: pubLevel(lvl), world: pubLevel(lvl) });"]
g129 = guy(129); assert g129[3].endswith("$('btnSkip').onclick = done;")
C[129] = g129[:3] + [g129[3].replace("$('btnSkip').onclick = done;", "$('btnSkip').onclick = () => { track('cutscene_skip', { level: pubLevel(lvl), world: pubLevel(lvl), at_s: Math.round(v.currentTime || 0) }); done(); };")] + g129[4:]
# end of setup: drop our 3-level select (Guy's 5-level picker replaces it), keep menu/credits/feedback/share wiring
o133 = ours(133)
s = o133.index("$('btnMenuOver').addEventListener('click', () => { delete $('btnAgain').dataset.lvl; $('btnAgain').textContent = 'RIDE AGAIN'; level = 1; newGame(); mode = 'title'; quietLoops(); setMusic(false, true); show('title'); });")
C[133] = ["$('tBest').textContent = '';", "const bestOf = k => { try { return +localStorage.getItem(k) || 0; } catch (e) { return 0; } };"] + o133[s:]
g134 = guy(134)
C[134] = g134 + ["  const ld = document.getElementById('loading'); if (ld) ld.remove();"]
assert not (G & K) and not (G & set(C)) and not (K & set(C))
missing = [i for i in range(len(ops)) if i not in G | K | set(C)]
if missing: sys.exit('undecided: %s' % missing)
out = []; pos = 0
for i, (t, i1, i2, j1, j2) in enumerate(ops):
    out += a[pos:i1]
    out += ours(i) if i in K else guy(i) if i in G else C[i]
    pos = i2
out += a[pos:]
s = '\n'.join(out)
def sub(old, new, n=1):
    global s
    if s.count(old) != n: sys.exit('STOP %d x %r' % (s.count(old), old[:100]))
    s = s.replace(old, new)
# Guy's win-card CSS (equal-width buttons) at the end of the main style so it wins over older rules
gcss = '\n'.join(b[1:7])
sub("@media (max-height: 400px) { #title .lvls .cta { font-size: 14px; padding: 6px 10px; } }\n", gcss + "\n")
for old in [".lvls { display: flex; gap: 10px; flex-wrap: wrap; }\n", "#title .lvls .cta { font-size: 17px; padding: 8px 14px; display: flex; flex-direction: column; align-items: center; line-height: 1.05; }\n",
            ".lvls .cta small { font: 800 10px var(--ui); letter-spacing: 0.08em; margin-top: 3px; opacity: 0.8; }\n", ".lvls .cta.locked { background: #4a4360; color: #b9b2ff; box-shadow: 0 6px 0 var(--ink); }\n"]:
    sub(old, '')
# heaven + space cards from Guy's file, before the cutscene section
gs = '\n'.join(b); m = re.search(r'\n  <style>#how5 .*?(?=\n  <section id="cut")', gs, re.S)
sub('\n  <section id="cut" hidden>', m.group(0) + '\n  <section id="cut" hidden>')
# Guy's cutscene loader -> play the video files directly
sub("try { const bin = atob(S.slice(S.indexOf(',') + 1)), u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i); cutURLs[lvl] = URL.createObjectURL(new Blob([u8], { type: 'video/mp4' })); } catch (e) { return null; }",
    "try { cutURLs[lvl] = new URL(S, location.href).href; } catch (e) { return null; }")
# public level numbers: internal 1 street, 4 downtown (2), 3 hell, 5 heaven (4), 6 space (5), 2 = archived vert level
sub("const pubLevel = l => l === 4 ? 2 : l === 3 ? 3 : l === 2 ? 'vert' : 1;", "const pubLevel = l => l === 4 ? 2 : l === 3 ? 3 : l === 5 ? 4 : l === 6 ? 5 : l === 2 ? 'vert' : 1;")
open(sys.argv[1], 'w', encoding='utf-8').write(s)
print('ok', len(s.encode()))

# ---- second pass: wire Guy's picker to the repo rules ----
s = open(sys.argv[1], encoding='utf-8').read()
sub("function show(id) { ['title',", "function show(id) { if (id === 'title') paintLevels(); ['title',")
# Downtown: Guy's picker + the stored 5-tries rule (out of tries = locked until Street is beaten again); locked taps counted
sub("  document.querySelectorAll('#tLevels .lvb').forEach(b => { const l = b.dataset.l; b.classList.toggle('locked', !open[l]); b.classList.toggle('done', !!done[l]); });\n  $('tHint').textContent = !open[4] ? 'Beat level 1 to unlock level 2'",
    "  const out2 = open[4] && l2Locked(); if (out2) open[4] = false;\n  document.querySelectorAll('#tLevels .lvb').forEach(b => { const l = b.dataset.l; b.classList.toggle('locked', !open[l]); b.classList.toggle('done', !!done[l]); });\n  const left = 5 - l2Fails;\n  $('tHint').textContent = out2 ? 'Out of tries: beat level 1 again to ride Downtown' : (open[4] && l2Fails > 0 && !done[4]) ? 'Downtown: ' + left + (left === 1 ? ' try left' : ' tries left') : !open[4] ? 'Beat level 1 to unlock level 2'")
sub("    $('tHint').textContent = { 4: 'Beat level 1 to unlock level 2',",
    "    const out2 = b.dataset.l === '4' && flag('sk8-l2') && l2Locked();\n    track('locked_level_tap', { level: pubLevel(+b.dataset.l), world: pubLevel(+b.dataset.l), reason: out2 ? 'out_of_tries' : 'not_earned' });\n    if (out2) { $('tHint').textContent = 'Out of tries: beat level 1 again to ride Downtown'; return; }\n    $('tHint').textContent = { 4: 'Beat level 1 to unlock level 2',")
# share texts for the new worlds
sub("const FOE_SHARE = { kid: 'Scooter Kid', guard: 'Mall Cop', karen: 'Karen', suit: 'Suit', red: 'Red Devil', blue: 'Blue Biter', fly: 'Hellbat' };",
    "const FOE_SHARE = { kid: 'Scooter Kid', guard: 'Mall Cop', karen: 'Karen', suit: 'Suit', red: 'Red Devil', blue: 'Blue Biter', fly: 'Hellbat', cherub: 'Angel', diver: 'Diving Angel', zeus: 'Zeus', alien: 'Alien', ufo: 'UFO', meteor: 'Meteor' };")
sub("  const WNAME = { 1: 'the Street', 2: 'Downtown', 3: 'Hell' };", "  const WNAME = { 1: 'the Street', 2: 'Downtown', 3: 'Hell', 4: 'Heaven', 5: 'Space' };")
open(sys.argv[1], 'w', encoding='utf-8').write(s)
print('pass 2 ok')

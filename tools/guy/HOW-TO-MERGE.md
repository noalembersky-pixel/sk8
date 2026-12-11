# Bringing in a new file from Guy

Guy works on his own copy of the game (a raw artifact, videos embedded). The app game here adds analytics,
sharing, daily challenge, reminders, rating prompt, paywall etc. To bring in his next file:

1. Keep his previous file as the base (last used: `SK8_2.1.html`, 9 Dec 2026, in Noa's
   `Desktop/Oatmeal Morning/SK8/` incoming folder).
2. `git merge-file -L ours -L base -L guy OURS.html BASE.html NEW.html` where OURS = `_game/index.html`.
   Guy's video lines (CUT_SRC / CUT5_SRC as data:) stay out: ours plays `cut.mp4` / `cut5.mp4`.
3. Resolve conflicts by keeping both features; re-run the headless tests (all worlds, title, LOCKER, MY BESTS).

2.1 merge (11 Dec 2026): 5 conflicts, all kept both sides; his MY BESTS (with world pictures) replaced ours,
REMIND ME moved into his LOCKER / MY BESTS button row, a daily-streak line added to his MY BESTS.

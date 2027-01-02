# Changelog

All notable changes to PRISM. Loosely follows [Keep a Changelog](https://keepachangelog.com)
and [Semantic Versioning](https://semver.org).

## [2.13.2] - 2027-01-01

### Fixed
- **Now Playing opened in its old look.** OBS loads the widget before Stream Manager answers, and it waited a full minute before asking for the set's theme again. It now retries after 1, 2, 4, then every 8 seconds, and stays hidden for up to 30 seconds until the theme is there. If Stream Manager never answers, the built-in look appears after that. `scripts/test-nowplaying-theme.mjs` covers it, also in CI.

## [2.13.1] - 2027-01-01

### Fixed
- **FoxOS chat:** dark username colours (deep red, purple, navy) were hard to read on the dark window. They keep their hue and are lightened until they read.

## [2.13.0] - 2027-01-01

FoxOS: January's set, a dark desktop that moves and makes sounds.

### Added
- **FoxOS set** (`prism-foxos`): a dark desktop in the spirit of this winter's macOS, with PRISM's own icons, wallpaper and sounds.
  - **Starting Soon** starts up (fox, progress bar, chime) into a lock screen whose clock is the countdown: digits roll, the last ten seconds tick, and it ends on "Here we go!".
  - **Be Right Back** is a call on hold: the window springs open, the mic and camera switch off, and a timer counts how long he has been away.
  - **Stream Ending** asks whether to shut the den down, and the pointer cannot make up its mind.
  - **Technical Difficulties** lists live checks of OBS, the overlays and Twitch in plain words.
  - The wallpaper is a fox's tail in five sheets that drift on their own, the Dock swells along the socials, and follows, subs, bits and raids arrive as notifications.
  - Chat is a Messages window, and the now-playing, shoutout, redeem and hype overlays match.
- **Sounds**: 12, synthesized by `scripts/foxos-sounds.py`. Loudness is `sfxVolume` in `prism-config.js`, or `?vol=0..100` and `?mute` on a scene's URL. OBS only sends them to the stream if **Control audio via OBS** is ticked on the source.
- **Chat can have a voice**: a skin that sets `--pc-sfx-msg` / `--pc-sfx-event` gives messages and events a sound. History is silent and a busy chat makes at most one sound every 1.5 s. Sets without those properties stay silent.
- **Stinger** (`stingers/foxos.webm`, 3.0 s; transition point 1420 ms).
- **Inter** (variable, OFL) in the vendored fonts.
- `scripts/test-foxos.mjs`, also in CI.

## [2.12.1] - 2027-01-01

### Added
- **Branding 2.0, 2.1 and 2.2** with their sources: Soft Holo banners, About panel headers, reward icons and the Fox Coin. `branding/README.md` lists them, credits the artists and says what stays out of the repo.

### Changed
- The FAQ and schedule panels link X, YouTube and the Discord.

### Removed
- The 1.x profile and offline banners, replaced by the sets above.

## [2.12.0] - 2026-12-31

New Year's Eve.

### Added
- **New Year's Eve set** (`prism-linocut-nye`), built on top of the night one: a violet sky, gold lettering and lights, fireworks that go off behind the trees, drifting confetti, and toasting glasses where the holly was. `build-obs-set.py` switches on the `/*@nye ... @nye*/` blocks and takes the pictures in `themes/linocut/nye/` over the night ones.
- **A countdown to midnight Eastern Time** on every main scene. The last ten seconds are called out large; at midnight the year is stamped on the screen with a barrage of fireworks and a downpour of confetti, and the wording changes with it. It works whatever the PC's time zone is.
- **`midnight.html`**: that countdown and finale alone, on a transparent page, for laying over a game or the desktop. It is empty in the other sets and clears itself at 12:30 AM.
- **New Year's Eve stinger** (`stingers/linocut-nye.webm`): same timing and sound as the others.
- **The fox sits up and watches the fireworks** on Stream Ending.
- `?now=<ISO time>` previews a scene at any moment; `SET_DIR=` points `test-linocut.mjs` at a built set.

### Changed
- The sky-gazing fox is animated at 60 fps like the other poses.

### Fixed
- Wallpaper: a long quote ran behind the fox; the card now sits in front.

## [2.11.0] - 2026-12-22

Linocut Winter comes alive, and gets a night version.

### Added
- **Night set** (`prism-linocut-night`): the same scenes and widgets with moonlit snow, dark sheets and banked-down reds, for late streams. It is built from the same source: `build-obs-set.py` switches on the `/*@night ... @night*/` blocks in the theme's CSS and takes the re-inked pictures in `themes/linocut/night/`. Pick it in Stream Manager like any other set.
- **Night stinger** (`stingers/linocut-night.webm`): same timing and sound as the day one.
- **Things that move:** string lights that swing and take turns, twinkling stars, a shooting star, chimney smoke, a flickering cabin window, and a fox towing a sleigh of presents across Be Right Back and the Wallpaper. All carved and printed in Blender like the rest.
- **`?fps`** on any scene shows the frame rate that browser source really gets.

### Changed
- **The fox is animated at 60 fps** (it was 8), with smooth blinks and ear flicks. It walks the line between its prints and eases to a sit.
- **Snow** falls at three depths, sways and turns, with some six-armed crystals.
- **Countdown digits** are pressed on as they change, and the last ten seconds thump. Goal bars grow by transform. The EQ bars move smoothly.
- Wallpaper quotes, wins and event stamps, and the "We're back" card, now have proper entrances and exits.

### Fixed
- Letters that hang out of their box were cut off (the "g" in "Starting" and "Bright").
- The Thank You card vanished in one frame when it left.
- Christmas / New Year's wording was only decided when a page loaded, so a stream running past midnight kept the old one.
- The follower name was re-fitted every minute even when it hadn't changed.

## [2.10.1] - 2026-12-10

Linocut polish pass.

### Changed
- **Smooth movement.** The fox's trot across Starting Soon, the falling snow, fades, prints landing, chat slips, the Now Playing record, redeem cards and the Thank You stamp now move smoothly. Only the fox's leg cycle, the flakes' wobble and the EQ bars keep their 8 fps stop-motion.

### Fixed
- **Stream Ending said "Thankful for You"**, Kindling's November line. It now reads "Merry & Bright" (New Year's still swaps to "Happy New Year").
- **Starting Soon: the countdown colon sat ~16 px low.** It is now centred on the digits.
- **OBS:** every StreamFox scene had a Transition Override pinned to the Kindling stinger. They now use "Linocut Stinger" (switch them back by hand in November).

## [2.10.0] - 2026-12-03

Linocut Winter: the December set (`prism-linocut`), a hand-printed relief print. Cozy fox Christmas.

### Added
- **Linocut Winter scene set** (`themes/linocut/`, built to `overlays/prism-linocut`).
  - **Scenes:** Starting Soon (the Santa-hat fox trots in, then sits; prints are revealed behind him), Be Right Back (the cabin), Stream Ending (the fox asleep), Tech Difficulties ("Snowed In"), Wallpaper, Webcam Frame, Gameplay and Thank You.
  - **Art:** every print is rendered in Blender (carved heightfields, brayer-inked, on rice paper, slightly off-register). Paper flakes fall throughout.
  - **Widgets:** chat (paper slips with inked user colours), Now Playing (a printed ticket with a stepped record), shoutout (a poster with holly) and redeems (every card a print; a three-ink wheel).
  - **Sound kit** (`--fx-kit:linocut`, in Stream Manager `fx.js`), "dark grid carols":
    - The tunes are public-domain carols in minor keys: Jingle Bells, Deck the Halls, Joy to the World, We Wish You a Merry Christmas, Silent Night and Hark! The Herald Angels Sing.
    - The instruments are low saturated brass, a sub bass, staccato strings, pumping pads and taiko impacts. Wins land on a major chord.
    - Loudness is matched to the other kits.
  - **Stinger** (`stingers/linocut.webm`, 3.0 s; transition point 1420 ms): a red roller inks the screen, the cabin print stamps in with snow, then the page curls away.
  - **Tests:** `scripts/test-linocut.mjs` (`npm run test:linocut`) and `scripts/perf-linocut.mjs`.

### Known
- New Year's Eve mode (fireworks, a countdown to midnight) is still to come.
- Prints are review-quality renders until the final GPU pass.

## [2.9.1] - 2026-11-24

Kindling refinement and performance pass.

### Fixed
- **Tech Difficulties no longer burns the main thread.** The gusting "Blown
  Off Course" title started its loop while the page was still settling (web
  fonts swapping in, its entrance still running), so Chrome left it on the
  main thread for good: 30-50 ms of style work every second, all stream long.
  `kindling-scene.js` now pauses and resumes every endless loop in the same
  frame once the page has settled (and after each wallpaper sky change), which
  makes Chrome hand it to the compositor without moving it a frame. Measured
  with the new `scripts/perf-kindling.mjs`: 29-55 down to ~1.6 ms/s.
- **No more bark marks floating under the birches.** The last lenticel on a
  trunk could be cut past its foot and showed on the ground below it (every
  scenery scene). The trees keep their exact cut.
- **Starting Soon: the game name reads again.** "Stardew Valley" sat on the
  brightest part of the sun; the sun now sets lower and to the right, behind
  the fox's head, and the lede is on clear sky.
- **Stream Ending: the sleeping fox no longer lies on the campfire logs.** It
  is curled up beside them.
- **A failed avatar shows an empty mat, never the browser's broken-image
  icon** (it showed on the Tech Difficulties status chip).

### Changed
- **The wallpaper's name is cut card now**, in the set's title lettering,
  instead of a 16% veil that read muddy over the banded sky and let clouds
  show through. The birches moved left to clear it.

### Tests
- `test-kindling.mjs` (71 checks, was 58): bark marks stay on their trunks,
  the game name clears the sun, the sleeping fox clears the fire, and a failed
  avatar stays hidden. All four fail against 2.9.0.
- `scripts/perf-kindling.mjs` (dev tool): per scene, paints, raster and style
  work per second while nothing happens. `SECS=`, `CSS=` (inject a style to
  try a fix), `--shots DIR`.

## [2.9.0] - 2026-11-11

Kindling, made in Blender: a real paper fox and a paper stinger transition.

### Added
- **The fox is a paper model now**, built and rendered in Blender
  (`blender/kindling_fox.py`) from the same cut shapes as before, so it is
  still the Kindling fox, but every piece is card stock with thickness,
  layered so the head shadows the body and the body the legs, with folded ears,
  a paper-fibre bump and a contact shadow under the paws. Its tail now wraps
  round in front of the paws, cream tip forward.
  - **It moves, stop-motion at 8 fps:** two tail swishes, a slow head tilt,
    breathing, a blink and an ear flick in a 6-second loop; asleep, a slow
    breath and an ear twitch.
  - **It is lit for the scene it is in:** low golden-hour sun from the left
    (Starting Soon, chat preview, wallpaper by day); the campfire on its right
    with a cool moon rim at night (wallpaper), the firelight flickering frame
    to frame; curled up with the embers on its left (Stream Ending). The
    wallpaper swaps fox lighting along with its sky.
  - Shipped as WebP sprite sheets (`fox-sit.webp`, `fox-sit-night.webp`,
    `fox-sleep.webp`, 0.9 MB together) packed by `scripts/kindling-sprites.py`
    and stepped with two transform-only `steps()` animations, so playing them
    never repaints. If a sheet fails to load the flat SVG fox stands in.
- **A stinger transition**, `stingers/kindling.webm` (1.2 s, 60 fps, VP9 with
  alpha): three sheets of hand-cut card (ochre, rust, plum) slide in one after
  another and settle, the plum sheet holding with a cut-paper maple leaf over
  the cut point (600 ms), then they peel away front first to reveal the new
  scene, with a flurry of paper leaves on their edges and real shadows thrown
  onto the scene underneath. The sound is synthesized paper
  (`scripts/kindling-stinger-audio.py`): sheets sliding in from the right, a
  soft card tap as they settle, a rustle away to the left; about -20 LUFS. See
  the README for the OBS settings.
- `test-kindling.mjs` checks the fox: the right sheet for the sky, loaded, not
  the fallback, and playing; and that the wallpaper's sky change swaps it.

### Changed
- Starting Soon's fox moved right a little and down to scale 1, so the tag
  clears its head and its tail clears the goal card.

## [2.8.1] - 2026-11-11

Kindling refinement and quality pass: every scene and widget stress-rendered
with long names, missing data and every state, then fixed.

### Fixed
- **The countdown's "we're live!" moment was unreadable.** At zero the stamp
  sat on top of the faded 00:00 tags. The tags now come down and the stamp
  lands on its own paper card, sized to stop short of the fox (who now looks
  straight at it).
- **A long newest-follower name overflowed** the Be Right Back card under the
  socials column, and was clipped on Stream Ending's tag. Both shrink to fit,
  and Stream Ending wraps as a last resort instead of clipping. The follower
  count shrinks too, so a five-digit pack clears its tag.
- **"Back on Course!" let "Blown Off Course" ghost through** its translucent
  veil. The overlay is opaque now.
- **The avatar's alt text leaked** out of the frame whenever the image could
  not load. Kindling shows an empty paper mat instead.
- **The wallpaper's sky never changed after it loaded,** so a wallpaper left up
  from the afternoon stayed golden all night. It re-checks the clock every
  minute and crossfades to the new sky. The crossfade needed the scenery to cut
  the same hills whatever the sky (each layer now draws from its own random
  stream; night's extra stars used to re-cut every ridge, so the two skies
  ghosted against each other mid-fade).
- **Geese could pile up** while OBS paused a hidden source (each skein only
  removed itself when its animation finished). At most one is kept.
- **Per-frame filter work** the 2.8.0 performance pass missed, all the same
  rule (anything animating inside an element with a CSS `filter` re-runs the
  filter every frame):
  - the countdown's seconds digit flips inside its luggage tag, which carried
    a drop-shadow. Tags now draw their card, punched hole and shadow as
    pseudo-elements, with no filter on the tag;
  - chat slips: an animated emote inside a filtered slip re-ran the slip's
    shadow on every GIF frame. The slip is a pseudo-element with a plain
    box-shadow under it;
  - now-playing: the record spun inside the shadowed tag for as long as music
    played. The shadow is a pseudo-element now;
  - the wheel canvas redraws every frame of a spin; its shadow is a round
    box-shadow instead of a filter.
- Shoutout raid cards no longer pick up the card's gold glow (Kindling is
  matte).

### Changed
- The fox's legs are rust with dark socks below, not two black pillars.
- Tech Difficulties' lede fits on one line.
- The webcam frame scales its tape, sprig and name tag down on small sources.

### Added
- `scripts/test-kindling.mjs` (`npm run test:kindling`, and in CI): renders
  every Kindling scene and checks for page errors and missing files, animation
  inside a filtered element, anything invisible under `?still`, content in the
  chat column or Spotify slot (with a 29-character follower name), long names
  fitting their cards, and the wallpaper's sky change replacing its scenery.
  It caught two of the fixes above before they shipped.
- `test-chat-preview.mjs` accepts a skin that paints the chat card on
  `.pc-inner::before`.

## [2.8.0] - 2026-11-11

Kindling, the November set: a fifth scene set, designed end to end by Claude.

### Added
- **PRISM Kindling** (`prism-kindling`, source `themes/kindling/`). A cut-paper
  diorama of a November hillside. Every scene is built from stacked sheets of
  flat card stock with scissor-cut edges and one soft shadow under each sheet:
  no gloss, no glow. Kindling is paper plus fire, so the set runs from golden
  hour to embers.
  - **Starting Soon:** a low paper sun behind the ridge, birch trunks, and the
    fox sitting on the ridge watching it. The countdown hangs on two luggage
    tags strung on twine; a tag swings when its digit changes, the tags warm up
    for the last ten seconds, and a "we're live!" stamp lands at zero.
  - **Be Right Back:** dusk, a campfire and a steaming mug on a stump, the
    fox's spot empty and its paw prints heading off ("gone to fetch more
    firewood").
  - **Stream Ending:** night, a paper moon, the fox curled up asleep by the
    embers. "Thankful for You", with the follower count and the newest
    follower on tags.
  - **Tech Difficulties:** a November gale. Leaves blow sideways, the title is
    knocked crooked, and the five checks hang as tags that sway in the wind;
    results arrive as ink colours (spruce ok, rust wobble, cranberry broken).
  - **Wallpaper:** the whole diorama, with the sky picked from the clock:
    golden by day, dusk in the evening, moon, stars and a campfire at night.
    `?sky=golden|dusk|night` forces one.
  - **Webcam frame / in-game layer:** a torn paper mat taped at the corners,
    a few leaves skittering along the very bottom edge only.
  - **Thank You:** the follower's name drops in on a luggage tag, swings on
    its string, settles, and a "welcome to the pack" stamp thumps onto it.
  - **Widgets:** chat as torn paper slips (the chatter's Twitch colour lives on
    a strip of tape beside the name, so it never fights the paper for
    contrast); the shoutout as a ruled field-journal page with the clip held
    down like a photo; now-playing as a paper tag with the album art turning
    like a record; redeems as taped-up paper cards, a copper coin, seed-packet
    slots and a wheel in rust, moss, ochre, plum, cranberry and spruce.
  - **Sound kit:** `--fx-kit:kindling` (wood-block knock, twig snap, kalimba,
    glockenspiel, a fire that crackles up, a crumpled page). Needs the
    matching `fx.js` in Stream Manager; older versions fall back to the
    default kit.
- **Fraunces**, vendored (static instances with its SOFT and WONK axes baked in,
  so the soft, slightly wonky cut works in OBS without
  `font-variation-settings`).
- `scripts/fetch-fonts.py --family NAME` fetches one family and merges it into
  `prism-fonts.css`, leaving every other family's files untouched (Google
  re-cuts its files now and then, so a full re-fetch churns the whole folder).
  The script now keeps italic faces (`font-style` was hard-coded to normal) and
  points weights that Google serves from one variable file at a single woff2
  instead of saving duplicates.

### Layout decisions (Kindling only)
- **The chat column is reserved.** OBS's PRISM Chat source sits at x 40-740,
  y 240-1040 on every standby scene, which overlapped the left side of every
  set. Kindling keeps that column for scenery only and puts all content in
  x 780-1880. The Spotify slot (x 700-1220, y 925+) and the Base webcam corner
  (x 1620+, y 880+) stay clear too. Add `?slots` to any Kindling scene to
  outline all three.
- Featured viewers hang in a short column above the chat column (y 16-232),
  the one free strip on Kindling's Starting Soon.

### Performance
Measured in a headless software render (relative numbers only):
Kindling's scenes run at 55-60 fps against Haunt's ~42 on the same machine.
Getting there meant three findings worth keeping:
- A full-frame `mix-blend-mode` (the paper grain) re-blends every pixel every
  tick: 19 -> 32 fps when it became normal blending.
- Anything that moves **inside** an element with a `filter` re-runs that
  filter every frame. A bobbing leaf on the goal bar inside its shadowed card
  cost ~9 fps on its own; the breathing fox and the mug's steam did the same
  to their shadows. Kindling's paper cut-outs hold still, and shadows sit on
  the static parts only.
- Shadows on drifting clouds are drawn into their SVG rather than filtered.

## [2.7.2] - 2026-11-04

### Added
- `scripts/render-branding.mjs` + `tools/render-branding.bat` — render the
  branding sources to PNG using the Playwright already in `devDependencies`.
  `branding/2.x/source/render.py` needs Python's Playwright, which isn't
  installed here; output names and sizes match it exactly, so the two are
  interchangeable.

### Fixed
- **The 2.1 offline banner rendered without the avatar.** `soft-offline.html`
  and `youtube-banner.html` both reference `avatar_hi.png`, which no longer
  existed anywhere on disk — lost when `branding/` was reorganised into
  `2.0/` and `2.1/`. Rendering produced a blank iridescent disc where the
  portrait belongs. Restored from the live 600×600 Twitch avatar, which is
  double the 300×300 the 2.0 source used, so the portrait is sharper than
  the banner currently on the channel. All local image references across
  every branding source now resolve.

## [2.7.1] - 2026-11-04

### Fixed
- **The YouTube link in every overlay was a 404.** `prism-config.js` carried
  the handle as `NeoTheFox-98`, with the hyphen. The real handle has none:
  `youtube.com/@NeoTheFox98` resolves (and is the canonical URL YouTube itself
  reports for channel `UCIJQfv1gmlQrdtmIyq170_g`), while
  `youtube.com/@NeoTheFox-98` answers **404**. Both the `url` and the
  displayed `label` are corrected, so the socials ticker on every scene in
  every set now points somewhere real. Verified both handles live before
  changing anything.
- Same handle corrected in `panels/prism-schedule.html` (the Twitch panel's
  YouTube pill linked to the dead URL) and in the offline-screen sources under
  `branding/2.0/` and `branding/2.1/`, where it showed as display text. The
  copy in `branding/2.1/_to_delete/` is left as-is, being on its way out.

### Added
- `tools/fetch-live-branding.bat` — snapshots the channel art that is live
  right now (Twitch avatar, banner, offline screen and all six panels;
  YouTube avatar and banner) into `branding/_live-snapshot-<date>/`, so the
  repo's branding sources can be diffed against what viewers actually see.
  Read-only against both services.
- `tools/push-only.bat` — pushes an existing commit without staging anything,
  for when the working tree holds unrelated work in progress that
  `commit-and-push.bat`'s `git add -A` would otherwise sweep up.

## [2.7.0] - 2026-11-04

Soft Holo overhaul: layered ambient motion, sharper assets, and a dead API
that had been failing silently since DecAPI retired the endpoint.

### Fixed
- **The "newest in the pack" card never appeared.** DecAPI's
  `/twitch/followers` endpoint is gone: it answers **410**, so the engine threw
  a console error on every 60-second refresh and `.js-latest-wrap` stayed
  `hidden` forever. That silently broke the newest-follower card on
  **Be Right Back, In-game and Stream Ending in all three 2.0 sets** plus the
  1.x scenes. The name now comes from `prism-followers.json`, which
  `tools/refresh-followers.bat` already writes from the Twitch Helix API,
  newest first. Verified live: the card shows again and the scenes make zero
  failed requests.
- The engine no longer requests the dead endpoint at all, and skips the
  lookup entirely on scenes with no `.js-latest` hook.

### Added
- **Layered ambient motion in Soft Holo.** Three blobs now drift at three
  different distances and speeds, so they read as three depths rather than one
  moving mass. The paws breathe on five staggered phases, the avatar bobs, a
  slow sheen crosses the stickers and tags, and a glint travels the filled part
  of the goal bar. Everything animates transform/opacity only.
- **Countdown polish on Starting Soon.** A conic progress ring driven by a new
  `--cd-progress` custom property, digits that pop only when they actually
  change, a `.cd-final` emphasis for the last ten seconds, and a "we're live!"
  sticker that replaces the clock at zero.
- **Scene-to-scene transition.** A branded iridescent wipe plays once on load,
  so an OBS cut into a PRISM scene arrives on a sweep instead of a hard pop.
  CSS only. Scenes that sit on top of live content (in-game, chat, webcam
  frame) opt out with `.no-wipe`.
- **Film grain and bloom.** One static overlay layer: fine grain so flat pastel
  areas don't band under stream compression, plus a soft light wash. Static on
  purpose; animated grain would repaint the whole frame every tick.
- **Hi-dpi rendering.** Set a Soft Holo browser source to 3840x2160 and scale
  it to 1920x1080 on the canvas: the layout renders at 2x and OBS downsamples,
  so type, borders and the offset shadows land noticeably sharper. At 1920 wide
  nothing changes.

### Changed
- **The avatar is no longer upscaled.** Twitch serves the portrait at several
  sizes and DecAPI hands back the 300x300 one, which every set draws larger
  than life size. The engine now rewrites the URL to the 600x600 variant (with
  a fallback to the original if it ever 404s), so a 323px avatar downsamples
  from 600 instead of stretching from 300.
- Soft Holo's richer paw art: a drop shadow lifts each paw off the background
  and a gradient mask fades the pads, so they read as lit rather than as flat
  cut-outs. Stickers, tags, chips and cards gained a second, softer ambient
  shadow under the hard offset one.
- Every continuously animated element in Soft Holo is GPU-promoted. The blobs
  carry `filter: blur(120px)` at 900px square; without promotion the browser
  re-rasterizes that surface on each frame of the drift, which is the cost that
  shows up once OBS is also encoding.

## [2.6.0] - 2026-10-27

Haunt refinement: smoother motion and room for the fifth social.

### Added
- **Fluid motion across the Haunt scenes.** Everything moves with transform
  and opacity only, so OBS composites it on the GPU instead of repainting.
  - The avatar's foxfire ring turns slowly (its own layer; the old ring
    animated box-shadow, which repaints every frame).
  - A band of moonlight glints across each title every 11 seconds.
  - The dead tree sways a fraction of a degree from its trunk, and the fox
    breathes from its paws. Each has a layer sized to its shape.
  - Wisps drift on curved, looping paths and flicker independently.
  - Countdown digits and follower counts roll up out of the fog when they
    change (only on a real change; the countdown rewrites the same text four
    times a second).
  - A soft light sweeps along the follower goal bar.
  - A shooting star crosses the sky every 18 to 42 seconds (not in `?calm`).
  - The social signpost rows slide in one after another; entrances use a
    longer, softer ease.
- **Signpost socials.** With five socials (Discord was added on Oct 23) the
  footer chips collided with the countdown on Starting Soon and the
  headstones on Stream Ending. Socials are now a vertical list in the left
  column (`.socials.post`), clear of the countdown and of the OBS Spotify slot.

### Fixed
- **Titles showed a dark hole in "OO"** (SOON, MOON). Cinzel Decorative's
  kerning overlaps the two letters and gradient-clipped text renders the
  overlap as a hole. Titles now use `font-kerning:none`; ligature and `calt`
  switches and letter-spacing were tried and do not fix it.

### Performance
- Measured in headless Chromium (software rendering, so relative only):
  Starting Soon 57.6 fps against 57.9 on 2.5.1, Stream Ending 59.3 against 59.9.
  A pulsing moon halo was tried and removed: scaling the 1600px glow cost
  about 9 fps.

## [2.5.1] - 2026-10-14

### Fixed
- **Haunt's social chips ran under the Spotify now-playing widget** in OBS.
  The widget sits bottom-centre on every standby scene (x 700-1220,
  y 925-1080). Found in the first live check in OBS. Footer chips now wrap
  into a 2x2 block that ends before x 700 (`.foot .socials`). Tech
  Difficulties' headstone tiles moved up out of the same slot, and Stream
  Ending's headstones moved up 26px to make room for the second row of chips.

## [2.5.0] - 2026-10-13

Pairs with Stream Manager 0.13.2 (the Haunt sound kit, per-kind hype cues and
the Risky wheel rim).

### Added
- **PRISM Haunt (`prism-haunt`), the Halloween set: "Foxfire Moonlight".**
  A moonlit wood at midnight with all 9 scenes plus chat, shoutout,
  now-playing and redeem skins, so it switches from the dashboard like the
  other sets. It is seasonal, so switch to it by hand.
  - `themes/haunt/haunt-scene.js` builds the shared scenery from a
    `data-haunt` word list: moon, crescent or blood moon, a dead tree, a fox
    howling on the ridge, two layers of pines, eyes that open and blink,
    foxfire wisps, bats, soft lightning, graves and a cobweb. It is seeded,
    so every load looks the same. `?still` or reduced-motion freezes it all.
  - Scenes:
    - **Starting Soon:** the fox howls in front of a rising moon, and the
      countdown is carved in headstones ("it begins…" at 0:00).
    - **BRB:** the fox has gone, and glowing paw prints lead into the trees.
    - **Stream Ending:** "Until Next Full Moon", with the tally on headstones.
    - **Tech Difficulties:** blood moon, "The Spirits Are Interfering", and
      check tiles shaped as headstones. The all-clear reads "It Lives!".
    - **Thank You:** "a new soul joins the pack".
    - **Wallpaper:** falling leaves and embers; the moon flares on each redeem.
    - **Webcam frame and Gameplay:** a foxfire frame with a cobweb.
  - The PFP credit (`art · Yushy_Norev`) sits under the avatar.
  - Redeems:
    - Every card is an obsidian slab ringed in foxfire, and Risky uses
      blood red.
    - Velvet wheel segments with a foxfire ring and a glowing seal hub.
    - A cursed gold coin.
    - Headstone slot reels.
    - Featured Viewers hang in the upper-right sky on Starting Soon.
  - The theme sets `--fx-kit:haunt` so Stream Manager plays creepy sounds:
    - a knock and a bone rattle while things spin
    - a detuned minor-key music box on a win
    - a chapel bell over an organ swell on a big win
    - a sinking ghost moan on a loss
    - thunder on Risky and hype
  - Preview and comfort switches on any Haunt scene URL: `?still` freezes all
    motion (Windows' "reduce motion" does the same), and `?calm` keeps the slow
    drift but drops the eyes, bats and lightning.
  - Hype sounds scale with the event: a soft chime for follows and first-time
    chatters, the bell for subs and bits, and thunder only for raids and the
    Risky wheel. The Risky wheel gets a blood-red rim (`--wheel-ring-risky`).
  - The countdown's settings gear is invisible on stream and appears when you
    hover it in OBS Interact. A countdown over 99 minutes still fits.
- **Fonts:** Cinzel and Cinzel Decorative (700/900, OFL) are vendored in
  `fonts/` and added to `fetch-fonts.py`, so a re-fetch keeps them.

### Fixed (found in review before release)
- With `?still` or reduce-motion, every scene's title stayed invisible: the
  entrance held it at opacity 0 and a heavier title selector beat the reset.
  Entrances now use fill-mode `backwards`, so an element ends on its own
  styles, and frozen modes simply drop the animation.
- The same `forwards` fill was wiping the glow off every ribbon tag after its
  entrance. It is fixed by the same change.
- The blood-moon tint also filled the dead tree's open branch strokes.
  Silhouette colours are now `--h-far/-mid/-near` on `.stage`, read by
  `haunt-scene.js`.
- A `.card` placed directly on the stage (the wallpaper quote) fell back to
  `position:relative`.
- Bats can no longer pile up while an OBS source is hidden but not shut down.
- Fit-to-width names (Stream Ending headstone, Thank You) re-fit once the
  webfonts load.
- Right-aligned chat kept a coloured left edge.
- The grain layer no longer uses a full-screen blend mode, which is cheaper
  in OBS.

### Changed
- `build-obs-set.py` builds `prism-haunt`.
- `test-chat-preview.mjs` renders Haunt's chat preview too. Its "PRISM family
  is applied" check now reads the vendored families from `fonts/prism-fonts.css`
  instead of a hard-coded list, which had gone stale the moment Cinzel arrived. Add it to Stream Manager's
  `config.json` → `scene_sets` to have the dashboard offer it.

## [2.4.1] - 2026-10-04

Pairs with Stream Manager 0.13.1.

### Fixed
- **Featured Viewers covered the Starting Soon layout** (it sat bottom-right on
  top of the Followers goal in every set). The widget is now compact avatar
  chips, and each set's `redeem-theme.css` places it in its own free space via
  `--feat-top/-right/-left/-dir/-gap/-avatar/-name-max`:
  Signal under the Channels/Followers column, Soft under the countdown, Holo
  (built-in defaults) in a column right of the timer.

## [2.4.0] - 2026-10-02

Pairs with Stream Manager 0.13.0 (the wheel redesign).

### Added
- **Featured Viewers widget** (Stream Manager `static/interactive/featured.html`):
  the Lucky Wheel's Featured Viewer outcome shows the last three winners'
  Twitch avatars on Starting Soon. It replaces three hand-placed image sources
  whose files went missing. Themed per set via `redeem-theme.css`
  (`.ov-featured`): sticker cards in Soft Holo, notched readouts in Signal.
- **Active-effect chips** (`status.html`, `.ov-status`): "Silly voice 4:12",
  "Upside-down 0:41"… so chat can see what a spin turned on and for how long.
- **Chat event cards (phase 5):** subs, resubs, gifts, gift bombs, raids and
  cheers render inline as highlighted cards. `prism-chat.js` handles
  `kind:"event"` and a `msg` carrying an `event`; the type is whitelisted
  before it becomes a class name. Styled in all three chat skins
  (`.pc-event`, `.pc-event-line`, `.pc-ev-<type>`), and readable with no
  theme loaded (base layer). The chat preview cycles a cheer, a resub and a
  raid so every set shows them.
- **7TV / BetterTTV / FrankerFaceZ emotes (phase 6)** arrive as ordinary
  `emote` fragments with a `provider` field; no overlay change was needed.

### Fixed
- **The chat harness's fake server truncated non-ASCII JSON.** It set
  `Content-Length` from the string length, not the byte length, so any payload
  with an em dash was cut short and the overlay silently rendered nothing. Any
  test sending such a payload would have failed for the wrong reason.

### Tests
- `scripts/test-chat-overlay.mjs` section 11: event cards render with their
  type class and line, keep the attached message, hide an empty body, a cheer
  stays a message, and an unknown type never becomes a class (40 checks, was 33).

## [2.3.0] - 2026-10-01

### Added
- **Channel-point redeem overlays follow the active set.** Stream Manager's
  coin flip / 50-50, Lucky + Risky wheel, slots and hype overlays
  (`static/interactive/*.html`) were the last on-stream pieces still locked
  to the 1.x holo look. Each set now ships `redeem-theme.css`, which they load
  from `/overlays/active/` and re-read every 60s, the same contract as
  `shoutout-theme.css`. Holo's (`widgets/theme-holo-redeem.css`) is empty, so
  holo keeps the built-in look and switching back clears a 2.0 theme.
  - **Soft Holo:** cream sticker cards with a tilt and offset shadow, pastel
    pill labels, a flat pastel wheel, an iridescent-ring coin.
  - **Signal:** notched panels with a `// CH.PTS` header strip and scanlines,
    an octagonal token coin, a HUD wheel with lit rim arcs, `INCOMING // RAID`.
  - The wheel is a canvas, which CSS cannot reach, so a theme hands it
    `--wheel-*` tokens. A theme palette replaces only the default colours
    games.py fills in; a colour set by hand on a segment is kept.

### Changed (Stream Manager overlays)
- The four overlays load the vendored `/overlays/PRISM/fonts/prism-fonts.css`
  instead of Google Fonts, so there is no network at load.
- `hype.html` no longer shows `&amp;` for a name containing `&` (it escaped
  into `textContent`, which escapes again).

### Tests
- `test-socials.mjs` requires `redeem-theme.css` in every 2.0 set, and the
  no-`@import` guard now covers every widget theme, not just chat's.

## [2.2.2] - 2026-09-30

A tree-wide audit of 2.0. Nothing here changes how a set looks; all of it is
things that were quietly wrong, found by checking rather than by breaking.

### Fixed
- **The dashboard offered two scene sets that cannot work.** `modern` and
  `retro` were still in stream-manager's `scene_sets`, so either was one click
  away on the Overview tab. `modern` provides four of the eight canonical
  scenes; `retro` provides *none*: it still carries its 1.x filenames
  (`starting-soon-win9x-v3.html`, `be-right-back-win98.html` and friends), so
  choosing it mid-stream 404s every OBS browser source at once. Both are relics
  that `prism-holo` replaced. They are out of `scene_sets`, and
  `scripts/test-socials.mjs` now fails if an offered set is missing any
  canonical scene.
- **Every set's `chat-preview` scene still advertised the retired third-party
  widget.** It linked the stopgap sheet and its on-screen copy told you to
  paste that file into someone else's Custom CSS, two releases after 2.1.0
  made chat PRISM's own, and one release after 2.2.1 fixed exactly that claim
  in the README without touching the page it described. Worse than stale: the
  preview and the overlay had no DOM in common. `core/prism-chat-demo.js`
  emitted the third-party markup while the sheet that actually ships,
  `chat-theme.css`, styles `.pc-*` and was previewed by nothing.

  `prism-chat-demo.js` now builds the same `.pc-item > .pc-inner > .pc-meta /
  .pc-reply / .pc-body` DOM `core/prism-chat.js` builds, with the same max,
  the same `[0.72, 0.50, 0.30]` fade ramp and the same `.pc-newest` rule, and
  cycles the variants a theme has to style (first-chatter, mod, VIP,
  broadcaster, cheer, mention, reply, `/me`). All three preview pages were
  rewritten to load `prism-chat-base.css` plus their set's skin. The preview
  now shows what ships.
- **The retired stopgap sheets were shipping into the live overlay folder.** A
  2.0 set copies its whole theme folder, so `prism-chat-soft.css` was sitting
  in `overlays/active/` on a running stream, loaded by nothing.
  `build-obs-set.py` gained `THEME_SKIP`, which names them rather than
  pattern-matching, so putting one back has to be deliberate.
- **`core/prism-chat-holo-iridescent.css` was dead and still built.** 15.5 KB,
  listed in `build-obs-set.py`'s `ASSETS` and copied into every holo build,
  loaded by absolutely nothing; the old preview had those styles pasted
  inline. The README claimed the preview was styled by it. Out of the manifest;
  `prism-chat-base.css` and `prism-chat-demo.js` take its place because the
  preview now needs the real base layer.
- README: the claim that "every set provides the same scene names" (false for
  `modern` and `retro`), the `scene_sets` example listing both, and the holo
  preview's styling.

### Added
- `scripts/test-socials.mjs` grew four guards, each one a defect above:
  every set offered in `scene_sets` must provide all eight canonical scenes;
  no page may link the retired sheet or point a viewer at the third-party
  widget; each preview must load the base layer, its set's skin and `#pc-feed`;
  and `prism-chat-demo.js` must build the real `.pc-*` classes and no others.
  A fifth catches the general case behind the dead-CSS bug: anything
  `build-obs-set.py` copies into every set that no page loads.
- The set check reads stream-manager's `config.json`, overridable with
  `SM_CONFIG` / `PRISM_OVERLAYS`. When it can't find it, it says so rather than
  passing silently. A check that verifies nothing while the summary reports
  success is worse than no check.

### Notes
- Rebuild the sets after pulling: `python scripts/build-obs-set.py`, then
  switch sets once in the dashboard so `overlays/active/` is refreshed.
- Three retired files are now shipped by nothing but are still on disk:
  `themes/signal/prism-chat-signal.css`, `themes/soft/prism-chat-soft.css`,
  `core/prism-chat-holo-iridescent.css`. The test suite reports them as safe to
  delete rather than failing; a red suite for a pending tidy-up is one people
  learn to ignore.
- Checked and clean, so nobody re-audits them: all five vendored font families
  are genuinely used (Chakra Petch + JetBrains Mono for Signal, Sora + Nunito
  for Soft, Space Grotesk + JetBrains Mono for Holo and both widgets);
  `prism-followers.json` is fetched at runtime by `prism-thankyou.js`; and
  `theme-holo-nowplaying.css` / `theme-holo-shoutout.css` only look unreferenced
  because the build renames them and the widgets load them from
  `/overlays/active/`.

## [2.2.1] - 2026-09-27

Documentation and CI. No change to any overlay.

### Fixed
- **The README documented the retired stopgap as the way to style chat.** It
  told you to paste `prism-chat-signal.css` into SoundAlerts' Custom CSS, which
  has been wrong since 2.1.0: PRISM renders chat itself. There is now a **Chat**
  section covering the four files, `scripts/deploy-chat.py`, the OBS URL, every
  query option, and the fact that chat is blank when Stream Manager is not
  running. The retired stopgap sheets are named as rollback-only.
- `chat/` was missing from the repository layout despite being a tracked folder.
- The Development section listed the checks to run and omitted the chat tests
  and `npm test` entirely.

### Added
- CI runs `scripts/test-chat-overlay.mjs` against a real chromium, so the 33
  behaviour checks are enforced on every push rather than only when someone
  remembers to install playwright locally.
- CI fails when `VERSION` has no matching entry in this changelog. The
  maintenance service already checked that weekly on the streaming PC; doing it
  at the commit is what catches the drift this release exists to fix.

## [2.2.0] - 2026-09-25

A full audit-and-fix pass over the chat overlay, end to end, plus moderation
sync pulled forward from Phase 4 because a message a mod deleted was staying on
stream. Two of the findings were load-bearing enough to measure.

### Added
- **Moderation sync (was Phase 4).** `CLEARMSG` removes the one message it
  targets; `CLEARCHAT` removes one chatter's messages, or clears the room when
  Twitch sends no target. Both replay from the backfill, so a deleted message
  does not come back when OBS refreshes the source. Pulled forward on purpose:
  with the default `?ageout=0` a deleted line could sit on stream for the rest
  of the broadcast.
- **`/me` support.** Actions arrive CTCP-wrapped; the wrapper is stripped
  server-side and the message renders italic in the chatter's colour
  (`.pc-action`). Twitch does not document whether a `/me` line's emote offsets
  are measured against the wrapped string or the body, so the feed *detects* it
  per message rather than guessing. An emote code is always a whole
  space-delimited word, so the origin whose spans land on whole words wins.
- **`scripts/test-chat-overlay.mjs`**: 33 behaviour tests that drive the real
  `prism-chat.js` in a real browser against a scriptable fake Stream Manager.
  The greps in `test-socials.mjs` check that the guards are still *spelled*
  right; this checks they still *work*. Skips cleanly when playwright is absent.
- Nine new guards in `test-socials.mjs` and 29 new cases in stream-manager's
  `tests/test_chatfeed.py`. Every one was verified by reverting the fix it
  covers and confirming it fails.

### Fixed
- **The poll spun at 400 requests/second.** `/api/effects/<channel>` reports the
  *global* effect id whenever a channel has no ring buffer yet, so once any
  other overlay's effect pushed that id past the chat overlay's high-water mark,
  every poll returned instantly with no events and was re-issued with zero
  delay, from overlay load until the first chat message of the run. A shoutout
  before anyone has chatted is enough to trigger it. The overlay now always
  takes a higher reported id, events or not (effect ids are global and
  monotonic, so this loses nothing), with a 1s floor behind it. Measured:
  1209 requests in 3s before, 3 after.
- **Badge lookups blocked the IRC thread, on every single message.** The badge
  cache judged staleness on its `ok` flag, so a failed Helix read was never
  considered fresh and the *next* message tried again, up to two 6-second
  requests on the one thread that answers Twitch's PING and dispatches every
  `!command`. A sustained Helix outage would have stalled chat and dropped the
  connection. The fetch now happens on a background thread, one at a time, and
  a failure backs off; the map is replaced rather than mutated so readers never
  need the lock.
- **`?max=1` rendered the only message on screen at 30% opacity**, and `?max=2`
  and `?max=3` dimmed the newest. The fade ramp is now capped below the newest
  message at every `max`.
- **A hung poll froze chat silently.** `fetch` has no timeout of its own, so one
  half-open request meant no messages and no console trace for the rest of the
  stream. Polls now abort after 40s (the server's long poll answers in 25).
- **Chat died for the rest of the stream if Stream Manager restarted.** Effect
  ids restart at 1, so the overlay waited for a number the new process would not
  reach for hours. It now notices the reported id going backwards, clears the
  stale column and re-backfills.
- **An out-of-range emote span ate the rest of the message.** A clamped span
  left the cursor past the end, so the trailing text vanished; spans that do not
  land wholly inside the text are dropped instead.
- **`?backfill=25` restored fewer than 25 messages** in proportion to how busy
  the mods had been, because moderation events share the ring buffer. It counts
  messages now, and still replays the moderation events that follow them.
- A malformed moderation payload could take the IRC connection down: the guard
  wrapped the emit but not the payload build.
- `deploy-chat.py` writes atomically and reads the file back, because a write
  has silently not persisted in this repo before (OneDrive). A failed deploy now
  exits non-zero instead of leaving a half-written overlay.
- Fonts are served as `font/woff2` rather than `application/octet-stream`.
- Removed a dead tag-unescape table from `chatfeed.py` and dead code from
  `deploy-chat.py`.

### Invariants these fixes depend on
Each of these looks like an obvious simplification. It is not.

- **Effect ids are monotonic within one server run.** Restart detection is
  entirely built on a reported id going backwards. If effect ids are ever made
  to persist across restarts, that detection silently stops working and needs a
  per-run nonce instead.
- **A badge map is replaced, never mutated in place.** `_badges()` iterates the
  map it was handed without holding the lock. Mutating the cached dict in place
  would be a data race on the IRC thread.
- **The badge refresh flag is cleared on every exit path**, including
  `BaseException` and a failure to start the thread. Latching it True freezes
  badges for the rest of the session.
- **Theme entry animations use `fill-mode: backwards`, never `both`.** A
  finished animation outranks inline style, so `both` pins every message at
  opacity 1 and kills the fade ramp.
- **The backfill routes through `handle()`, not `add()`.** Skipping the
  moderation kinds there brings deleted messages back on an OBS refresh.
- **`chat.py` dispatches CLEARCHAT on param count**: one param is a room clear,
  two is one user. Reading a timeout as a room clear wipes the overlay.

### Decided against
- **A `CONTRACT_VERSION` bump for the new `action` field.** The renderer refuses
  any payload whose `v` it does not equal, so a bump would blank the overlay
  until both halves redeploy. An additive field degrades to rendering `/me`
  upright, the better failure mode.
- **Falling back to a login when `CLEARMSG` carries no target id.** It would
  remove every message from that chatter, which is `CLEARCHAT`'s job. A single
  deletion must never wipe a visible history.
- **Making `/me !command` dispatch a command.** `_handle_privmsg` still tests
  the wrapped text for the prefix. Defensible either way and out of scope for a
  chat-overlay pass; noted so it is not rediscovered as a bug.
- **Hardening `chat.py`'s `_parse` against malformed IRC lines.** A line with no
  space after the tags would raise and force a reconnect, but there is no
  evidence in the logs that Twitch ever sends one, and touching the parser risks
  the path every message takes.
- **Priming badges synchronously at startup.** The first few messages of a
  session render without badge images instead. Blocking the IRC thread is what
  this release exists to stop doing.

### Notes
- Requires stream-manager v0.11.1. Run `python scripts/deploy-chat.py` after
  pulling, then refresh the OBS browser source.

## [2.1.0] - 2026-09-23

PRISM renders chat itself. The overlay reads Stream Manager's chat feed
(stream-manager v0.11.0) instead of restyling somebody else's widget, so
message lifecycle, mentions, moderation and event cards all become possible,
and chat finally follows the active set like every other surface.

### Added
- **`chat/prism-chat.html` + `core/prism-chat.js` + `core/prism-chat-base.css`**:
  the chat overlay. Backfills the newest 25 messages on load, then long-polls
  `/api/effects/chat`. No framework, no build step, no dependency.
- **`scripts/deploy-chat.py`** flattens the three sources into stream-manager's
  `static/chat/`. One OBS URL that never changes and is not tied to a set:
  `http://localhost:5000/static/chat/chat.html`
- **Three chat skins**: `themes/signal/chat-theme.css`,
  `themes/soft/chat-theme.css` and `widgets/theme-holo-chat.css` (built to
  `chat-theme.css` for `prism-holo`). Unlike the shoutout and now-playing holo
  themes, holo's chat skin is a real look, not an empty file: we own this
  markup now.
- **Placement is a feature, not a constant.** The page fills whatever box OBS
  gives the source, so geometry is the OBS transform: per scene, for free.
  `?anchor=top|bottom` and `?align=left|right` set orientation; `?max`,
  `?ageout`, `?backfill` and `?theme` tune the rest.

### Fixed
- **A `since=0` poll would have spun at full speed.** `/api/effects/<channel>`
  answers a first poll immediately rather than long-polling, so a renderer that
  re-polls on response burns a core until the first event ever fires. The loop
  paces itself to one request every 2s until it has a real id. Measured: 3
  requests in 5 seconds against an empty bus.
- **Chat is untrusted input.** Nothing in the message path touches `innerHTML`;
  a message whose text is `<img src=x onerror=...>` renders as literal
  characters. This page shares an origin with the Stream Manager dashboard.
- **The fade ramp keyed off the wrong end**, so any `?max` other than 6 dimmed
  the middle of the column and left the oldest messages bright. It now indexes
  from the oldest end and only applies once the column is full.
- **An empty message id swallowed every later id-less message**, because the
  dedupe selector `[data-id=""]` matches them all.
- **Usernames were ellipsised at five characters.** `max-width:60%` on a
  `width:fit-content` panel is a circular constraint; the name now shrinks only
  when the panel reaches the column edge.
- **A theme's entry animation would have killed the fade ramp.** CSS animations
  outrank inline style, so `fill-mode:both` pins every message at opacity 1.
  All three skins use `backwards`, and the test suite asserts it.
- Age-out timers no longer fire on messages already trimmed away; `?max=0` is
  clamped to 1 instead of dropping everything; a message that somehow arrives
  without fragments falls back to its raw text.

### Notes
- Nothing renders on stream until the overlay is added to OBS. The old
  SoundAlerts chat source is untouched and stays the rollback.
- Themes must never `@import` fonts: the page re-reads the active theme every
  60s, so an import re-downloads the whole set each time (the 2.0.2 shoutout
  bug). `scripts/test-socials.mjs` now fails the build if one appears.

## [2.0.3] - 2026-09-23

### Fixed
- **The chat sheets hid the six newest messages.** `.chat--list` is a flex
  column with `justify-content:flex-end` and `overflow:hidden`, so SoundAlerts
  appends new messages at the bottom and clips old ones off the top, so the
  newest message is `:last-child`, not `:first-child`. Both 2.0 sheets (and the
  1.x holo sheet they inherited it from) counted from the wrong end, so the
  message cap and the fade ramp applied to the newest messages instead of the
  oldest. Now `:nth-last-child` throughout.
- **`overflow-y:auto` fought the widget's own bottom anchoring.** Removed; the
  native `overflow:hidden` is what makes messages stack upward from the bottom.
- **Soft Holo's header stretched the full column width.** A duplicate `display`
  declaration left it blockified as a flex item. Now `align-self:flex-start`
  with `width:fit-content`, so the pill hugs its text.
- Soft Holo's newest-message highlight was Signal's dark teal; it is now a
  lighter purple that belongs to the set.

### Changed
- **The chat sheets are structure only.** SoundAlerts' own widget controls win
  over pasted CSS, so font family, size, colour, outline and shadow now live in
  the widget UI (32px messages, 28px names) and the sheets keep only what the
  controls can't do: panels, the accent bar, the header, avatar and badge
  sizing, emote sizing, the message cap and the fade ramp. This removes a class
  of conflict rather than trying to win it.
- Message cap is the newest six, with the oldest three stepping down to 72% /
  50% / 30% opacity.
- Emotes render at `1.4em` instead of Twitch's 28px default.

## [2.0.2] - 2026-09-21

### Added
- **The shoutout card and the now-playing widget follow the active set.**
  Each set now ships `shoutout-theme.css` and `nowplaying-theme.css`. Both
  widgets load theirs from `/overlays/active/` and re-read it every minute, so
  switching sets in the Stream Manager dashboard restyles them without
  refreshing the OBS source.
  - **Signal:** a notched "INCOMING TRANSMISSION" panel, a notched avatar, a
    scanlined clip window and a cyan rail; now-playing becomes a HUD strip.
  - **Soft Holo:** a cream sticker card with an offset shadow, a round avatar
    in the iridescent ring and pastel pills; now-playing becomes a rounded pill.
  - **Holo:** its two theme files are empty on purpose, so switching back to
    holo clears a 2.0 theme and leaves the widgets' built-in look.
- The theme files only restyle. The shoutout card's markup, queue, timers and
  show/hide transitions are unchanged, and the 32-check harness passes against
  both copies of the card.
- The now-playing widget is hosted on GitHub Pages, so it reads its theme from
  `http://localhost:5000/overlays/active/`. `?theme=<url>` overrides that. If
  Stream Manager isn't reachable, the widget keeps its last theme, or the holo
  look on a cold start.

## [2.0.1] - 2026-09-21

### Fixed
- **Tech Difficulties never authenticated with OBS.** The websocket login
  sent hex digests; OBS websocket v5 expects base64
  (`base64(sha256(base64(sha256(password + salt)) + challenge))`). With OBS's
  authentication on, the scene could never connect: PC LINK read
  DISCONNECTED and the automatic switch back to *Starting Soon* never
  happened. Fixed in `core/prism-techcheck.js` (2.0 sets) and in the holo
  scene's inline copy.
- **The OBS tiles no longer depend on that websocket.** The 2.0 scene now
  reads OBS state from Stream Manager's `/api/status`. Stream Manager
  already polls OBS with the password from its `.env`, so no secret has to
  live in a browser source. PC LINK and OVERLAY light up from that. The
  websocket is still used, when it can connect, for the desktop-audio tile
  and the scene switch.

## [2.0.0] - 2026-09-18

PRISM 2.0: two new scene sets, switchable from the Stream Manager dashboard.
The 1.x holo-glass set stays as a third option, unchanged.

### Added
- **Two new scene sets**, each with the full set of scenes Stream Manager
  expects plus a new in-game layout:
  - **PRISM Signal** (`themes/signal/`, builds to `prism-signal`): sci-fi HUD
    with a grid, scanlines, notched panels, corner brackets and terminal
    readouts, in cyan and magenta with amber for warnings. Chakra Petch +
    JetBrains Mono.
  - **PRISM Soft Holo** (`themes/soft/`, builds to `prism-soft`): pastel
    iridescence, sticker cards with offset shadows, paw marks. Sora + Nunito.

  Scenes in each: starting-soon, be-right-back, stream-ending,
  tech-difficulties, webcam-frame, wallpaper, chat-preview, thank-you, and
  **gameplay** (new: a frame layer that goes over the game capture, with a
  webcam window, latest follower, follower goal, and marked slots for the
  now-playing and shoutout sources; `?demo` shows the slots).
- **Chat CSS for each set**: `prism-chat-signal.css` and `prism-chat-soft.css`,
  ready for SoundAlerts / OBS Custom CSS. They use the chatter's own colour.
- **Scene logic in shared modules** so the two sets don't each carry a copy:
  `core/prism-countdown.js`, `prism-techcheck.js`, `prism-thankyou.js`,
  `prism-wallpaper.js`, `prism-chat-demo.js`. Behaviour matches the 1.x
  scenes (the holo set keeps its inline copies, untouched). The countdown is
  now based on the wall clock, so a throttled source can't drift.
- **Engine hooks**: `.js-name` (display name from config), `.js-game` /
  `.js-title` (current Twitch category / title via DecAPI, cached like the
  rest), `.js-goal-left`, and `.js-goal-segments` for segmented meters.
  `data-prism-socials="named"` also renders each network's name.
- **Goal stepping**: `goalStep` in `prism-config.js` (set to 25). Once the goal
  has been reached, the next multiple of `goalStep` is shown instead: 119
  followers with a goal of 100 now reads 119 / 125. Before this, the bar sat
  full at 119 / 100. This also applies to the holo set.
- Socials in the config carry a `name` ("YouTube", "Telegram", …).

### Changed
- **Design rules for 2.0 sets**: nothing on stream below 22px (labels) or 24px
  (content), and one thing moves continuously per scene. Scenes carry
  their real state (Pre-show / Paused / Offline / Signal lost) instead of a
  "LIVE" pill on scenes shown before or between live segments.
- `scripts/build-obs-set.py` builds all three sets (`prism-holo`,
  `prism-signal`, `prism-soft`), or one with `--set`. Theme paths
  (`../../core/` etc.) are flattened like the holo ones.
- `scripts/fetch-fonts.py` also vendors Chakra Petch, Sora and Nunito (and
  JetBrains Mono 400). `fonts/` now holds 69 files, and a scene only
  downloads the faces it uses.
- The maintenance check compares every built set with its source, not just
  `prism-holo`.
- `scripts/test-socials.mjs` also checks every 2.0 set: all nine scenes
  present, config loaded before any core module, and every local file a scene
  links to exists.

### Fixed
- **CI was red since 1.7.2**: `.github/workflows/ci.yml` still compiled and
  tested `prism_shoutout_service.py` and `prism-shoutout/`, which moved to
  stream-manager. Those steps are gone. CI now compiles `scripts/*.py`,
  syntax-checks every `core/*.js`, and dry-runs the set build.
- README: the maintenance section described checks (venv, secrets file) that
  1.7.3 removed.

### Stream Manager (separate repo)
- `config.json` `scene_sets` gains `prism-signal` and `prism-soft`, and
  `static/dashboard.js` gives all three PRISM sets proper labels. Restart
  Stream Manager to pick up the config (it reads `scene_sets` at startup).

## [1.7.4] - 2026-09-15

### Changed
- **The overlay harness takes a path and no longer assumes a transport.**
  `scripts/test-shoutout-overlay.mjs` defaulted to `widgets/prism-shoutout.html`
  and only understood a WebSocket, so it could only ever test this repo's card.
  It now accepts a target path and records the overlay's clip reports from
  either a WebSocket `send` or a `POST /api/shoutout/clip`, which means the same
  32 checks run against Stream Manager's `static/interactive/shoutout.html` too.

      node scripts/test-shoutout-overlay.mjs "<stream-manager>/static/interactive/shoutout.html"

### Fixed
- **The README described the wrong card as the one in use.** 1.7.2 said the
  WebSocket contract on `ws://127.0.0.1:8777` "has to stay in step across the
  two repos". It does not: nothing serves that port any more. OBS loads Stream
  Manager's HTTP/long-poll copy of the card, and the 1.7.1 stall fix was
  deployed here while the overlay actually on screen still had the bug. The
  README now says plainly that there are two cards, which one OBS loads, and
  that a change has to land in both.
- The comparison table no longer lists "OBS audio ducking" as something the
  service does. It does not; Stream Manager dropped ducking deliberately.

## [1.7.3] - 2026-09-15

### Changed
- **The maintenance script now checks what this repo actually owns.** With the
  service gone it was warning about things that are no longer PRISM's business:
  it looked for `requests`/`websockets` and for `prismenv/prism-secrets.json`,
  both of which moved to stream-manager with the service. Those two checks are
  replaced by one that runs `scripts/test-shoutout-overlay.mjs` and reports how
  many checks passed. The overlay is this repo's half of the feature, so that
  is the thing worth guarding.
- The **Launchers** check understands the `set "PY=python"` fallback every
  `tools/*.bat` carries, so a missing `prismenv/` is no longer reported as six
  broken launchers. It counts them separately instead.
- Removed `tools/Start-PRISM-Shoutout.bat`; it started a service that is not
  here any more. Start the shoutout service with the rest of Stream Manager.

### Fixed
- The overlay harness has **32** checks, not 33 as 1.7.1 and the README claimed.

## [1.7.2] - 2026-09-14

### Changed
- **The shoutout service has moved out of this repo.** It was merged into
  [stream-manager](https://github.com/CarlFox98/stream-manager) as
  `stream_manager/shoutout.py` at the start of September; the working copy here
  was moved out then, but the deletion was never committed, so the repo still
  carried a stale second copy. Removed `prism-shoutout/` and
  `prism_shoutout_service.py`, and rewrote the README around the split.

  PRISM keeps the presentation half: `widgets/prism-shoutout.html` and
  `scripts/test-shoutout-overlay.mjs`. The WebSocket contract between them
  (`ws://127.0.0.1:8777`, card payload out, `clipstart`/`clipend` back) is
  unchanged and is what has to stay in step across the two repos.

## [1.7.1] - 2026-09-13

### Fixed
- **Shoutout clips no longer freeze on screen.** A starved `<video>` is not a
  `<video>` in error: when the MP4 stops arriving mid-playback (a CDN hiccup, a
  signed URL that has gone stale while the card waited in the queue, a decode
  stumble) the element simply stops advancing. No `error` fires, no `ended`
  fires, so nothing released the OBS duck and nothing shortened the card. The
  result was a frozen frame holding the screen for the clip's full runtime
  while game and music audio stayed lowered until the service's 65-second
  safety timeout.

  The overlay now watches that `currentTime` is actually advancing and routes a
  stall into the same recovery path as an outright error: release the duck,
  fall back to the thumbnail, shorten the card. Two thresholds, both
  overridable per card from the service payload:
  `CFG.startMs` (8s: playback never began) and `CFG.stallMs` (3s: it stopped
  advancing). Detection lands within ~3.5s of a freeze.

  Every way a clip can die now goes through one `failClip()` path, so the duck
  is released exactly once regardless of which one happened.

### Changed
- `scripts/test-shoutout-overlay.mjs` models playback rather than stubbing it
  away: a controlled clock that drives intervals as well as timeouts, a DOM with
  working `appendChild`/`remove`/`querySelector` and captured event listeners,
  and a socket that records the `clipstart`/`clipend` traffic ducking depends on.
  32 checks, including a stalled clip, a clip that never starts, a clip that
  plays through untouched, and an outright error.

## [1.7.0] - 2026-08-31

Shoutout hardening pass, worked from the Aug 2026 audit of the feature.

### Added
- **Shoutout safety gates.** A raid used to reach the screen with nothing in
  front of it: no blocklist, no threshold, no human. There are now three gates
  in `config.py`: `BLOCKLIST` (never shouted, by command or raid),
  `RAID_ALLOWLIST` (if set, only these are auto-shouted on raid) and
  `RAID_REQUIRE_APPROVAL`, which parks the raid and waits for a mod to type
  `!so ok` (lapsing after `RAID_APPROVAL_TTL`).
- **Mod controls.** `!so skip` retires the card on screen, `!so clear` also
  drops the queue behind it, `!so off` / `!so on` stop and resume shoutouts
  (raids included), `!so ok` approves a pending raid and `!so status` prints
  the state. `skip` and `clear` are pushed to the overlay over the existing
  WebSocket, so they land mid-clip, and killing the service is no longer the only
  way out of a bad card. A bare word is a control; `!so @skip` still shouts out
  a streamer called *skip*.

- **A repeat guard that outlives the card.** The same login is now refused
  while its card is queued or on screen, plus `REPEAT_GUARD_SEC` (30s) after it
  leaves, and the overlay refuses new work once it is `MAX_QUEUE_SEC` backed up.
  The overlay independently drops a login it is already showing or holding, and
  caps the queue at five.
- **Clip volume is configurable.** `CLIP_VOLUME` (0.85) and `CLIP_FADE_IN_MS`
  ride along in the card payload; the overlay ramps the clip up to that ceiling
  instead of snapping to 1.0 at a fixed 250ms. With the fade matched to
  `DUCK_FADE_MS` the clip now arrives together with the duck rather than on top
  of it; that overlap used to be the loudest moment of the card.
- **Per-source duck levels.** `DUCK_LEVELS` sets how much each OBS input keeps
  while a clip plays, falling back to `DUCK_KEEP`. One flat level dropped your
  mic along with the game, which is backwards: you talk over the clip.
- **Raids look like raids.** The payload carries `raid` and `raiders`, and the
  card has a third state next to `.live`: gold eyebrow reading "Raid · 42
  viewers", gold pulse, warmer glow on the hex. The viewer count used to be
  printed to the console and thrown away. Raids also get their own chat line
  (`CHAT_TEMPLATE_RAID`, with a `{viewers}` placeholder).
- **`RAID_MIN_VIEWERS`** (2) ignores drive-by raids, which previously earned the
  same full-length card and audio duck as a five-hundred-viewer one.
- **Card polish.** A time-remaining rail along the card's bottom edge, drawn in
  the PRISM spectrum; a staggered reveal so the card assembles (hex, clip, then
  the text) instead of arriving as one block; and a `prefers-reduced-motion`
  block for anyone opening the overlay outside OBS.
- **The no-clip card uses the streamer's offline banner.** `offline_image_url`
  was already in the `/users` response and was being discarded; inactive
  streamers got a grey play icon on exactly the shoutouts that needed the most
  help. The label now sits as a caption so the art reads.
- **A shoutout log.** `SHOUTOUT_LOG` records one JSONL line per shoutout, and
  the service reads it back at startup to restore clip rotation. Previously
  nothing was persisted, so a restart forgot what it had shown and could replay
  the same clip. Best-effort: a log that can't be written never costs a shoutout.
- `COMMAND_ALIASES` (`!shoutout`), and `!so` now accepts a pasted
  `twitch.tv/name` link as well as `@name`, because mods paste links.
- `ALLOW_SELF_SHOUTOUT` (off): `!so @yourself` no longer plays your own clip to
  your own chat.
- The console warns when more than one overlay is connected, since every one of
  them plays the clip and the audio doubles up.
- **Tests.** `tests/test_shoutout.py` (59 cases) covers the safety gates, the
  repeat guard and the clip-selection logic where the "same clip every time"
  bug lived; `scripts/test-shoutout-overlay.mjs` drives the overlay's queue in a
  stubbed DOM via a new inert `window.PRISM_SHOUTOUT` test hook.

### Changed
- **One held obs-websocket connection instead of two handshakes per shoutout.**
  `_duck_down` and `_duck_up` each opened, authenticated and closed their own
  socket, putting a round-trip in the path of something that has to feel
  instant. The connection is now held and reopened only when a request fails,
  deliberately without inspecting socket state, which moved between
  `websockets` releases.
- **The duck no longer re-discovers your OBS inputs on every clip.** It probed
  `GetInputList` plus a `GetInputVolume` per input, then read every volume
  again: roughly 2N sequential round-trips before the fade could start. The
  list is cached for `DUCK_TARGET_TTL` (60s) and dropped on reconnect.
- CI now byte-compiles `prism-shoutout/prism_shoutout/*.py` and runs both test
  suites. It previously compiled only the launcher shim and `scripts/`, so a
  syntax error in the ten modules that are the actual service passed CI.

### Fixed
- **A failed *restore* no longer leaves your mix down either.** The first pass
  fixed the failed duck-*down* path and left the mirror image: `_duck_up`
  cleared the saved levels in a `finally`, so a restore that failed erased the
  very levels it needed, and the watchdog had already been cancelled. Levels are
  now cleared on success only, the watchdog is cancelled only once they are
  actually back, and it retries.
- **The OBS socket is only ever used under `_duck_lock`.** `emergency_restore`
  ran unlocked, and `server.close()` only *schedules* the overlay shutdown, so
  at exit it could race a handler still releasing its duck on the same held
  connection, tearing the socket down mid-fade. The service now awaits
  `server.wait_closed()` first.
- **`OBS_REQ_TIMEOUT` on every OBS request.** Holding the connection open made a
  half-open socket a realistic state, where a bare `recv` hangs forever holding
  the lock, stranding the watchdog that exists to un-duck your audio.
- **The overlay no longer cuts the following card short.** A clip that errored
  during the 700ms exit window armed a hold timer that outlived its own card and
  fired partway through the next one, retiring it early and pulling an extra
  card off the queue. Covered by a regression test.
- **Screen time is no longer booked for a card nothing received.** With OBS
  closed, `broadcast` still returned and the service reserved the card's
  duration, so after a few `!so` it began refusing shoutouts because of a queue
  that did not exist. `broadcast` now reports how many overlays took the card.
- **The mid-lookup guard covers the lookup.** It was 3 seconds against a lookup
  of up to five Twitch calls, so a slow Twitch let a second trigger through and
  posted the chat line twice.
- `!so clear` releases only the guards from booked cards, not shoutouts still
  mid-lookup; a malformed payload can no longer strand the overlay with
  `busy` stuck true; repeated `!so skip` no longer postpones the exit.
- **A failed duck no longer leaves your mix down.** `_duck_down()` saves the
  original levels *before* it fades, so if the OBS socket dropped mid-fade the
  handler zeroed `active` and returned, leaving sources lowered with nothing
  scheduled to raise them, audible for the rest of the stream. It now restores
  on that path, and arms the watchdog to retry if the restore fails too.
- **A clip that fails mid-play no longer holds a dead frame.** The service sizes
  the card from the clip's duration before anyone knows the MP4 plays, so a
  signed URL that 404'd two seconds in left a still thumbnail on screen for up
  to 41 seconds. The overlay now caps what is left at `NOCLIP_HOLD_MS`.
- **A missing avatar no longer paints a broken image inside the hex.** `ava.src`
  was set to `''`, which resolves against the page URL; the hex now falls back
  to the first letter of the name, and the same fallback covers an avatar URL
  that fails to load.
- **Long display names no longer wrap mid-word.** The identity column was 330px
  in a 1080px card; roughly 55px of the available width was going unused while
  a 13-character name wrapped and shoved the rest of the column around. The
  column is now 376px and the name is measured and fitted to it.
- **The overlay no longer loads fonts from Google.** v1.5.0 vendored the fonts
  so overlays need no network; the shoutout card missed that pass and still
  blocked on a Google request as OBS loaded the source, the one moment where a
  slow response shows a flash of fallback type on stream. It now imports
  `../fonts/prism-fonts.css`, and `scripts/deploy-pages.py` copies `fonts/` into
  the hosted folder (it rewrote the path but never shipped the files).
  *The thank-you, webcam-frame and now-playing overlays still need this pass.*
- `prism_shoutout.__version__` read `1.0.0` while the repo was at 1.6.1; it now
  reads the `VERSION` file so it can't drift again.
- `service._until` and `clips._last_clips` are bounded; both grew for the life
  of the process. `_until` has a hard cap as well as expiry (a raid train holds
  hundreds of live guards), and clip memory evicts least-recently-used rather
  than first-seen, which had it forgetting your regulars first.
- `do_shoutout` is wrapped end to end. `overlay.broadcast` and `chat.post_chat`
  sat outside the try, so a failure in either killed the task silently with an
  unretrieved-exception warning and no console line.

## [1.6.1] - 2026-08-28

### Fixed
- `tools/deploy-to-pages.sh` still used the pre-restructure flat copy logic; it
  now calls `scripts/deploy-pages.py` like the .bat does.
- `scripts/refresh-followers.py` wrote to the repo root instead of
  `data/prism-followers.json`.
- Docs (`README`, shoutout and now-playing guides) updated for the new layout.
- Dropped a stale `.gitignore` entry for a deleted one-time script.

### Added
- Maintenance checks: **Launchers** (every path a `tools/*.bat` points at must
  exist; catches a future move breaking them) and **OBS scene set** (flags a
  `prism-holo` build that has drifted from source).
- CI now byte-compiles everything in `scripts/`, not just the service shim.

## [1.6.0] - 2026-08-28

### Changed
- **Restructured the repo.** Root went from 33 loose files to 2. Source is now
  `core/` (theme + config + engine), `scenes/`, `panels/`, `widgets/`, `data/`,
  `tools/` (launchers), alongside the existing `scripts/`, `fonts/`, `docs/`.
  Scenes reference shared assets as `../core/…`, so they still open correctly
  straight from disk.

### Added
- **PRISM is a switchable stream-manager scene set.** `scripts/build-obs-set.py`
  flattens and renames the source into `<OBS Assets>/overlays/prism-holo/` using
  the same scene filenames as the other sets; stream-manager's `scene_sets` is
  now config-driven (`config.json`) and lists `prism-holo`, so it can be picked
  from the dashboard and copied into `overlays/active/`.
- `scripts/deploy-pages.py` replaces the copy logic in the pages deploy so the
  hosted overlays get the same path-flattening treatment.

### Fixed
- The set builder refuses to write into the source repo, and the set folder is
  named `prism-holo` rather than `prism`: on case-insensitive Windows paths
  `overlays/prism` resolves to the `overlays/PRISM` repo, which the build's
  clear-target step would have wiped.

## [1.5.0] - 2026-08-28

### Changed
- **Self-hosted social icons.** The social pills now draw inline SVG brand
  glyphs (X, YouTube, Telegram, Steam) in `currentColor` instead of loading
  images from Google's favicon service. Set `PRISM_CONFIG.iconStyle = "favicon"`
  to restore the old images, or give a social its own `svg` path to add a brand.
- **Fonts are now vendored.** `fonts/` holds the 30 woff2 files and
  `fonts/prism-fonts.css` declares them locally, so overlays need no network
  for fonts at all. Re-run `fetch-fonts.bat` to refresh them.
- Docs and banners moved into `docs/` and `branding/`.

### Security
- The tech-difficulties overlay no longer embeds a Twitch client secret; live
  detection uses DecAPI. The secret was purged from all git history, and **it was
  public, so it must be rotated.**
- `scan-secrets.sh` now matches camelCase and kebab-case key names
  (`clientSecret`, `apiKey`, `accessToken`, …). It previously only caught
  snake_case, which is how the above secret slipped past the hook and CI.

### Added
- The integrity test fails if a configured social has no inline icon.

## [1.4.0] - 2026-08-09

### Added
- **Maintenance service**: `scripts/prism-maintenance.py` runs non-destructive
  health checks (venv/deps, `prism-secrets.json` validity, secret-not-committed,
  git status vs origin, config/scene integrity, DecAPI reachability) plus light
  cleanup (repo `__pycache__`, prune old logs), writing a timestamped report to
  `maintenance-logs/`. `install-maintenance-task.bat` registers a silent weekly
  Windows Task Scheduler job (Sundays 4:00 AM via `pythonw`);
  `prism-maintenance.bat` runs it on demand; `uninstall-maintenance-task.bat`
  removes it. Logs are gitignored.

## [1.3.0] - 2026-08-07

### Added
- **DecAPI resilience.** `prism-engine.js` caches the last good avatar, follower
  count, and latest follower in `localStorage` (per channel), paints them
  instantly on load, and falls back to them during brief DecAPI outages, so the
  overlay no longer blanks when the endpoint hiccups. Identical behavior when
  DecAPI is healthy.
- **Follower list refresh**: `scripts/refresh-followers.py` + `refresh-followers.bat`
  pull your real follower list from Twitch Helix (using the stream-manager
  token) and write `prism-followers.json`. Requires the `moderator:read:followers`
  scope (re-authorize stream-manager once if the token lacks it).
- **Offline fonts**: `scripts/fetch-fonts.py` + `fetch-fonts.bat` download the
  woff2 files into `fonts/` and rewrite `fonts/prism-fonts.css` to use them.

### Changed
- `prism-theme.css` and `prism-panels.css` now import fonts via the single
  `fonts/prism-fonts.css` aggregator (online by default; local after fetch).

## [1.2.0] - 2026-08-07

### Changed
- **Merged the shoutout service into the repo.** The modular `prism-shoutout/`
  Python package (previously only inside the gitignored `prismenv/`) is now
  versioned here and is the single source of truth. The old monolithic
  `prism_shoutout_service.py` is replaced by a thin launcher shim that imports
  the package; `prismenv/prism_shoutout_service.py` is now a shim to the same
  package. Removed the duplicate package copy from `prismenv/`.
- Launchers export `PRISM_SECRETS` (→ `prismenv/prism-secrets.json`) so the
  service finds credentials regardless of the working directory; added UTF-8
  setup to the top-level launcher for correct console rendering.

### Notes
- No behavior change intended; verified all package modules import and resolve
  credentials. Do one `!so` test before relying on it live.

## [1.1.0] - 2026-08-07

### Added
- **CI**: GitHub Actions workflow (`.github/workflows/ci.yml`) runs JS syntax
  checks, a config/scene integrity test, Python service compile, and a secret scan
  on every push and PR.
- **Secret guard**: `scripts/scan-secrets.sh` plus a `.githooks/pre-commit` hook
  block credentials (and `prism-secrets.json`) from ever being committed.
  Enable locally with `git config core.hooksPath .githooks`.
- **Deploy script**: `deploy-to-pages.bat` / `.sh` copy the canonical overlays
  into `github-pages/` so hosted copies can't drift from source.
- **`prism-secrets.example.json`** at the repo root, plus this `CHANGELOG.md` and
  a `VERSION` marker.

### Changed
- Now-playing widget resolves its Spotify client id from `?cid=` →
  `window.PRISM_CONFIG.spotifyClientId` → built-in fallback, so `prism-config.js`
  is the single documented source.

### Security
- Continues 1.0.0's fix: no credentials are hardcoded; all load via the
  `_secret()` / config loader from `prism-secrets.json` or env.

## [1.0.0] - 2026-08-07

### Added
- `prism-config.js`: single source of truth for channel, socials, follower goal,
  Spotify client id, and avatar; `prism-engine.js` renders socials from it.
- Root `.gitignore`, `README.md`, MIT `LICENSE`; first public release as
  [CarlFox98/PRISM-CORE](https://github.com/CarlFox98/PRISM-CORE).

### Changed
- Centralized scene identity; scenes load `prism-config.js` before `prism-engine.js`.
- Removed duplicate overlay copies from `prismenv/`.

### Security
- Removed hardcoded Twitch Client Secret and OBS WebSocket password from the
  shoutout service; purged from git history.

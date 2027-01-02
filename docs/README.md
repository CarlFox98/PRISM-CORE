# PRISM

[![PRISM CI](https://github.com/CarlFox98/PRISM-CORE/actions/workflows/ci.yml/badge.svg)](https://github.com/CarlFox98/PRISM-CORE/actions/workflows/ci.yml)

The overlay system for the Twitch channel
[**NeoTheFox98**](https://twitch.tv/NeoTheFox98): full-screen scenes, an in-game
layout, chat styling and widgets, all rendered at **1920×1080**, fed by live
Twitch data, and ready to drop into OBS as Browser Sources.

PRISM 2.0 ships **five switchable scene sets**. Pick one from the Stream
Manager dashboard (Overview → Overlay Scene Set):

| Set | Look | Source |
|-----|------|--------|
| **PRISM Signal** (`prism-signal`) | Sci-fi HUD: grid, scanlines, notched panels, terminal readouts. Cyan + magenta. | `themes/signal/` |
| **PRISM Soft Holo** (`prism-soft`) | Pastel iridescence, sticker cards, paw marks. Sora + Nunito. | `themes/soft/` |
| **PRISM Haunt** (`prism-haunt`) | Halloween: a moonlit wood, a fox howling at the moon, foxfire, headstones, creepy redeem sounds. Cinzel + Nunito. Seasonal, so switch to it by hand. Add `?calm` to a scene URL to drop the jump-scare bits (eyes, bats, lightning), or `?still` to freeze it. | `themes/haunt/` |
| **PRISM Kindling** (`prism-kindling`) | November: a cut-paper diorama of an autumn hillside, from golden hour (Starting Soon) to embers (Stream Ending). Birches, a low paper sun, geese, a campfire, the fox on the ridge. Luggage-tag countdown, cozy redeem sounds (wood, kalimba, a crackling fire). Fraunces + Nunito. Seasonal, so switch to it by hand. Keeps OBS's chat column (x 40-740, y 240+) and the Spotify slot clear; `?slots` outlines both, `?calm` drops the geese and sparks, `?still` freezes it. | `themes/kindling/` |
| **PRISM FoxOS** (`prism-foxos`) | January: a dark desktop in the spirit of this winter's macOS. Glass, a Dock that swells, windows that spring open, a fox-tail wallpaper in drifting sheets, and its own sounds. Inter. Seasonal, so switch to it by hand. See [FoxOS sounds and options](#foxos-sounds-and-options). | `themes/foxos/` |
| **PRISM Holo** (`prism-holo`) | The 1.x holo-glass look, unchanged. | `scenes/` |

## Repository layout

```
core/           prism-config.js, prism-engine.js, shared scene modules, holo css
chat/           the chat overlay page (renderer + base css live in core/)
themes/         2.0 sets: signal/, soft/, haunt/, kindling/, linocut/, foxos/ (scenes + theme css + chat skin)
scenes/         the 1.x holo scenes
panels/         standalone Twitch info panels
widgets/        now-playing + shoutout overlays
data/           follower list, secrets example
fonts/          vendored woff2 + aggregator
scripts/        python/node tooling and tests
tools/          .bat/.sh launchers
blender/        Kindling's fox + stinger, built by script
stingers/       OBS stinger transitions (video)
branding/       channel banners, panel headers, reward icons (see branding/README.md)
docs/           README, CHANGELOG (LICENSE is at the repo root)
.githooks/      pre-commit secret scan (see Development)
```

> The shoutout **service** (the Python half) now lives in
> [stream-manager](https://github.com/CarlFox98/stream-manager) as
> `stream_manager/shoutout.py`. This repo keeps the **overlay**
> (`widgets/prism-shoutout.html`) and its headless test
> (`scripts/test-shoutout-overlay.mjs`).

Scenes reference shared assets as `../core/…`, so they open correctly straight
from disk. The two deploy steps (`scripts/build-obs-set.py` and
`scripts/deploy-pages.py`) flatten those paths when they emit a deployed copy.

## OBS scene sets

Each PRISM set is a folder under `<assets_dir>/overlays/`, beside the
`active/` folder Stream Manager copies the chosen set into.
Build them with:

```
python scripts/build-obs-set.py                     # all three
python scripts/build-obs-set.py --set prism-signal  # just one
```

Then pick a set in the Stream Manager dashboard. It copies that folder into
`overlays/active/`, which OBS serves as `http://localhost:5000/overlays/active/<scene>.html`.
Your OBS sources never change; after switching, refresh the browser sources.

For the dashboard to offer a set, its name must be in stream-manager's
`config.json` → `"scene_sets"` (restart Stream Manager after editing it):

```json
"scene_sets": ["prism-holo", "prism-signal", "prism-soft", "prism-haunt", "prism-kindling", "prism-foxos"]
```

All three PRISM sets provide the same eight scene names: `starting-soon`,
`be-right-back`, `stream-ending`, `tech-difficulties`, `webcam-frame`,
`wallpaper`, `chat-preview`, `thank-you`. The 2.0 sets add **`gameplay`**,
which `prism-holo` doesn't have, so a `gameplay.html` source shows nothing
while holo is active.

> **Only offer a set that provides all eight.** Stream Manager's `modern/` and
> `retro/` folders are 1.x relics that `prism-holo` replaced: `modern` has four
> of the eight and `retro` still uses its original filenames
> (`starting-soon-win9x-v3.html` and friends), so choosing it 404s *every*
> browser source at once. They were listed in `scene_sets` until 2.2.2.
> `scripts/test-socials.mjs` now fails if `scene_sets` offers an incomplete
> set, so this cannot come back quietly.

No set folder is named plain `prism`: Windows paths are case-insensitive, so
`overlays/prism` would collide with the `overlays/PRISM` source repo.

### Scenes in the 2.0 sets

| Scene | What it shows | Options |
|-------|---------------|---------|
| `starting-soon` | Countdown, today's category (from Twitch), socials, follower goal | `?timer=10`, or the ⚙ button (OBS: Interact) |
| `be-right-back` | Paused state, current category, latest follower | |
| `stream-ending` | Follower total, newest follower, socials | |
| `tech-difficulties` | Status tiles (OBS link, desktop audio), stream status. Shows "We're back" and switches OBS to *Starting Soon* once the channel is live again | `window.PRISM_TECHCHECK` in the page to change port/password/scene |
| `webcam-frame` | Frame that follows the browser source's size (size the source to the camera) | `?demo` |
| `wallpaper` | Idle background: Stream Manager wins and quotes, reacts to events | |
| `gameplay` | Frame layer over the game: webcam window (560×315 at 40,725), latest follower, goal, slots for now-playing + shoutout | `?demo` shows the slots |
| `thank-you` | Thank-a-follower card | Space / `?auto` / `?hidebar` / `?demo` |
| `chat-preview` | Preview of the set's chat CSS | |

Chat is a PRISM overlay of its own (see **[Chat](#chat)** below), and
`chat-preview` previews exactly that: the real `.pc-*` markup under
`prism-chat-base.css` and the set's `chat-theme.css`. Until 2.2.2 it previewed
the retired third-party stopgap instead and told you to paste that sheet into
someone else's widget, two releases after PRISM took chat over.

The shoutout card and the now-playing widget are separate sources (Stream
Manager and GitHub Pages), but they still follow the set: each set ships
`shoutout-theme.css` and `nowplaying-theme.css`, which both widgets load from
`/overlays/active/` and re-read every minute. The holo set's copies are empty,
so the widgets show their built-in look there. After changing the now-playing
widget, run `tools\deploy-to-pages.bat` and push the `streaming` repo.

### Kindling's Blender assets

Two things in Kindling are rendered in Blender rather than drawn in CSS. Both are
built from scratch by a script, so there is nothing to open first and they can be
re-rendered after any tweak:

- **The paper fox** (`blender/kindling_fox.py`): a model built from card stock
  (each cut piece has thickness, the pieces are layered so they shadow each
  other, the ears are folded) and animated stop-motion at 8 fps: tail swishes,
  a blink, an ear flick, breathing. Three lightings, picked by the scene's sky:
  golden-hour sun (`fox-sit.webp`), a campfire at night (`fox-sit-night.webp`,
  wallpaper at night) and curled up by the embers (`fox-sleep.webp`, Stream
  Ending). `scripts/kindling-sprites.py` packs the frames into those sprite
  sheets, which `kindling-scene.js` steps through with transform-only CSS. If a
  sheet ever fails to load, the flat SVG fox stands in.
- **The stinger** (`blender/kindling_stinger.py`): three sheets of hand-cut card
  slide in, hold with a cut-paper maple leaf, and peel away front first, with a
  flurry of paper leaves on their edges and real shadows on the scene below. The
  sound is synthesized paper (`scripts/kindling-stinger-audio.py`), and
  `scripts/kindling-stinger.sh` encodes both into `stingers/kindling.webm`.

```
blender --background --factory-startup --python blender/kindling_fox.py -- all
python scripts/kindling-sprites.py
blender --background --factory-startup --python blender/kindling_stinger.py
python scripts/kindling-stinger-audio.py && bash scripts/kindling-stinger.sh
```

Blender lives at `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`
on the streaming PC; Cycles renders on the RX 7900 XTX through HIP. The fox
takes about a minute and a half for all three lightings, the stinger about half
an hour (motion blur on 170 pieces of paper). The `.blend` files are saved
beside the scripts for hand-tweaking; `blender/out/` (the raw frames) is not
committed.

**Adding the stinger in OBS:** Scene Transitions → **+** → **Stinger**, Video
File `stingers\kindling.webm`, Transition Point Type **Time**, Transition Point
**600 ms**, and Audio Monitoring as you like (the sound is quiet paper, about
-20 LUFS). It is a transition, not a scene set: it does not change with the
dashboard's set switch, so pick it (or another) in OBS's transition list.

### FoxOS sounds and options

Scene sounds play from the scene itself. To put them on stream, tick **Control
audio via OBS** in the properties of the Starting Soon, Be Right Back, Stream
Ending and Technical Difficulties sources (and the chat source, for its
message pop). Each then has its own fader in the mixer. To hear them yourself,
set them to **Monitor and Output** in Advanced Audio Properties.

| On a scene's URL | Does |
| --- | --- |
| `?mute`, `?vol=0..100` | silence, or loudness (otherwise `sfxVolume` in `prism-config.js`) |
| `?noboot` | skips Starting Soon's start-up screen |
| `?wait=ms` | how long the entrance is held back, 1500 by default. OBS loads the next scene as the stinger starts, so without it the windows would open behind the stinger. Use `?wait=0` with a cut or a fade |
| `?still` | everything in its finished state, no motion, no sound |

The chat source takes `?mute` and `?vol=` too. The stinger is
`stingers/foxos.webm`, transition point **1420 ms**.

Everything in the set is made by a script: `foxos-wallpaper.py` (wallpaper),
`foxos-sounds.py` (sounds) and `foxos-stinger.mjs` (stinger), all in `scripts/`.

## Chat

PRISM renders chat itself. It reads Stream Manager's chat feed rather than
styling somebody else's widget, so message lifecycle, mentions, moderation and
`/me` are ours to control, and chat follows the active set like every other
surface. Requires **stream-manager v0.11.1 or newer**.

| File | Role |
| --- | --- |
| `chat/prism-chat.html` | the page OBS loads |
| `core/prism-chat.js` | the renderer: no framework, no build step, no dependency |
| `core/prism-chat-base.css` | structure and sizing; readable with no theme at all |
| `themes/<set>/chat-theme.css` | the skin, re-read every 60s so a set switch restyles chat live |
| `widgets/theme-holo-chat.css` | holo's skin, built to `chat-theme.css` by the set build |

Deploy it into Stream Manager's `static/` folder, which serves it:

```
python scripts/deploy-chat.py
```

Then point one OBS Browser Source at a URL that never changes and is not tied
to a set:

```
http://localhost:5000/static/chat/chat.html
```

Placement is the OBS transform, per scene; the page fills whatever box the
source is given. Only orientation and behaviour come from the URL:

| Option | Default | Effect |
| --- | --- | --- |
| `?anchor=` | `bottom` | which edge messages grow from (`bottom` or `top`) |
| `?align=` | `left` | which side the cards sit on (`left` or `right`) |
| `?max=` | `6` | messages on screen |
| `?ageout=` | `0` | seconds before a message expires; `0` never expires |
| `?backfill=` | `25` | messages restored on load |

What it renders: themed messages with badges, Twitch emotes, mentions
(highlighted when they're you), replies, cheers, first-time chatters, and `/me`
in italics. A message a mod deletes leaves the screen, and the delete survives
an OBS source refresh. If Stream Manager restarts, chat notices and resyncs on
its own rather than going silent.

Because it is served from `localhost`, chat is blank when Stream Manager is not
running, unlike a cloud-hosted widget. Keep the old chat source in OBS, hidden,
as the rollback.

## Design system

Identity and live data are shared by every set; each set's look lives in its
own theme css (`themes/signal/signal.css`, `themes/soft/soft.css`, or
`core/prism-theme.css` for holo). The 2.0 sets follow two rules: nothing on
stream below 22px (labels) or 24px (content), and one thing moves continuously
per scene.

| File | Role |
|------|------|
| `prism-config.js` | **Single source of truth**: channel name, socials, follower goal (`goal` + `goalStep`), Spotify client id, avatar fallback. Change identity here and every scene in every set follows. |
| `prism-theme.css` | Shared look for the full-screen scenes (palette `--c1`…`--c5`, backdrop, motes, holo components). |
| `prism-engine.js` | Particle motes + live Twitch data via DecAPI (no secrets), and renders socials from config. Degrades gracefully offline; respects `prefers-reduced-motion`. |
| `prism-panels.css` | Shared look for the standalone Twitch info panels. |

Live-data hooks: add `class="js-avatar"`, `js-followcount`, `js-goal-fill`,
`js-goal-now`, `js-goal-target`, `js-goal-left`, `js-goal-segments`,
`js-latest`, `js-game`, `js-title` or `js-name` to any element and the engine
fills it. Socials render into any `<div class="socials" data-prism-socials></div>`
(`data-prism-socials="named"` adds each network's name).

**Goal stepping:** with `goalStep: 25`, once the follower goal is reached the
next multiple of 25 is shown, so the bar never sits pinned at 100%.

Shared scene modules in `core/` (used by the 2.0 sets): `prism-countdown.js`,
`prism-techcheck.js`, `prism-thankyou.js`, `prism-wallpaper.js`,
`prism-chat-demo.js`. Each documents its markup hooks at the top.

## Holo scenes (1.x): `scenes/` (load `../core/prism-theme.css` + `prism-config.js` + `prism-engine.js`)

- `prism-starting-soon.html`: countdown (configurable via `?timer=` or the gear)
- `prism-be-right-back.html`
- `prism-stream-ending.html`
- `prism-tech-difficulties.html`
- `prism-wallpaper.html`
- `prism-webcam-frame.html`
- `prism-chat-preview.html`: previews the real chat overlay: `../core/prism-chat-base.css` plus holo's skin
- `prism-thank-you.html`: random-follower shout (reads `../data/prism-followers.json`)

## Info panels: `panels/` (standalone, load `../core/prism-panels.css`)

`prism-about.html` · `prism-rules.html` · `prism-schedule.html` ·
`prism-setup.html` · `prism-faq.html`

These long-form panels are not what is on the channel now. The live About
panels are eight 320x100 header images (Socials, Discord, About Me, My
Schedule, Rules, My Setup, Support Me, Special Thanks) with the text in
each panel's description. The pictures are in `branding/2.2/panels/`; the
text is managed on Twitch.
The old PNG exports (`twitch-panels/`) were removed in a December 2026
tidy-up; they are still in git history.

## Widgets: `widgets/`

- **`prism-nowplaying.html`**: standalone Spotify now-playing card. Self-hosted
  OAuth; see `PRISM-NOWPLAYING-README.md`. Its Spotify client id must match
  `spotifyClientId` in `prism-config.js`.
- **`prism-shoutout.html`**: a mod types `!so @user` in chat and a PRISM card
  slides in with the streamer's avatar, last category, and an autoplaying recent
  clip. Gold "Raid · N viewers" variant for raids; falls back to the streamer's
  offline banner when there's no clip. This copy is the WebSocket build
  (`ws://127.0.0.1:8777`), kept as the reference; OBS loads Stream Manager's
  copy instead; see [Shoutout service](#shoutout-service) below and
  `PRISM-SHOUTOUT-README.md`. Test it headlessly with
  `node scripts/test-shoutout-overlay.mjs`, or open it with `?demo`.

## Shoutout service

The Python service that watches chat, resolves clips and drives the card was
**merged into [stream-manager](https://github.com/CarlFox98/stream-manager)**
(Sept 2026) and now ships as `stream_manager/shoutout.py`, started with the rest
of Stream Manager. Its credentials, config and log live there too
(`data/shoutout-log.jsonl`).

What stays in this repo is the presentation half:

| Here | There |
|------|-------|
| `widgets/prism-shoutout.html` (the card) | chat reader, `!so` and mod controls |
| `scripts/test-shoutout-overlay.mjs` (32 headless checks) | Twitch lookups, clip selection, chat commands |

**There are two cards, not one, and OBS loads the other one.** Stream Manager
ships its own copy at `static/interactive/shoutout.html`, served over HTTP and
fed by a long-poll on `/api/effects/shoutout`; that is what the OBS scenes
actually load. The card here is the WebSocket build (`ws://127.0.0.1:8777`),
which nothing currently serves. It is kept as the reference implementation and
as the thing the harness is written against.

So a change to the card has to be made **in both files**, and the harness is
transport-agnostic so it can prove it:

```bash
node scripts/test-shoutout-overlay.mjs            # this repo's copy
node scripts/test-shoutout-overlay.mjs "<stream-manager>/static/interactive/shoutout.html"
```

Both must pass the same 32 checks. Audio ducking is **not** implemented on
either side. Stream Manager dropped it deliberately; see the note above
`set_clip_playing()` there before reaching for it again.

## Hosting

Overlays that must autoplay clips or complete Spotify OAuth (shoutout,
now-playing, thank-you) are served over HTTPS from GitHub Pages via the separate
[`CarlFox98/streaming`](https://github.com/CarlFox98/streaming) repo (the local
`github-pages/` working copy is gitignored here). All other scenes and panels run
fine as local `file://` Browser Sources.

## Retheming

2.0 sets: edit the `:root` tokens at the top of `themes/signal/signal.css` or
`themes/soft/soft.css`, then rebuild the sets. Holo: edit the palette variables
`--c1`…`--c5` at the top of `prism-theme.css` and `prism-panels.css`. Edit `prism-config.js` to
change identity (channel, socials, goal).

## Development

Clone, then enable the guards once:

```
git config core.hooksPath .githooks     # blocks secrets from being committed
```

Checks (also run in CI on every push via `.github/workflows/ci.yml`):

```
node scripts/test-socials.mjs      # config, scene load order, every 2.0 set's files, chat guards
bash scripts/scan-secrets.sh       # credential scan
node --check core/prism-config.js core/prism-engine.js core/prism-chat.js
```

The chat overlay also has behaviour tests that drive the real renderer in a real
browser against a scriptable fake Stream Manager. They need playwright, and skip
cleanly without it, so they are optional:

```
npm install                        # playwright, the only dev dependency
npx playwright install chromium
npm test                           # both suites: config integrity + 33 chat checks
npm run test:kindling              # renders every Kindling scene (see below)
```

`test-kindling.mjs` builds the Kindling set and renders each scene: no errors or
missing files, nothing animating inside an element with a CSS filter (that
re-runs the filter every frame), nothing left invisible when frozen with
`?still`, content kept out of OBS's chat column and Spotify slot even with a
very long follower name, and the wallpaper's sky change replacing its scenery
rather than stacking a second copy.

`test-socials.mjs` greps the chat sources for guards that each cover a defect
that actually shipped; `test-chat-overlay.mjs` checks those guards still *work*.
Treat the greps as a tripwire, not as coverage.

To update the **hosted** overlays (now-playing, shoutout, thank-you), edit the
source files here, run `tools\deploy-to-pages.bat` to copy them into `github-pages/`,
then push that separate `streaming` repo. This keeps the hosted copies from
drifting from source.

Helper scripts (run on your machine):

- `tools\refresh-followers.bat`: pull your real follower list from Twitch into
  `prism-followers.json` (needs the `moderator:read:followers` scope).
- `tools\fetch-fonts.bat`: download the fonts into `fonts/` for fully offline overlays.

The engine also caches last-good avatar / follower count / latest follower in
`localStorage`, so brief DecAPI outages don't blank the overlay.

Versioning follows [SemVer](https://semver.org); see [CHANGELOG.md](CHANGELOG.md).

The shoutout **service** lives in stream-manager (see
[Shoutout service](#shoutout-service)); only the overlay is versioned here. Run
`node scripts/test-shoutout-overlay.mjs` after touching
`widgets/prism-shoutout.html`; it drives the card through a stubbed DOM on a
controlled clock and covers the queue rules and every way a clip can die. Pass a
path to run it against Stream Manager's copy of the card, which is the one OBS
loads; both are expected to pass.

## Maintenance service

A weekly health check + cleanup you can set and forget:

```
tools\install-maintenance-task.bat     # register the silent weekly Windows task (Sun 4 AM)
tools\prism-maintenance.bat            # run it now, in a window, to see the report
tools\uninstall-maintenance-task.bat   # remove the scheduled task
```

It checks Python, that no secret file is tracked by git, whether the repo is
behind `origin`, the config/scene integrity test, the 32 shoutout overlay
checks, that VERSION matches the changelog, the local fonts, whether the hosted
overlays and every built scene set match their source, the launchers, and
DecAPI reachability. Then it clears stray `__pycache__` and prunes old logs. Every
run writes a timestamped report to `maintenance-logs/` (gitignored). It's
read-only apart from that housekeeping: it never pulls, pushes, or edits code.

## License

Released under the [MIT License](../LICENSE) © 2026 NeoTheFox98 (CarlFox98). Fork
it, swap your identity in `prism-config.js`, and make it yours. The character art
in `branding/` belongs to its artists and is not included; see
[branding/README.md](../branding/README.md).

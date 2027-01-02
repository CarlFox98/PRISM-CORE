# PRISM 2.0 Twitch brand — source

Source for the four images in `branding/2.0/` (made 2026-10-09).

| File | Size | Twitch field |
|---|---|---|
| soft-banner.html → `..._soft_profile_banner.png` | 1200×480 | Profile Banner |
| soft-offline.html → `..._soft_offline_banner.png` | 1920×1080 | Video Player Banner |
| signal-banner.html → `..._signal_profile_banner.png` | 1200×480 | Profile Banner |
| signal-offline.html → `..._signal_offline_banner.png` | 1920×1080 | Video Player Banner |

Accent colour: Soft `#C8B6FF` (darker fallback `#9B7BFF`), Signal `#5CF2E3` (fallback `#1FBFB0`).

- Tokens and fonts match `themes/soft/soft.css` and `themes/signal/signal.css`; fonts load from `../../../fonts/prism-fonts.css`.
- `avatar.png` is the PFP (art by Yushy_Norev), 300×300. Swap in a larger copy for sharper offline banners.
- Edit an .html file, then run `python render.py`.

## Animated video player banner
`soft-offline-anim.html` → `NeoTheFox98_PRISM-soft_offline_banner_animated.gif` (1920×1080, 6 s seamless loop, 30 fps, ~5.2 MB).
Run `python render_gif.py` (needs ffmpeg; gifsicle optional). Moving: ring rotation, floating z's, "98" shimmer, sticker/chip bob, paw pulse.
Keep the background blobs still — animating them pushes the GIF past Twitch's 10 MB limit (tested: 24 MB).

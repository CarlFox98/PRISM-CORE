# PRISM 2.2 Soft Holo channel banners (Blender)

Made 2026-11-10. Live on Twitch: profile banner + video player (offline) banner.
- `../NeoTheFox98_PRISM-soft_profile_banner_3d.png` — 1200×480
- `../NeoTheFox98_PRISM-soft_offline_banner_3d.png` — 1920×1080

## How it's built
1. `prism-soft-brand.blend` → scene **Banner**: layout collections `layout_profile` and `layout_offline` (collection instances of the panel icons + `deco_*` paws/sparkles/hearts/stars, and 3D "z"s in Sora ExtraBold).
   Camera 85 mm, focus 20 m, f/0.45 for the depth of field. Render each layout alone with a transparent film:
   profile at 2400×960, offline at 1920×1080, 1024 samples → `../renders/profile_3d.png`, `../renders/offline_3d.png`.
   The PFP uses a matte, emission-driven material so Yushy_Norev's art keeps its true colours.
2. `python compose_banners.py` lays the text (Sora/Nunito from PRISM/fonts) over those renders and writes the PNGs one folder up.

Text, handles and the "9 PM ET" wording live in `compose_banners.py`. YouTube is @NeoTheFox98 (no hyphen). Keep the "art by Yushy_Norev" credit under the PFP.

## Animated video player banner (GIF)
`../NeoTheFox98_PRISM-soft_offline_banner_3d_animated.gif` — 1920×1080, 200 frames at 50 fps (4 s seamless loop), ~5.9 MB (Twitch limit 10 MB).
1. Frames: `prism-soft-brand-anim.blend`, scene **Banner** (motion is driven by drivers on `frame`; no keyframes).
   Fast settings: Persistent Data, 160 samples + GPU OIDN denoise, 4 bounces → ~1.2 s/frame on the 7900 XTX.
   Headless: `blender.exe -b -y prism-soft-brand-anim.blend -S Banner -P render_anim_frames.py` → `../renders/anim/f_####.png`.
2. GIF: `python build_anim_gif.py <frames dir> <out.gif> 3` (needs ffmpeg, imagequant, scipy; gifsicle optional).
   It composites `anim_layers/layer_bg.png` + frame + `anim_layers/layer_text.png`, locks pixels that only flicker from render noise,
   builds a libimagequant palette and dithers with bayer_scale 3 (smooth gradients, no shimmer in still areas).

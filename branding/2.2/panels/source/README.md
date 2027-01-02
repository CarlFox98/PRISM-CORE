# PRISM 2.2 Soft Holo Twitch panels

Eight About-page panel headers, made 2026-11-10.
- `../NeoTheFox98_PRISM-soft_panel_<name>.png` — 640×200 (2× Twitch's 320-wide panel; Twitch scales it down sharply). PNG, ~120–150 KB each.
- Panels: about, schedule, rules, setup, support, thanks, discord, socials.

## 3D icons (Blender)
- `prism-soft-panel-icons.blend` — all eight icons, one collection each (`icon_<name>`); the PFP texture is packed in.
  Candy-gloss pastel material with a thin-film sheen, pastel studio lights, transparent film. Cycles on the RX 7900 XTX, 900 px, 512 samples (~3 s per icon).
- Raw renders: `../renders/<name>.png`. Trimmed copies used by the panels: `icons_trim/`.

## Rebuild the panels
Edit titles/labels in `PANELS` at the top of `build_panels.py`, then `python build_panels.py` (needs playwright + chromium).
If you re-render an icon in Blender, re-trim it into `icons_trim/` (crop to the alpha outline + ~18 px padding).
The About panel carries the "pfp art by Yushy_Norev" credit — keep it wherever the PFP is used.

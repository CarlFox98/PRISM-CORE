/* ============================================================
   PRISM shared config  (single source of truth)
   Change your identity ONCE here and every scene follows.
   Load this BEFORE prism-engine.js in each scene:
       <script src="prism-config.js"></script>
       <script src="prism-engine.js"></script>

   What lives here:
     channel:         Twitch login name (drives all live data)
     displayName:     how your name is shown / avatar alt text
     goal:            default follower-goal target (a scene may
                      still override with data-goal on <body>)
     goalStep:        once the goal is reached, show the next multiple
                      of this instead (0 = off, bar stays full)
     sfxVolume:       0-100, how loud a set's own sounds are (FoxOS has
                      them; ?vol= or ?mute on a scene's URL wins)
     avatarFallback:  avatar shown before live data loads
     spotifyClientId: reference for the now-playing widget
                      (must match the id inside prism-nowplaying.html)
     socials:         the pills rendered into any element marked
                      <div class="socials" data-prism-socials></div>
   ============================================================ */
window.PRISM_CONFIG = {
  channel: "NeoTheFox98",
  displayName: "NeoTheFox98",
  goal: 100,
  goalStep: 25,
  sfxVolume: 60,
  avatarFallback: "https://static-cdn.jtvnw.net/jtv_user_pictures/f8059656-f846-4bfa-9cd5-e70afba5692e-profile_image-600x600.png",
  spotifyClientId: "a8793e9128944860af2dbe769651d44c",
  // "svg" = inline brand icons, no network (default). "favicon" = the old
  // Google favicon images. Add a custom brand by giving a social its own
  // `svg: "<path d>"` below.
  iconStyle: "svg",
  socials: [
    { icon: "x.com",              name: "X",        alt: "X",     label: "@NeoTheFox98",  url: "https://x.com/NeoTheFox98" },
    { icon: "youtube.com",        name: "YouTube",  alt: "YT",    label: "@NeoTheFox98",  url: "https://www.youtube.com/@NeoTheFox98" },
    { icon: "telegram.org",       name: "Telegram", alt: "TG",    label: "@NeoTheFox98",  url: "https://t.me/NeoTheFox98" },
    { icon: "steamcommunity.com", name: "Steam",    alt: "Steam", label: "/NeoTheFox98",  url: "https://steamcommunity.com/id/NeoTheFox98" },
    { icon: "discord.com",        name: "Discord",  alt: "DC",    label: "discord.gg/y4884x4U7D", url: "https://discord.gg/y4884x4U7D" }
  ]
};

# ============================================================
#  PRISM -> snapshot the branding that is LIVE right now
#  Pulls the current avatar, banner, offline screen and panel
#  images straight off Twitch and YouTube into
#     branding\_live-snapshot-<date>\
#  Read-only against both services: it downloads, never uploads
#  or changes anything on either channel.
#
#  URLs were resolved on 2026-11-04 from the public Twitch GQL
#  user record and YouTube's ytInitialData. If the channel art is
#  replaced later the UUIDs change and this needs re-resolving.
# ============================================================

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$stamp = Get-Date -Format 'yyyy-MM-dd'
$out = Join-Path $root "branding\_live-snapshot-$stamp"

$ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'

$items = @(
  @{ d='twitch'; n='profile_image-600x600.png';          u='https://static-cdn.jtvnw.net/jtv_user_pictures/f8059656-f846-4bfa-9cd5-e70afba5692e-profile_image-600x600.png' }
  @{ d='twitch'; n='profile_banner-480.png';             u='https://static-cdn.jtvnw.net/jtv_user_pictures/4794555e-7c45-4e5a-ae0c-4d691cf5ca76-profile_banner-480.png' }
  @{ d='twitch'; n='channel_offline_image-1920x1080.png'; u='https://static-cdn.jtvnw.net/jtv_user_pictures/928f3f4d-461a-4f22-87e1-30251c9f1ea4-channel_offline_image-1920x1080.png' }

  @{ d='twitch\panels'; n='panel-1-d102bad7.png'; u='https://panels.twitch.tv/panel-150276432-image-d102bad7-b262-4394-9f63-f16d068f2573' }
  @{ d='twitch\panels'; n='panel-2-954b4f70.png'; u='https://panels.twitch.tv/panel-150276432-image-954b4f70-bd94-40fd-9f99-f32980cb92eb' }
  @{ d='twitch\panels'; n='panel-3-7881e62b.png'; u='https://panels.twitch.tv/panel-150276432-image-7881e62b-2796-46b5-8737-24bf04269a14' }
  @{ d='twitch\panels'; n='panel-4-12699eec.png'; u='https://panels.twitch.tv/panel-150276432-image-12699eec-8fb0-490c-ac00-ec49c3b784b3' }
  @{ d='twitch\panels'; n='panel-5-2692635b.png'; u='https://panels.twitch.tv/panel-150276432-image-2692635b-2d61-4c31-8db6-f369ee009289' }
  @{ d='twitch\panels'; n='panel-6-855a3098.png'; u='https://panels.twitch.tv/panel-150276432-image-855a3098-b4f5-4b5a-ac4e-91f90381c0d3' }

  @{ d='youtube'; n='avatar-900.jpg';          u='https://yt3.googleusercontent.com/m94W01hUAf5n329jtog4AijHgF8Fel9QyL-t_fieDEyFuRlceBuxm-f2F5B_VVic8AzrYAjj=s900-c-k-c0x00ffffff-no-rj' }
  @{ d='youtube'; n='banner-original.png';     u='https://yt3.googleusercontent.com/9iP_zQACuM17Xi3zA0KllGfKUPpCbKfCEr-IIO7kmo3DwGQjqVWhcyT7ocsYu9zWUDMIN0b6=s0' }
  @{ d='youtube'; n='banner-2560-cropped.png'; u='https://yt3.googleusercontent.com/9iP_zQACuM17Xi3zA0KllGfKUPpCbKfCEr-IIO7kmo3DwGQjqVWhcyT7ocsYu9zWUDMIN0b6=w2560-fcrop64=1,00005a57ffffa5a8-k-c0xffffffff-no-nd-rj' }
)

Write-Host "PRISM - live branding snapshot"
Write-Host "  into $out"
Write-Host ""

$ok = 0; $bad = 0
foreach ($i in $items) {
  $dir = Join-Path $out $i.d
  if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
  $path = Join-Path $dir $i.n
  try {
    Invoke-WebRequest -Uri $i.u -OutFile $path -UserAgent $ua -TimeoutSec 45
    $kb = [math]::Round((Get-Item $path).Length / 1KB)
    Write-Host ("  OK    {0,-40} {1,6} KB" -f $i.n, $kb)
    $ok++
  } catch {
    Write-Host ("  FAIL  {0,-40} {1}" -f $i.n, $_.Exception.Message) -ForegroundColor Red
    if (Test-Path $path) { Remove-Item $path -Force }
    $bad++
  }
}

Write-Host ""
Write-Host "$ok downloaded, $bad failed."
Write-Host "Snapshot folder: $out"

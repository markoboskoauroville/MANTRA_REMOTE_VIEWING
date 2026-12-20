# Speed report, 20.12.2026 (Marko: "there is a great lag ... I am on local network ... make remote protocols light and fast")

## 1. Measured (from the Mac, 20.12.2026 ~08:15)

| What | Number |
|---|---|
| The Mac's network | 10.209.204.137 on Wi-Fi, gateway 10.209.204.246 = **the Nothing phone's hotspot** (its port 8790 answers there) |
| Tailscale Mac ↔ phone | **RELAYED via DERP "waw" (Warsaw)**, 114-163 ms a ping, "direct connection not established" |
| Hotspot Mac ↔ phone | ping 3-59 ms, average 26 ms (2.4 GHz) |
| Which one the app used | Tailscale: it finds the Mac by Bonjour first (silent on a phone's own hotspot), then 100.79.251.19; the Dock Switcher link also took 100.79.251.19 first |

So every frame and every click went phone → Warsaw → Mac and back, on a relay that also limits bandwidth. That alone explains most of the lag.

Not measured yet (need his phone, or a Mac Screen Sharing login I do not have): click-to-picture ms, fps in a scroll, bytes/s,
the encoding Apple's server picks for us, phone CPU. The app already shows bytes, kbit/s, ms and FPS in its top line;
his screenshot of that line before and after v79 gives the first before/after numbers.

## 2. Quick wins

| Win | State |
|---|---|
| Direct path | **v79**: the phone sweeps its own hotspot / Wi-Fi /24 for port 5900 (300 ms connects, 64 at once), the Mac found there is used before Tailscale; Dock Switcher's link too |
| TCP_NODELAY | already on (Rfb.kt) |
| Fewer bits a pixel | already there: COL key, 16-bit 5-6-5 (Apple's server takes only 32 and 16 bit) |
| Only the viewed monitor | already: requests ask only the chosen monitor's rectangle |
| Decode off the UI thread | already: the RFB reader is its own thread |
| Paced requests, coalesced pointer moves, dirty rectangles | to check with numbers after v79 |
| Smaller framebuffer | Apple's server does not scale for RFB clients: the picture is full Retina size; only the monitor rectangle and 16-bit help |

## 3. Engines (no rewrite before the strategy tab's yes)

`repotool find` knew none of these (nothing indexed). From the projects' own documentation as I know it:

| Engine | What it is | Licence | Fits us? |
|---|---|---|---|
| libvncclient (LibVNCServer) | C client, 20+ years, Tight/ZRLE/ZYWRLE/Hextile | GPL-2.0 | Only helps with a server that speaks Tight; **Apple's server does not**, so with Apple's server it decodes the same ZRLE we decode now |
| TigerVNC | fast Tight/ZRLE viewer and Linux server | GPL-2.0 | No macOS server; same Apple-server limit |
| Sunshine (Mac host) + Moonlight (Android) | H.264/HEVC hardware video at 60 fps, mouse and keys, built for low latency | both GPL-3.0 | Biggest change: video, not tiles. Can be tried **with no code**: install Sunshine on the Mac and Moonlight on the phone, measure. Putting their code inside our public build repo would bind it to GPL-3.0 |

Recommendation: 1) v79 first (the relay was the big cost); his thumb with the top line's ms/FPS before and after.
2) If it still lags on the hotspot: try Sunshine + Moonlight as they are (two installs, after his yes), measure click-to-picture
side by side with ours. 3) Only if that wins clearly: decide between using Moonlight as is (zero code) or an H.264 path in our app.

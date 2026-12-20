# LESSONS: Mantra Remote

- **Apple Screen Sharing accepts only 32 bpp and 16 bpp 5-6-5.** Any 8-bit format or another 16-bit layout closes the link
  (EOFException). Fewer colour steps inside 32 bpp work and save the data.
- **Type 2 (VNC password) sees the lock screen; type 30 (ARD, Diffie-Hellman + AES-128-ECB of user/password) sees the
  real desktop.** Measure sizes in the app, logged in, never with the VNC password.
- **The framebuffer is in pixels** (5584x1964: BenQ 2560x1440 at 0,0; MacBook 3024x1964 at 2560,0).
- **Compose gesture loops must read geometry through functions**, or they keep the values of their first composition.
- **Read the frame tick in composition**, or a new bitmap after a redial stays black.
- **A background app's process is frozen** and the Mac drops the link; a foreground service (specialUse) keeps it.
  Activity onStop/onStart set the background FPS directly; LaunchedEffects do not run while the window is stopped.
- **The keys were never slow; the picture was.** At 1 FPS the answer showed a frame later. A short burst of fast
  pictures after every input fixes the feel at no real cost.
- **One shortcut for many apps beats guessing the front app:** ⌘⇧] is the next tab in Chrome, iTerm, Safari, Finder.
- **A one-shot modifier never reaches the Mac alone**, so ⌃⌃ could not work; ⌃ now also sends a real press.
- **⌘Tab through VNC works** (Hammerspoon eventtap saw cmd-down, tab, cmd-up; the front app changed), but Apple draws
  its switcher only on the main screen.
- **Nothing OS takes three fingers** for its screenshot (secure setting nothing_three_finger_screenshot); Marko switched
  it off 25.10.2026.
- **Don't drive the phone while Marko holds it**: an adb tap lands in whatever app he has open.
- **(26.10.2026) ⌃` never arrives through Screen Sharing on US International-PC**: ` is a dead key there. Shortcuts sent
  over VNC must avoid dead-key characters; the double ⌃ (two clean taps, a pause between) works.
- **Switching Tailscale on breaks every open socket**: switch it on, wait for the VPN network, then dial.
- **Tailscale for Android takes CONNECT_VPN / DISCONNECT_VPN broadcasts** to `.IPNReceiver`; the calling app needs
  `<queries>` for `com.tailscale.ipn`. `adb shell am broadcast -n com.tailscale.ipn/.IPNReceiver -a …` tests it.
- **Wi-Fi debugging on the Nothing**: `adb mdns services` lists it (`adb-0005534BC000140-…`, 192.168.1.102), `adb
  connect` that address; it stays on the Wi-Fi when Tailscale goes off. A Back too many lands in his open app (it
  happened: Fiverr's label sheet opened, closed again with Back, nothing chosen).
- **The Dock Switcher's square once stayed open** through ⌃⌃ and ESC from the phone, while his clock app (Timer
  Stopwatch Clock, a floating full-screen window) was in front; the `community.auroville.dockswitcher.close`
  notification closed it, and after that DOCK opened and closed it every time. Cause not found.
- **Testing keys sent to the Mac while iTerm is in front**: ESC would interrupt the Claude session and ⌘⇧] switch its
  tab. A Quartz event tap with kCGEventTapOptionDefault that logs and returns None for those keycodes (53, 30) proves
  arrival without effect (allowed for python3 on 26.10.2026).
- **His phone's keyboard is a dictation keyboard that records as soon as it opens** (timer and red dot). A test of ⌨
  records him; close it with ⌨ again at once, never touch its own buttons. The rows move up while it is open: find
  a key's place again from a screenshot before the next tap.
- **Never tap the phone by remembered coordinates while the picture may still be loading**: the rows moved, my taps hit
  ⌨ and the colours, his dictation keyboard heard him and the app typed his words ("two more requests, please") into
  iTerm on the Mac. Screenshot right before every tap; stop tapping while he holds the phone.
- **The first full picture of MON 2 (3024x1964) takes about 8 s at home**; until then the picture is black.
- **The 1x1 picture probe is no proof of landing**: Apple's server answered it late or not at all while the key had
  landed (Marko saw "NOT LANDED YET" with the key done). The Mac's own count of key events (Dock Switcher /keys) is.
- **Android blocks plain http by default** (targetSdk 35); runCatching hid the error. Log every failure of a network call.

- **(2.11.2026) TigerVNC sends ExtendedDesktopSize only to a client that lists -308**, and then never the plain -223;
  the reply to SetDesktopSize is a -308 rectangle with status in y (0 = done). The VM is shared with the Mac viewer, so a
  phone that resizes it must give the old size back on leaving.
- **(2.11.2026) Typing a secret with `adb shell input text` lands in whichever field has focus**: the list scrolled
  under the tap and it went into another field. Check `focused="true"` in a uiautomator dump before typing.
- **(2.11.2026) A Pixel on USB with no ADB interface** (USB tree shows it, `adb devices` empty) is not reachable; it
  needs USB debugging (or a USB mode with ADB) chosen on the phone.
- **(1.11.2026) Releasing a Twilio number throws away the paid rest of its month** (no refund, no way back). Keep a
  number until just before its next charge, and ask Marko before releasing. See `docs/TWILIO.md`.

## 5.11.2026: the Pixel 7 stayed on v25
v26 and v27 are signed by the GitHub build with the saved key; the Pixel's v25 had been signed by another key, so
`adb install -r` refused (INSTALL_FAILED_UPDATE_INCOMPATIBLE) and the Pixel kept the old buttons and no VM password.
Uninstalled once, v27 installed; from now on every release installs over the last. Second cause of "cannot connect":
the VM's Xvnc blacklists an address after 5 failed logins (TigerVNC BlacklistThreshold 5, timeout 10 s doubling, every
attempt while blocked prolongs nothing but shows REFUSED); it cannot be changed live by vncconfig.

## 8.11.2026: DOCK by keys was the source of the iTerm split panes
⌥⌘D sent over VNC reached the Mac without its ⌥: iTerm took it as ⌘D, "split vertically", and every new pane started a
Claude session (MAC_SES2, MAC_SES3, greyed because iTerm dims inactive panes). The Dock never changed. Also: on macOS 15
the Dock ignores CoreDockSetAutoHideEnabled and System Events' "autohide of dock preferences"; only the setting written
and `killall Dock` works. v36 asks the Dock Switcher (:8861 /dock) instead, and the keys are only a fallback.
The VNC picture (5584x2361) puts each screen at its top-left in POINTS and draws it at its PIXEL size: the Retina at 2560,397.

## 9.11.2026: the locked-button "jump and click"
v39 turned L/R long press into a click MODE: finger down teleported the pointer to the finger and pressed the button, lifting released it = an unasked click at the tap. No dwell timer exists in the code (grep postDelayed: only redial, dock, landed). v41 removes click mode: a long press locks the button down (toggleHold), the finger moves the ring relatively, a tap does nothing, a second long press releases. Monitor layout is no longer hard-coded: layoutMonitors(fbW, fbH) puts the Retina at y = fbH-1964 (0 when tops are level), so MON 1/2 survive an arrangement change.

## 9.11.2026: "lock" means a sticky click mode, not a held button
v41 made L/R hold the button down; Marko meant that while L is lit every tap is one left click, as pressing L once. v42: tap (<250 ms, <10 px) = mouseClick at the ring's current place; moving only moves the ring relatively. Ask what a "lock" does before choosing between held and sticky.

## 14.11.2026: the updater (update at start)
- The app asks gh / GitHub for the Latest release; tag vN must equal the app's version number or it never sees itself as current.
- Test it with two releases: vN with the updater installed by hand once, then vN+1 as a bump only; the question must come.
- Emulator taps only by text (uiautomator dump): blind coordinates answered Play Protect wrong once and opened the Pixel 7 row
  (connected to the real phone) once.
- Android asks "Allow from this source" once; without the onResume hook the install waited for the next start (fixed in v50).
- Mac: sign the new copy "Mantra Apps" before swapping, or Accessibility is lost; failures reopen the old copy.
- From now on: MANTRA_MANIFEST modules/update-at-start.md, kits mac-updater / android-updater, skill update-at-start.

- 14.11.2026 (v51): a start through vmctl can take a minute (a Pixel boots ~40 s): the HTTP read timeout for start/stop
  is 300 s and the call runs on Dispatchers.IO; the 5 s list refresh keeps its own short timeout.

## 14.11.2026: installing from the cloud session (v52)
- The cloud container reaches the Nothing's adb on 5555 through Tailscale: `socat TCP-LISTEN:15555,bind=127.0.0.1,fork
  EXEC:"tailscale --socket=/tmp/ts/sock nc 100.67.149.40 5555"`, then `adb connect 127.0.0.1:15555`. Its fresh adb key
  is unauthorized until Marko taps Allow on the phone; then `adb install -r` of the release APK works (v47 → v52).

## 15.11.2026 — the loop-back (v59)
- An AccessibilityService can draw its own overlay with `TYPE_ACCESSIBILITY_OVERLAY` and NO SYSTEM_ALERT_WINDOW grant;
  it sits above everything. Config needs `canPerformGestures`, `canTakeScreenshot`, `canRetrieveWindowContent`.
- `dispatchGesture` delivers its callback on the handler you pass. If you pass the main handler, you must NOT block the
  main thread waiting for it (deadlock): run the gesture + its await on a worker thread, pointer glide on main.
- The phone acting on ITSELF is the "loop inside the phone" Marko meant: no VNC, no internet. The Mac reaches the door
  over `adb forward` (USB fully local; adb-over-Tailscale only when away). Loopback (adb forward) is trusted, no token.
- The big pointer is painted on the phone, so ANY mirror (scrcpy, Android viewer, Mac viewer) shows it — one overlay
  serves every watcher.
- `/tree` (accessibility node dump) is the reliable way to find coordinates: uiautomator drops nodes on this camera app.
- v60: `android.settings.ACCESSIBILITY_DETAILS_SETTINGS` is refused to an ordinary app on the Pixel (Android 17), so the
  fallback runs: ACTION_ACCESSIBILITY_SETTINGS + `:settings:fragment_args_key` = the component (in the intent AND in a
  `:settings:show_fragment_args` bundle) opens the list with our row highlighted. Seen 15.11.2026.

## 19.11.2026: the built-in VNC server (v64-v66)
- Android 14+: startForeground(type MEDIA_PROJECTION) BEFORE getMediaProjection, registerCallback BEFORE createVirtualDisplay; the
  consent token is single use. createScreenCaptureIntent(MediaProjectionConfig.createConfigForDefaultDisplay()) skips "single app".
- A VirtualDisplay only produces frames on change: never drop an ImageReader frame by throttling; post a delayed acquireLatestImage
  instead, or a newly connected viewer waits for a change that never comes.
- On the Pixel_7_API_35 emulator a running MediaProjection makes SurfaceFlinger captures (adb screencap AND the projection) show app
  layers black, while the emulator window shows them; `adb emu screenrecord screenshot <dir>` gives the real host-side picture.
- uiautomator taps by text must match EXACTLY and check position: "OK" matched MACBOOK-PRO and a later "ENTER ▶" was a machine row;
  both times the emulator app dialled Marko's Mac Screen Sharing (via 10.0.2.2) and was refused. Pick nodes by exact text AND region.
- Reinstalling the APK left Claude Control "crashed" (bound but no gestures, /key home did nothing): switch the service off and on.
- A generic VNC target must not require Tailscale (home Wi-Fi, loopback): v66.

- **v67: Tailscale could not be switched off** (24.11.2026). Symptom: toggle off in the Tailscale app, "Not connected" for
  20-60 s, then connected again, always at :25 of a minute. Cause: `DebugKeeper.check()` (every 60 s, KeeperService)
  sent `com.tailscale.ipn.CONNECT_VPN` whenever no 100.x interface was up (v34 "Tailscale back after a restart").
  Found with `adb shell dumpsys activity broadcasts | grep -B3 -A6 CONNECT_VPN` -> `caller=com.mantra.remote`.
  Fix: the keeper no longer touches Tailscale; Tailscale restores its own state after a restart.

## 20.12.2026 (v75, phonevnc record)
- Headless emulator: start it with `-gpu swiftshader_indirect`, otherwise screencap/screenrecord give black app layers. A restart right after `emu kill` fails ("snapshot operation pending"): wait until the old qemu process is gone.
- While the screen is shared (MediaProjection), Android 15 hides any app window that shows a password field (sensitive content protection): our first page has the Mac password field, so it records BLACK; the launcher and the remote-viewing screen record fine. Not a bug in VncServer.
- The phone's VNC server answers an incremental update request only when a tile changed (it waits), so `phonevnc record` reads in a thread and writes frames by the wall clock.
- The 8790 door: loopback (adb forward) is free, any other address needs X-Mantra-Token (door.token). Over Tailscale without adb the VNC share is the way in.

## 20.12.2026 (close)
- Tailscale between the Mac and a phone acting as hotspot was RELAYED (DERP Warsaw, 114-163 ms) while the hotspot itself answers in 3-59 ms; Bonjour does not reach a phone's own hotspot clients, so the app must sweep its own /24s (v79 MacFinder.sweep).
- A phone screenshot through the share shows the share password on the app's first page: black it out before any picture leaves the Mac.
- macOS has no `timeout` command; a shell loop with it silently skips the step.
- phonevnc tapdelay: request only below the status bar, the recording timer changes every second.

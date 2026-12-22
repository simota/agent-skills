# adb — Android Debug Bridge Reference

Local contract, device-state safety, and traps for `adb` in the `cli` Recipe. Subcommand syntax is model-known; confirm it with `adb help` on the installed platform-tools. iOS counterpart: `reference/xcrun-cli.md`.

## Rules

- Resolve the target dynamically from `adb devices -l` and pass `-s <serial>` (or `ANDROID_SERIAL`); never hardcode a serial.
- Capture artifacts to files (logcat, screencap, Perfetto trace, `bugreport.zip`), not stdout only.
- Every simulated device state below has a matching reset; run the reset in a `finally`/`trap` path.
- Android 11+ Wireless Debugging needs `adb pair <ip:port>` with the on-device code before `adb connect` on a different port.
- For automated demo recording, pair with the `cue` skill.

## 3. Logging & Diagnostics

| Command | Purpose |
|---------|---------|
| `adb logcat --pid=$(adb shell pidof com.example.app)` | App-scoped log |
| `adb bugreport bugreport.zip` | Full system report (includes perfetto trace, logs, dumpsys) |
| `adb shell dumpsys gfxinfo com.example.app` | Frame-render stats (jank detection) |
| `adb shell dumpsys gfxinfo com.example.app framestats` | Per-frame timing (debugging dropped frames) |
| `adb shell dumpsys meminfo com.example.app` | Memory breakdown |
| `adb shell dumpsys batterystats com.example.app` | Battery usage attribution |
| `adb shell am force-stop <pkg> && adb shell am start -W -n <pkg>/.MainActivity` | Cold-start time (`TotalTime`) |

## 7. Device State Simulation and Reset

| Simulate | Reset |
|----------|-------|
| `adb shell dumpsys battery unplug`, then `dumpsys battery set level 10` / `set status 3` | `adb shell dumpsys battery reset` |
| `adb shell dumpsys deviceidle force-idle` (or `step`) | `adb shell dumpsys deviceidle unforce` |
| `adb shell cmd appops set <pkg> RUN_IN_BACKGROUND ignore` | `adb shell cmd appops set <pkg> RUN_IN_BACKGROUND default` |
| `adb shell settings put global window_animation_scale 0` (also `transition_animation_scale`, `animator_duration_scale`) | Same keys back to `1` |
| `adb shell cmd connectivity airplane-mode enable`; `svc wifi disable`; `svc data disable` | Matching `disable` / `enable` |
| `adb shell settings put global hidden_api_policy 1` | `adb shell settings delete global hidden_api_policy` |

## 9. Perfetto Tracing (system-wide profiling)

```bash
# 5-second sched trace with inline config
adb shell perfetto -c - --txt -o /data/misc/perfetto-traces/trace.pftrace <<EOF
buffers { size_kb: 65536 }
data_sources {
  config {
    name: "linux.ftrace"
    ftrace_config { ftrace_events: "sched/sched_switch" }
  }
}
duration_ms: 5000
EOF
adb pull /data/misc/perfetto-traces/trace.pftrace
# Open at https://ui.perfetto.dev
```

For app-specific frame / startup tracing, use the Macrobenchmark library + `androidx.tracing` annotations.

## 13. Gotchas

1. **`adb shell screencap` raw mode** — without `-p`, output is raw RGBA pixels; always pass `-p` for PNG.
2. **`screenrecord` limits** — 3-min cap, no audio, no 4K, MP4 container only. For longer or audio-included recordings use `scrcpy --record file.mp4` on the host.
3. **`am force-stop` vs `kill`** — `force-stop` clears alarms, jobs, and cached processes; `kill` only kills background. Use `force-stop` for clean test isolation.
4. **Wireless ADB pairing codes** are single-use and time-bound; re-pair if `adb connect` fails after a long idle.
5. **`dumpsys battery set ...` requires `unplug` first** on Android 14+ — the simulated values are ignored while a real charger is connected.
6. **`dumpsys deviceidle force-idle` only works while unplugged** — combine with `battery unplug` to test Doze paths.
7. **`run-as` requires a debuggable app** — release / store builds reject it; for prod-build debugging take a `bugreport` instead.
8. **`hidden_api_policy` reset** — leaving relaxed policy on a device skews compliance test results.
9. **`adb forward` does NOT survive `adb kill-server`** — CI scripts should re-establish forwards after any server restart.

## iOS ↔ Android command map

| Task | iOS (xcrun) | Android (adb) |
|------|-------------|---------------|
| Boot simulator/emulator | `simctl boot <UDID>` | `emulator -avd <name>` |
| Install on simulator/device | `simctl install booted App.app` / `devicectl device install app` | `adb install -r app.apk` |
| Launch app | `simctl launch booted com.bundle.id` | `adb shell am start -n com.example/.Main` |
| Force-stop | `simctl terminate booted com.bundle.id` | `adb shell am force-stop com.example` |
| Stream logs (app-scoped) | `simctl spawn booted log stream --predicate 'subsystem == "com.example"'` | `adb logcat --pid=$(adb shell pidof com.example)` |
| Screenshot | `simctl io booted screenshot s.png` | `adb exec-out screencap -p > s.png` |
| Screen record | `simctl io booted recordVideo r.mp4` | `adb shell screenrecord /sdcard/r.mp4` |
| Deep link | `simctl openurl booted "scheme://path"` | `adb shell am start -a android.intent.action.VIEW -d "scheme://path"` |
| Push notification test | `simctl push booted com.bundle.id payload.apns` | `adb shell am broadcast` or FCM SDK direct |
| Performance trace | `xctrace record --template 'Time Profiler' ...` | `adb shell perfetto -c ...` + ui.perfetto.dev |
| Crash symbolication | `atos -o App.dSYM/.../App -arch arm64 -l <baseAddr> <addr>` | `ndk-stack -sym <obj-dir>` (native) or `retrace.jar mapping.txt` (R8) |
| Fake device state | `simctl status_bar override ...` (limited) | `dumpsys battery/deviceidle/settings` (broad) |

## Cross-References

- `reference/mobile-ci-cd.md` — CI integration
- `reference/bg-execution.md` — Doze / WorkManager scenarios that `dumpsys deviceidle` exercises
- `reference/release-rollout.md` — Play staged rollout

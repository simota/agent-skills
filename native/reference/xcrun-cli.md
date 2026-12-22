# xcrun — Xcode / Apple Toolchain CLI Reference

Local contract and traps for `xcrun` in the `cli` Recipe. Subcommand syntax is model-known; confirm it with `xcrun <tool> help` on the active Xcode. macOS build/sign/notarize commands live in `reference/macos-xcrun-cli.md`.

## Rules

- Resolve the simulator UDID, runtime and device type dynamically (`xcrun simctl list devices booted -j`, `simctl list runtimes`); never hardcode them.
- Select Xcode per process with `DEVELOPER_DIR=/Applications/Xcode-<version>.app xcrun ...` (no `sudo`); switching the machine-wide Xcode with `xcode-select -s` is a system change that needs approval.
- Capture artifacts to files: `xcodebuild test ... -resultBundlePath Result.xcresult`, `xctrace record` traces, screenshots.
- Use `devicectl` (Xcode 15+) for physical-device install/launch/console in new CI. `ios-deploy` is legacy.
- `simctl status_bar <UDID> override` for App Store screenshots must be followed by `simctl status_bar <UDID> clear`.
- Localization handoff to Polyglot: `xcodebuild -exportLocalizations -project App.xcodeproj -localizationPath ./l10n -includeScreenshots`.

## 3. `xctrace` — Instruments as a CLI (performance / leaks)

| Command | Purpose |
|---------|---------|
| `xcrun xctrace list templates` | Template names on the active Xcode |
| `xcrun xctrace list devices` | Recording targets |
| `xcrun xctrace record --template 'Time Profiler' --launch -- /Path/App.app/App` | Profile a fresh launch |
| `xcrun xctrace record --template 'Time Profiler' --device <UDID> --attach <pid> --time-limit 30s` | Attach to running process |
| `xcrun xctrace export --input out.trace --xpath '...'` | Trace → XML for diffing |

One of the few ways to gate Time Profiler / Allocations regressions in CI.

## 5. Submission and Notarization Tool Choice

- App Store Connect upload: Xcode Organizer, Transporter, `xcrun altool --upload-app`, or the App Store Connect API.
- macOS notarization: `xcrun notarytool submit ... --wait`, then `xcrun stapler staple`. `altool --notarize-app` no longer works. `notarytool` does not upload to App Store Connect.

## 8. Gotchas

1. **`xcrun` looks up tools in active Xcode only** — `xcode-select -p` to verify. CI runners with multiple Xcodes require explicit `DEVELOPER_DIR=...` per build.
2. **`simctl push` payload format** — must be a top-level `aps` dict; if you copy a server payload that's already wrapped, strip the wrapper. Bundle ID arg is mandatory.
3. **Booted device disambiguation** — `simctl io booted screenshot` works when exactly one device is booted; with multiple, use explicit UDID.
4. **`devicectl` vs `idb`** — `devicectl` covers basic install/launch/console; `idb` is richer for UI automation (touch / swipe / record events). Pick `devicectl` for CI signing/install paths, `idb` for E2E test orchestration.
5. **`xctrace record --launch`** vs `--attach` — `--launch` requires the .app bundle path, not the bundle ID. `--attach` accepts pid only on a known device.
6. **`xcresulttool` schema breaking changes** — Xcode 16 introduced a new structure; pin your parser to the Xcode version or use `xcresulttool get --legacy` for the older shape.
7. **`notarytool` keychain profile** — `xcrun notarytool store-credentials "AC_KEY"` once saves the credentials to Keychain; subsequent calls use `--keychain-profile AC_KEY` instead of inline credentials.
8. **`atos` requires the matching dSYM UUID** — `dwarfdump --uuid` on the dSYM must equal the crash report's binary UUID. Mismatch produces nonsensical symbols silently.

## Cross-References

- `reference/mobile-ci-cd.md` — pipeline integration
- `reference/release-rollout.md` — TestFlight + App Store Phased Release
- `reference/adb-cli.md` — Android counterpart and the iOS ↔ Android command map

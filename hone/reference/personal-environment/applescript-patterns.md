# AppleScript Core Patterns

Permission, safety, and dictionary rules for AppleScript automation. Prefer dictionary terms over UI scripting always.

## Reading an app's dictionary (sdef)

Before scripting an unfamiliar app, inspect its scripting dictionary:

```bash
sdef /System/Applications/Mail.app | less
# Or: Script Editor > File > Open Dictionary…
```

If `sdef` returns little or nothing, the app is non- or partially-scriptable → see `ui-scripting.md`.

## Structure and consent

- Keep one `tell application "X"` per app. Nesting `tell` to a *second* app inside the first triggers a separate TCC consent — scope deliberately.
- Use `tell application "System Events"` only for UI scripting or process/OS-level queries.
- `display notification` needs Notifications enabled for the running app (Terminal / Script Editor) in System Settings > Notifications, or it silently no-ops.

## Error handling

Handle the automation-permission error explicitly and re-raise everything else:

```applescript
try
    tell application "Mail" to send theMessage
on error errMsg number errNum
    if errNum is -1743 then
        return "Automation permission denied. Grant in System Settings > Privacy & Security > Automation."
    end if
    error errMsg number errNum -- re-raise unknown errors
end try
```

## Destructive actions

Compose first, act only after confirmation or in a dry-run:

```applescript
tell application "Mail"
    set m to make new outgoing message with properties {subject:"Hi", content:"Body", visible:true}
    tell m to make new to recipient with properties {address:"a@example.com"}
    -- send m   -- DESTRUCTIVE: gate behind confirmation/dry-run
end tell
```

Apply the same gate to deleting Finder items, Notes, Calendar events, and messages.

## App-specific traps

- Notes: address the account and folder (`tell account "iCloud"` … `at folder "Notes"`); the body is HTML.
- Safari: `URL of front document` in AppleScript; JXA lowercases all-caps acronyms, so it is `Application('Safari').windows[0].currentTab.url()`.

## Hub-app glue (multi-app workflow)

Pick one "hub" tell block as the orchestration owner and pass plain values (strings, lists, dates) between app blocks — never share live app object references across `tell` boundaries.

```applescript
-- Read in one app, act in another, passing only a string
tell application "Safari" to set theURL to URL of front document
tell application "Notes" to tell account "iCloud" to ¬
    make new note at folder "Notes" with properties {name:"Saved link", body:theURL}
```

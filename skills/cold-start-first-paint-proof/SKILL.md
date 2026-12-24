---
name: cold-start-first-paint-proof
description: Prove the first screen loads from a fresh install or cleared storage on the real data path, within a stated time, before calling an app or page working.
---

# Cold-start first-paint proof

Tests that inject fixtures hand the screen its data, so they can pass while a new user sees a blank page or an endless spinner. Developers miss it too, because their device already has cached data and a saved session. One clean run with nothing prepared closes that gap. Here "first paint" means the first screen reaching its real content or true empty state, not the browser metric of the same name.

## Method

1. **State the pass condition first.** Name the first screen, the data source, the time limit and the two acceptable end states:
   - **loaded:** real content that can only have come from the data source;
   - **true empty:** the source answered successfully and has nothing for this user, and the screen says so.

   A spinner, a skeleton, a blank area and an error message all fail.
2. **Make the client cold.**
   - Web: a new browser context or profile with no cookies, local storage, IndexedDB, HTTP cache, cache storage or service worker.
   - Mobile: uninstall the app or erase the simulator or emulator. Stored credentials can survive an uninstall (iOS keychain items often do) and a device backup can restore app data on reinstall, so check for both or use an erased device.
   - Desktop: a new user account or an emptied app data folder. Use a throwaway one and never delete someone's real data.
3. **Remove every shortcut.** No fixture or demo launch flags, mock server, stubbed network layer, preview data or seeded database. Record the launch command and environment so a reader can confirm it.
4. **Use the real data path.** Run the same client code, endpoints and sign-in steps a new user would. Use a test account where sign-in is required, and say which environment served the data.
5. **Launch once and time it.** Start the clock at launch. If sign-in comes first, complete it by hand and start the clock when it finishes. After that, do not tap, scroll, reload, switch tabs or background the app while waiting, because any of these can trigger a load that would not happen by itself.
6. **Keep the proof.** Save a screenshot at the end state or at the time limit, the client log with timestamps, the elapsed time and the build identifier. Confirm in the log or network record that the request was sent and what came back.
7. **Report one of:** `PASS (loaded)`, `PASS (true empty)`, `FAIL` with what was on screen, or `NOT RUN` with the blocker.

## The trap to look for

A load is attached to a view that only exists once data exists, so on a cold start nothing ever requests the data.

```swift
Group {
    if let items { ItemList(items) }   // nothing is rendered while items is nil
}
.task { await load() }                 // so this may never run
```

The web form is a fetch inside a component that the parent mounts only when the data is already present. Attach the trigger to a view that is always rendered, show an explicit loading state while there is no data, then run cold again and confirm in the log that the load ran once. Search for load calls inside conditional views, but treat the cold run as the proof.

## Negative control

Show that the check can fail, in a scratch build:

1. Move the load trigger inside the data-dependent view, or disable it. The run must report `FAIL`.
2. Point the client at an unreachable data source. The run must report `FAIL`, not true empty.

If either one passes, the pass condition is matching the shell of the screen. Fix the check before trusting any earlier result.

## Limits

A cold client can still reach a warm server cache. This method proves the first load from the client side on the device and network tested, not on every device or connection.

## When to use

- Before calling a new or changed first screen done.
- After changes to startup, sign-in, caching, data loading or view structure.
- Tests pass but a new install shows nothing.

## How to use

1. Copy the `cold-start-first-paint-proof` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the cold-start-first-paint-proof skill on our home screen with a 5 second limit, and keep the screenshot and log."
   - "Use cold-start-first-paint-proof to find load calls that only run after data already exists."

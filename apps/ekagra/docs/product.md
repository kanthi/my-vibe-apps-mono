# Ekagra

The name is Sanskrit for one-pointed focus (*ekagrata*). The app was called Focus until 2026-11-21; it was renamed because macOS already has a feature called Focus.

A Pomodoro timer for Mac. It runs one interval at a time and keeps the remaining time in the menu bar.

Status: first working build (see [../README.md](../README.md)). Mockups live in [../design/](../design/).

## Platform

macOS only for now: macOS 14 or later, on Apple silicon and Intel. It is sandboxed and asks for no special permissions; see [release.md](release.md). It is a menu-bar app built with SwiftUI: a `MenuBarExtra` item with a panel, a short drop-down menu on right-click, a Settings window, and a small History window. It has no Dock icon unless a window is open.

## Look

Nine themes, chosen in Settings → Look (added 2026-11-21; mockups in [../design/themes.html](../design/themes.html)). Aurora Glass is the default. Each theme has a light and a dark version and follows Light and Dark Mode, unless you pick Light or Dark yourself. Midnight is always dark. You can also choose a different timer style from the theme's own.

| Theme | Feel | Timer |
|---|---|---|
| Aurora Glass | Frosted navy glass lit from inside; coral for focus, cyan for breaks | Dot field |
| Apple Glass | macOS's own glass, your accent colour, standard controls | Ring |
| Ghatika | Parchment and brass, or dark bronze and still water | A bowl filling with water, 24 marks on the rim |
| Usha | Saffron and rose dawn glass | A rising sun; the dotted rays are the time left |
| Ink | Paper, no glow, no blur | A thin bar on a 25-minute scale |
| Midnight | True black, one quiet amber; always dark | One row of dim dots |
| Forest | Moss and mist glass | Leaves that fall as time passes |
| Instrument | Machined metal, glowing lume numerals | A tick-mark dial |
| High Contrast | Solid colours, thick edges, bold type | 25 blocks, one per minute |

Shared by every theme:

- Numbers dim their small part: seconds in the clock, and units like "min" and "h".
- Tiles hold Today / Next and similar pairs.
- The full-screen break blurs the real desktop behind a centred card, with a tint in the theme's colours.
- With Reduce Transparency on, glass themes turn solid.
- The app icon is the same for every theme.

**Apple Glass** uses only what macOS provides:

- Liquid Glass on macOS 26 and later: the glass material and the system's glass buttons. On macOS 14–15 it uses the popover material.
- The system accent colour for controls, with system orange for focus and mint for breaks.
- SF Pro and SF Symbols.
- The real system right-click menu, with icons.
- A standard Settings window with toolbar tabs (General, Look, iCloud) and grouped forms.
- A Swift Charts bar chart in History.

**Every other theme** draws its own surfaces:

- The right-click drop-down is a themed panel that supports arrow keys, Return, Esc and the ⌘ shortcuts.
- Settings and History are each one themed card.

**Fonts:** the themes use fonts built into macOS, so nothing is bundled:

| Theme | Numerals |
|---|---|
| Ghatika | Baskerville |
| Usha | New York |
| Forest | Charter |
| Ink, Instrument | SF Mono |

The browser mockup used Google Fonts as stand-ins.

## The job

Start a stretch of work, get told when it ends, take the break, and see how many of those stretches you actually finished today.

## Intervals

Three kinds.

| Interval | Default |
|----------|---------|
| Focus | 25 minutes |
| Short break | 5 minutes |
| Long break | 15 minutes |

A long break arrives after four focus intervals. The counts and the lengths are settings. Changing them applies to the next interval, not the one already running.

## Menu bar

The item shows the time left, as `24:10`, and a small mark for which interval it is. A break looks different from focus, so a glance is enough.

Clicking it opens a small panel:

- Start, pause, and resume.
- Skip to the next interval.
- The name of the current interval, and how many focus intervals are done in this round.
- An optional one-line label for what this stretch is for. The label is for you. It is not a task manager.

Open at login is a switch in Settings, off until you turn it on. macOS lists Ekagra in System Settings → General → Login Items.

When an interval ends, a sound plays (it can be turned off). What happens next is described in "Breaks" below.

## Breaks

**Heads-up.** Ten seconds before a focus interval ends, a small glass card slides in under the menu-bar item. It reads "Break in 10 seconds" and shows the seconds counting down. It closes by itself after about 3 seconds. While it is up you can press **+5 min** to push the break back, or **Skip break**. It can be turned off.

**Full-screen break.** When focus ends, the break takes over the screen: a full-screen glass layer over every display, with the break dial in the middle. This is the default. You can switch to a normal notification instead in Settings.

- If **Start breaks automatically** is off (the default), the screen says "Time for a break" and waits. The choices are **Start break**, **+5 min** (go back to work and get the break later), and **Skip break**.
- If it is on, the break starts counting down right away. The choices are **Skip break** and **End break early**.
- Esc hides the full screen. The break keeps running in the menu bar.
- The screen tells you how to get out, so it never feels like a lock. It doesn't block other apps.

**Break over.** When the break ends, the full screen says "Break's over" and offers **Start focus**. If **Start focus automatically** is on, focus starts by itself after a 5-second countdown that you can cancel. Otherwise focus waits, so a break you are not taking does not eat the clock.

**Skips and delays.** A skipped break still counts the focus interval before it. Each **+5 min** adds 5 minutes of focus and is logged as focus time. You can delay the same break at most **twice in a row** (from the heads-up card or the full screen). After the second delay, +5 min is greyed out with "No more delays" and the break has to be started or skipped. The count resets once a break is taken or skipped.

**Settings** (under "Breaks"):
- Break alert: Full screen or Notification.
- Heads-up 10 seconds before: on or off.
- Start breaks automatically: on or off.
- Start focus automatically after a break: on or off.

**Build note.**
- The full screen is a borderless window on each display, at a high window level and joining all Spaces, holding SwiftUI content with the glass effect (or a full-screen blur on older macOS).
- The heads-up card is Ekagra's own small floating window, not a system notification, because system notifications can't be set to close after 3 seconds.
- The Notification break alert option uses `UNUserNotificationCenter`.

## Today

The panel shows focus intervals finished today, and the minutes those intervals added up to. A skipped interval does not count. A paused interval counts the time that actually ran.

The same numbers are kept for the last seven days, as a simple list of days. That history stays on your Macs.

## iCloud sync

Sync is optional and off by default. When it is on, settings and the daily history sync across your Macs through your own private iCloud database. Nothing goes to any other server, and there is no Ekagra account.

- What syncs: interval lengths, rounds before a long break, sound, break-alert and auto-start choices, and finished-interval records (date, kind, minutes, label).
- What does not sync: the interval that is running right now. Each Mac runs its own timer.
- The Settings window shows the sync state: off, syncing, synced with a time, or an error such as "iCloud is signed out".
- Build note: SwiftData models with a CloudKit private container (`ModelConfiguration(cloudKitDatabase: .automatic)` when sync is on, local store when off). Shipping it needs a paid Apple Developer team and an iCloud container entitlement.

## Menu-bar drop-down

Clicking the item opens the panel. Right-click (or Control-click) opens a short native menu instead:

- Start / Pause / Resume, and Skip to the next interval.
- Today: focus intervals and minutes, as a read-only line.
- History..., Settings..., and Quit Ekagra.

## Keyboard shortcuts

Global shortcuts work while any app is in front. They use the system hot-key service, so Ekagra needs no Accessibility or Input Monitoring permission. Change them in Settings → Keyboard shortcuts (Apple Glass: the Shortcuts tab).

| Action | Default |
|---|---|
| Start or pause | ⌃⌥Space |
| Show or hide the panel | ⌃⌥E |
| Skip to the next interval | ⌃⌥S |
| +5 min before the break | none |

- Click a shortcut, then press the new keys. A shortcut needs ⌘, ⌃ or ⌥ (F-keys may stand alone). Esc cancels, Delete removes it.
- Giving one action a combo another action already uses moves it.
- If another app already owns a combo, the row says so and the shortcut does nothing until you pick another.
- Inside the panel, Space starts or pauses.

## What it does not do

- A task list, a calendar, or a project board.
- Blocking other apps, or turning on Do Not Disturb for you. The full-screen break can always be dismissed with Esc or Skip.
- An account of its own, a sync through any server other than your iCloud, or a streak that scolds you for missing a day.

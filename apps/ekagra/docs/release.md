# Platform, security and release

How Ekagra meets Apple's requirements for a Mac app: which systems it supports, what it is allowed to do, and how a build becomes something people can download.

## Supported systems

| | |
|---|---|
| macOS | 14 Sonoma, 15 Sequoia, 26 Tahoe, 27 (current). `LSMinimumSystemVersion` 14.0 and the SwiftPM platform `.macOS(.v14)` agree. |
| Macs | Universal binary: Apple silicon (arm64) and Intel (x86_64). |
| SDK | Built with the current SDK (27.2). `bundle.sh` stamps that SDK into the binary (SwiftPM writes the deployment target there instead), so macOS 26 and later give the app the current design: Liquid Glass controls, menus and toolbars. |
| New APIs | Anything newer than macOS 14 sits behind `#available` (for example `glassEffect` and `.glassProminent` on 26). The compiler enforces this, because the deployment target is 14. Older systems get materials and bordered controls instead. |

## What the app may do

Ekagra runs in the **App Sandbox** with the **Hardened Runtime**, and asks for as little as it can.

| Area | What Ekagra does | Permission prompt |
|---|---|---|
| Files | Only its own container (`~/Library/Containers/com.king.ekagra`): settings in UserDefaults and history in a SwiftData store under Application Support. | None |
| Network | None in local builds. Developer ID and App Store builds add `network.client` for CloudKit only. | None |
| iCloud | Off by default. When on, it uses your private CloudKit database in `iCloud.com.king.ekagra`. There's no Ekagra account or server. | None (it uses the Mac's iCloud sign-in) |
| Notifications | Only if you choose Break alert → Notification. Permission is asked the first time one is needed, not at launch. | Yes, once |
| Keyboard shortcuts | System hot-key service (`RegisterEventHotKey`). It doesn't read other keystrokes, so it needs no Accessibility or Input Monitoring permission. | None |
| Open at login | Off by default. Turned on in Settings through `SMAppService`, and listed in System Settings → General → Login Items, where it can be turned off. | macOS may ask you to approve it |
| Screen | The full-screen break is an ordinary window above other apps. It doesn't record the screen. Esc or Skip always closes it. | None |
| Camera, microphone, location, contacts, files elsewhere | Not used. No usage strings are declared, because none are needed. | — |

- **Privacy manifest:** `Resources/PrivacyInfo.xcprivacy` is copied into the app. It declares no tracking and no data collection. The one "required reason" API is UserDefaults, with reason CA92.1 (the app's own data).
- **URL scheme:** `ekagra://` exists for the VM tests. Its commands, and the `EKAGRA_*` overrides, work only when the app is launched with `EKAGRA_TEST_HOOKS=1`. A normal launch ignores them, so a web page or another app can't start, skip or quit the timer.
- **Encryption:** `ITSAppUsesNonExemptEncryption` is false. Ekagra uses no encryption beyond what macOS provides.
- **Category:** `public.app-category.productivity`.

## Entitlements

| File | Used by | Contains |
|---|---|---|
| `Resources/Ekagra.entitlements` | `bundle.sh` with no identity: ad-hoc, for local and VM testing | App Sandbox |
| `Resources/Ekagra-Distribution.entitlements` | `bundle.sh` with `SIGN_IDENTITY` | App Sandbox, network client, iCloud (CloudKit, container `iCloud.com.king.ekagra`), push (`aps-environment`) |

iCloud entitlements are restricted: macOS refuses to launch an app that claims them without a matching provisioning profile. Ad-hoc builds therefore leave them out. In those builds Settings shows sync as "needs a signed build" and history stays on the Mac.

## Releasing outside the App Store (Developer ID)

1. Apple Developer Program (paid team). In the developer portal:
   - Register the App ID `com.king.ekagra` with iCloud (CloudKit) and Push Notifications.
   - Create the container `iCloud.com.king.ekagra`.
   - Create a Developer ID provisioning profile for the App ID.
2. In CloudKit Console, deploy the schema to Production after a development run has created the `CD_FocusRecord` record type.
3. Build and sign:
   ```bash
   SIGN_IDENTITY="Developer ID Application: Name (TEAMID)" PROFILE=Ekagra.provisionprofile VERSION=0.2.0 BUILD=2 ./scripts/bundle.sh
   ```
4. Notarize, staple and zip (stores credentials once with `notarytool store-credentials`):
   ```bash
   NOTARY_PROFILE=ekagra-notary ./scripts/notarize.sh
   ```
5. Check it on a clean Mac or VM: Gatekeeper opens it without warnings, and sync works when signed in to iCloud.

## Releasing on the Mac App Store

The app is already sandboxed and has a privacy manifest. On top of that it needs:
- an Xcode project or archive, with "Apple Distribution" signing and a Mac App Store provisioning profile
- App Store Connect metadata, including App Privacy: "Data Not Collected"
- screenshots (the VM scripts can produce them)
- a review note explaining the full-screen break: it can always be dismissed, and the user turns it on

Two review details:
- Guideline 2.4.5 asks that Mac apps don't auto-launch without consent. Ekagra's Open at login stays off until the user turns it on.
- Full-screen windows must not trap the user, and Esc always works.

## Not verified yet

- Running on real macOS 14 and 15. Builds compile against the 14 deployment target, and the VM tests ran on macOS 27 only. Testing needs a macOS 14 or 15 tart image.
- The Intel slice running. It builds and links, but the VM has no Rosetta and there's no Intel Mac here.
- Developer ID signing, notarization and CloudKit in production. These need the paid team.
- Moving history kept by sandbox-less builds before 0.1.0 into the container. Nobody outside testing has such data, so there's no migration plist.

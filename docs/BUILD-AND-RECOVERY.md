# Restore and rebuild the desktop application
> Language standard: English, ASD-STE100 style. See docs/DOCUMENTATION-STANDARD.md.

## Keep the source and matching release assets

The public desktop repository contains Mac and Windows application source only.
Private iPhone and iPad implementation belongs in the separate private mobile repository.
Keep the matching source-materials attachment. GitHub automatic source ZIP files do not include every third-party source attachment.
The maintenance baseline is desktop 0.25.64 build 456. The matching public release has tag `v0.25.64-beta`.

## Recovery command

Install Python 3.12 or newer, compatible Xcode tools, Rust and cargo-xwin on an Apple Silicon Mac.
The tested environment uses Xcode 27.2, Python 3.14.7, Rust 1.97.0 and cargo-xwin 0.23.0.
Install the Rust Windows MSVC target. The recovery build selects Microsoft SDK 10.0.22621.
On a replacement Mac, `cargo-xwin` can obtain this SDK and the Microsoft CRT from Microsoft. The retained local SDK cache uses 10.0.26100. These are build tools outside the public project repository.

From the [public desktop repository](https://github.com/samuelkcc/AniCanto), run the [published recovery command](https://github.com/samuelkcc/AniCanto/blob/d3cdad72cf2b84c9eeeae5c6fe41e50644524416/docs/BUILD-AND-RECOVERY.md):

```sh
python3 -B scripts/restore_desktop_release.py \
  --destination ../anicanto-456-rebuild \
  --assets ../anicanto-456-assets \
  --download --build
```

From the local project root, use the [retained tool and inputs](../SourceCode/Desktop/0.25.64-build-456/BuildInputs):

```sh
python3 -B SourceCode/Desktop/0.25.64-build-456/BuildInputs/restore_desktop_456.py \
  --destination temp/desktop456-rebuild \
  --assets SourceCode/Desktop/0.25.64-build-456/BuildInputs --build
```

Use a new destination. The tool does not replace an installed App or read personal projects.
Add `--download` if a matching public release attachment is missing. The tool checks the 0.25.64 Mac ZIP, Windows EXE, and source attachment against their pinned SHA-256 values.
It verifies 4,719 source-material files and 3,441 application-source files. It uses the retained Windows SDK and CRT when the asset folder contains `Windows-SDK-and-CRT`.
It restores unchanged native tools and the framed icon from the matching public binary package.
Before Windows packaging, it restores the published Python wheel and third-party notices from the checked EXE. It checks that the new package contains the published file list.
It creates an isolated Cargo home and vendors 479 locked crates from the source attachment.
Build 456 already supports this Cargo home.
The build prepares both hosts, packages both platforms and runs both product verifiers.
The output receipt and logs remain inside the recovery directory.

## Verification limits

The [public recovery receipt](../Maintenance/Documents/Build-Validation-Evidence/Desktop456-Public-Recovery-2026-12-04.json) records a new checkout, fresh downloads, and the package tests from the published command.
Public `main` includes the build 456 recovery procedure from commit `d3cdad72cf2b84c9eeeae5c6fe41e50644524416`.
The rebuilt Mac App passes signature and native-contract checks. Windows hardware execution and GPU inference remain untested.
This is an application-source rebuild with checked released third-party binary tools.
It is not a complete compiler, operating-system SDK or third-party-tool rebuild from source.
It does not certify a bit-identical output or future upstream availability.
Xcode, Microsoft SDK access, platform accounts and compatible development tools remain external prerequisites.

## Source and asset coverage

The source attachment includes application code, active interface artwork, synthetic voice references, notices, patches and locked dependencies.
The older source allowlist omitted `Resources/app-icon-art-framed.png`.
The restore tool recovers that asset from the checked Mac release. New source exports include it directly.
The ZIP extractor omits AppleDouble metadata so those files cannot break bundle signing.
Required source-delivery and relink materials remain separate from disposable compiler output.

## Personal recovery

User films, saved projects, generated recordings, model libraries, account credentials and signing keys are outside this code backup.
Back up personal data separately with the App closed.
Optional models use pinned download definitions. Do not publish personal media or signing material with application source.

## Local retention

From 2026-11-18, keep only the latest generated desktop version and latest generated mobile version.
Keep all required source, assets, records and matching-source materials.
Run the reviewed retention tool before removal. Never treat source workspaces as ordinary compiler caches.

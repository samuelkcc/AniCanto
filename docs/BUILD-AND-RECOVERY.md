# Restore and rebuild the desktop application
> Language standard: English, ASD-STE100 style.

The current recovery baseline is AniCanto 0.25.64 build 456 for Mac and Windows.
Use the three attachments from the [v0.25.64-beta release](https://github.com/samuelkcc/AniCanto/releases/tag/v0.25.64-beta).
The source-materials attachment includes native tools and dependency sources that are separate from the GitHub source ZIP.

## Rebuild on an Apple Silicon Mac

Install Python 3.12 or newer, compatible Xcode tools, Rust, and cargo-xwin.
The verified environment uses Xcode 27.2, Python 3.14.7, Rust 1.97.0, and cargo-xwin 0.23.0.
Install the Rust Windows MSVC target with `rustup target add x86_64-pc-windows-msvc`.
The tool uses cargo-xwin to obtain Microsoft Windows SDK 10.0.22621 and the CRT when the local SDK cache is absent.

From this repository, run:

```sh
python3 -B scripts/restore_desktop_release.py \
  --destination ../anicanto-456-rebuild \
  --assets ../anicanto-456-assets \
  --download --build
```

Use a new destination directory. If the three attachments are already in the asset directory, you can omit `--download`. The SHA-256 checks apply in both cases.
To use a retained cargo-xwin cache, pass `--windows-sdk /absolute/path/to/cache` or put it at `Windows-SDK-and-CRT` in the asset directory.

## Outputs and checks

Inside the rebuild directory:

| Output | Path |
| --- | --- |
| Mac application | `materials/AniCanto/.build/shared-release/0.25.64/AniCanto.app` |
| Windows x64 application | `materials/AniCanto/dist/AniCanto.exe` |
| Rebuild results and logs | `receipt.json` and `logs/` |

The tool checks the three published attachment digests, 4,719 source-material files, and 3,441 application-source files.
It restores the locked Rust dependencies in an isolated Cargo home.
It uses the checked release packages for unchanged native tools and the Windows wheel and notices.
It builds the Mac and Windows hosts, packages both products, and runs both package verifiers.
It checks that all published Windows payload paths are present.

The checks cover application compilation and package structure. They do not test playback or conversion on Windows hardware.
The rebuild uses checked native tools and system SDKs. It does not recompile all third-party tools or reproduce the exact bytes of the distributed binaries.
User projects, downloaded models, and account or signing material have separate backups.

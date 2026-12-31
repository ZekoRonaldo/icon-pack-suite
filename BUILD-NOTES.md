# Build notes

How to rebuild a pack here, and the traps that cost time the first time. Written 31 Dec 2026
after the ZR7PACK 0.1.x line.

## Order of operations

1. `python3 tools/generate.py --pack=zr7pack` writes every drawable from `tools/data/zr7pack.json`.
   This is no longer a manual step for ZR7PACK: the Gradle task `generateZr7packDrawables` runs it
   before the resource merge, so `gradle :app:assembleZr7packRelease` alone is enough.
   For other packs it is still manual, and it must run before the build. A tree built without it
   ships the committed artefacts, which for zr7pack were raster `.webp` illustrations.
2. `gradle :app:assembleZr7packRelease --no-daemon "-Dorg.gradle.jvmargs=-Xmx900m -XX:MaxMetaspaceSize=640m"`
3. `/workspace/android-sdk/build-tools/37.0.0/apksigner verify --print-certs <apk>` must report
   certificate SHA-256 `67508a24eff970a24c1ce54213fb55c26504e7ef1c9a448a96a2f5ec22a2f686`.
   Any other certificate means his phone will refuse the update over an installed pack.
4. `ANDROID_HOME=/workspace/android-sdk PATH=/opt/instinct/media/bin:$PATH python3 tools/check_pack.py <apk>`
   and, for another pack, prefix `PACK=<name>`.
5. Look at `preview/cmp/<pack>_render_96.png` with your own eyes before publishing. The gate
   catches structure, never taste.

## Toolchain

- JDK 17: `/workspace/toolchain/jdk-17.0.21.1+2`
- Gradle 9.9.4: `/workspace/toolchain/gradle-9.9.4/bin/gradle`
- Android SDK: `/workspace/android-sdk`, build-tools 37.0.0, platform `platforms/android-37.0`
- `local.properties` needs `sdk.dir=/workspace/android-sdk`
- ImageMagick for rendering: `/opt/instinct/media/bin` on PATH (the `convert` binary).

## Traps

- The platform package is `platforms;android-37.0`, not `android-37`. AGP asks for the hash string
  `android-37.0`.
- `sdkmanager` leaves a half-installed platform if it is killed: the directory keeps `package.xml`
  and `source.properties` but loses `android.jar`, and the build fails with "Failed to find target
  with hash string 'android-37.0'". Re-extract `platform-37.0_r02.zip` over the directory.
- R8 cannot finish in this box's 1992MB; it dies as "Gradle build daemon disappeared" during
  `minifyZr7packReleaseWithR8`. ZR7PACK therefore has minification off for its release variant only
  (`androidComponents.beforeVariants` with a zr7pack flavour selector). The APK is 2.6MB either way
  because the pack activity carries no Compose: it is plain Views.
- The pack activity used to be Compose, which put 21MB of dex in the APK once R8 was off. Do not
  reintroduce Compose here without solving the R8 memory problem first.
- `tools/vec2svg.py` must emit one `fill-opacity` attribute per path. Emitting it twice produces
  invalid SVG that ImageMagick refuses, which shows up as "could not render" from the gate.

## Signing

- Keystore: `keystore/release.jks` in the repo root, gitignored, alias `iconpack`, and the
  passwords are the defaults written in `app/build.gradle.kts`. It is not in git: a fresh clone
  has no key, and a new key produces an APK Android will not install over an existing pack.

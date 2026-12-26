#!/bin/bash
# Build the local Ming voice adapter. Run this script from the project root.
set -eu
export R="$PWD"
export V="$R/temp/ming-native-$1"
export U="$V/upstream"
export TMPDIR="$V" C="$V/tools/cmake/data/bin/cmake"
archive="$R/LocalInputs/Tools/Ming3Native/audio-97530273.tar.gz"
if [ ! -f "$archive" ]; then
  mkdir -p "$(dirname "$archive")"
  curl -fL "https://codeload.github.com/0xShug0/audio.cpp/tar.gz/975302738d8145f6453e3495c211a92bdd645dce" -o "$archive"
fi
echo "2ccfb850b037767cbccaceaff87b20272d3f37b9f83a7ec80f9b7170804c538a  $archive" | shasum -a 256 --check
mkdir -p "$U"
if [ ! -x "$C" ]; then
  python3 -m pip install --target "$V/tools" cmake==4.5.1 ninja==1.13.2
fi
tar xzf "$archive" --strip-components 1 -C "$U"
cat >> "$U/CMakeLists.txt" <<'CMAKE'

# AniCanto Windows CPU backend reads the processor name with RegQueryValueExA.
if(WIN32 AND TARGET audiocpp)
    target_link_libraries(audiocpp PRIVATE advapi32)
endif()
CMAKE
case "$1" in
  win)
    export PATH="$R/.build/windows/xwin-cache:$PATH"
    bash scripts/ming_native/compile win audiocpp -DCMAKE_TOOLCHAIN_FILE="$R/.build/windows/xwin-cache/cmake/clang-cl/x86_64-pc-windows-msvc-toolchain.cmake" -DCMAKE_MSVC_RUNTIME_LIBRARY=MultiThreaded -DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY -DGGML_CPU_HAS_OPTIMIZED_V1=OFF -DCMAKE_SHARED_LINKER_FLAGS=advapi32.lib -DCMAKE_MT=/usr/bin/true
    echo "$V/win/bin/audiocpp.dll"
    ;;
  host) bash scripts/ming_native/compile host audiocpp ;;
  *) exit 2 ;;
esac

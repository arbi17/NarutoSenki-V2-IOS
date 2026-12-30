#!/bin/bash
# Builds an unsigned arm64 IPA. Needs macOS with Xcode, cmake, ninja and ffmpeg.
# Output: projects/NarutoSenki/proj.ios/out/NarutoSenki-unsigned.ipa
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
GAME="$HERE/.."
OUT="$HERE/out"
WORK="$HERE/build"
MIN_IOS=12.0
SDK="$(xcrun --sdk iphoneos --show-sdk-path)"
mkdir -p "$OUT" "$WORK"

# 1. LuaJIT: arm64, interpreter only (iOS does not allow JIT in normal apps)
LJ="$WORK/LuaJIT"
if [ ! -f "$LJ/src/libluajit.a" ]; then
  [ -d "$LJ" ] || git clone --depth 1 -b v2.1 https://github.com/LuaJIT/LuaJIT "$LJ"
  CLANG="$(xcrun --sdk iphoneos --find clang)"
  make -C "$LJ/src" -j"$(sysctl -n hw.ncpu)" libluajit.a \
    HOST_CC="clang" CROSS="$(dirname "$CLANG")/" STATIC_CC="clang" CC=clang \
    TARGET_AR="$(xcrun --sdk iphoneos --find ar) rcus" TARGET_STRIP=true \
    TARGET_FLAGS="-arch arm64 -isysroot $SDK -miphoneos-version-min=$MIN_IOS" \
    TARGET_SYS=iOS XCFLAGS="-DLUAJIT_DISABLE_JIT -DLUAJIT_ENABLE_GC64"
fi

# libwebp: only the arm64 part. Its position in the original file is not aligned the way Xcode 26 wants.
WEBP="$WORK/libwebp-arm64.a"
xcrun lipo "$HERE/../../../cocos2dx/platform/third_party/ios/libraries/libwebp.a" -thin arm64 -output "$WORK/libwebp-thin.a"
xcrun libtool -static -o "$WEBP" "$WORK/libwebp-thin.a"

# 2. Game
cmake -S "$HERE" -B "$WORK/cmake" -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_SYSTEM_NAME=iOS -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_SYSROOT=iphoneos \
  -DCMAKE_OSX_DEPLOYMENT_TARGET=$MIN_IOS -DCMAKE_MACOSX_BUNDLE=OFF -DLUAJIT_DIR="$LJ" -DWEBP_LIB="$WEBP"
cmake --build "$WORK/cmake" -- -k 0

# 3. Audio: the iOS audio engine cannot read .ogg. Originals are left untouched.
AUDIO="$WORK/audio"
(cd "$GAME/Resources" && find Audio -name '*.ogg') > "$WORK/audio.txt"
convert_one() {
  src="$1/$3"; base="$2/${3%.ogg}"
  case "$3" in Audio/Music/*) dst="$base.m4a";; *) dst="$base.caf";; esac
  [ -s "$dst" ] && return 0
  mkdir -p "$(dirname "$dst")"
  tmp="$(mktemp -t snd).wav"
  ffmpeg -nostdin -v error -y -i "$src" -c:a pcm_s16le "$tmp"
  case "$dst" in
    *.m4a) afconvert -f m4af -d aac -b 128000 "$tmp" "$dst" || afconvert -f m4af -d aac "$tmp" "$dst";;
    *) afconvert -f caff -d ima4 "$tmp" "$dst";;
  esac
  rm -f "$tmp"
}
export -f convert_one
tr '\n' '\0' < "$WORK/audio.txt" | xargs -0 -n1 -P"$(sysctl -n hw.ncpu)" bash -c 'convert_one "$0" "$1" "$2"' "$GAME/Resources" "$AUDIO"
echo "Audio converted: $(find "$AUDIO" -type f | wc -l) of $(wc -l < "$WORK/audio.txt")"

# 4. App bundle
APP="$WORK/Payload/NarutoSenki.app"
rm -rf "$WORK/Payload"; mkdir -p "$APP/res" "$APP/lua"
cp "$WORK/cmake/NarutoSenki" "$APP/"
xcrun --sdk iphoneos strip -x "$APP/NarutoSenki"
cp "$HERE/Info.plist" "$APP/Info.plist"
# Records which code this build came from; tools/check_ipa.py compares it.
plutil -insert SourceCommit -string "$(git -C "$HERE" rev-parse HEAD)" "$APP/Info.plist"
plutil -convert binary1 "$APP/Info.plist"
printf 'APPL????' > "$APP/PkgInfo"
cp "$HERE"/Icon-*.png "$APP/"
rsync -a --exclude '*.ogg' "$GAME/Resources/" "$APP/res/"
rsync -a "$AUDIO/" "$APP/res/"
rsync -a "$GAME/lua/" "$APP/lua/"

# 5. IPA
rm -f "$OUT/NarutoSenki-unsigned.ipa"
(cd "$WORK" && zip -qry "$OUT/NarutoSenki-unsigned.ipa" Payload)
lipo -info "$APP/NarutoSenki"
ls -lh "$OUT"

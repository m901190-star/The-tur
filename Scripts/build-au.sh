#!/usr/bin/env bash
#
#  Builds the Audio Unit, installs it, and validates it.
#
#  Run this from the repository root on a Mac:
#      ./Scripts/build-au.sh
#
#  Logic caches a component that fails validation and will not retry it, so
#  this validates before installing and refuses to install a failing build.

set -uo pipefail

BUILD_DIR=build-mac
LOG=$(mktemp -t pastel-build)
COMPONENTS="$HOME/Library/Audio/Plug-Ins/Components"

die()  { printf '\n\033[31m%s\033[0m\n' "$*" >&2; exit 1; }
step() { printf '\n\033[1m==> %s\033[0m\n' "$*"; }

[[ "$(uname)" == "Darwin" ]] || die "This builds an Audio Unit, so it needs macOS."
command -v cmake >/dev/null || die "cmake is not installed.  brew install cmake"
xcode-select -p >/dev/null 2>&1 || die "Xcode command line tools are missing.  xcode-select --install"

step "Configuring (JUCE is downloaded the first time, which takes a few minutes)"
cmake -B "$BUILD_DIR" -G Xcode >"$LOG" 2>&1 \
  || { tail -40 "$LOG"; die "Configure failed.  Full log: $LOG"; }

step "Building the Audio Unit"
if ! cmake --build "$BUILD_DIR" --config Release --target Pastel_AU >"$LOG" 2>&1; then
    printf '\n--- the errors ---\n'
    grep -E 'error:|Error:' "$LOG" | head -40
    die "Build failed.  Full log: $LOG"
fi

COMPONENT=$(find "$BUILD_DIR" -name 'Pastel.component' -maxdepth 6 -type d | head -1)
[[ -n "$COMPONENT" ]] || die "Built without errors but produced no component.  Log: $LOG"
step "Built $COMPONENT"

# auval only sees a component that is installed, so install it, validate, and
# take it straight back out again if it does not pass.
mkdir -p "$COMPONENTS"
INSTALLED="$COMPONENTS/Pastel.component"
HAD_PREVIOUS=no
[[ -d "$INSTALLED" ]] && HAD_PREVIOUS=yes

rm -rf "$INSTALLED"
cp -R "$COMPONENT" "$INSTALLED"

step "Validating with auval"
AUVAL_LOG=$(mktemp -t pastel-auval)
if auval -v aufx Pst1 Pstl >"$AUVAL_LOG" 2>&1; then
    printf '\n\033[32mPASS\033[0m — installed at %s\n' "$INSTALLED"
    printf 'Open Logic: Audio FX > Audio Units > Pastel Audio > Pastel\n'
    [[ "$HAD_PREVIOUS" == yes ]] && printf '\nLogic caches plugin scans; if it does not appear, quit and reopen it.\n'
    exit 0
fi

printf '\n--- auval output ---\n'
tail -60 "$AUVAL_LOG"
rm -rf "$INSTALLED"
printf '\n\033[31mFAILED\033[0m — the component was removed again, so Logic will not cache a broken scan.\n'
printf 'Full output: %s\n' "$AUVAL_LOG"
printf '\nSend the lines above back and they can be fixed.\n'
exit 1

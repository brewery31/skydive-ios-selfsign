#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -s Config/Local.xcconfig ]]; then
  echo "Create Config/Local.xcconfig using the example and set your team and bundle ID. See Docs/ClashMi-local.md." >&2
  exit 1
fi
if test -x .build/cargo/bin/rustup; then
  export CARGO_HOME="$PWD/.build/cargo" RUSTUP_HOME="$PWD/.build/rustup" PATH="$PWD/.build/cargo/bin:$PATH"
fi
export RUSTUP_TOOLCHAIN=1.95.0
python3 Scripts/bootstrap.py
bash Scripts/build-clash-device.sh
xcodegen generate --spec project.yml
xcodebuild -project CellUseDemo.xcodeproj -scheme CellUseDemo -configuration "${CONFIGURATION:-Release}" -destination 'generic/platform=iOS' -derivedDataPath .build/DerivedData -allowProvisioningUpdates -jobs 4 build

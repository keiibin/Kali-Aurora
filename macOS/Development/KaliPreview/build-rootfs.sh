#!/bin/bash
# Experimental userspace archive only. Never accept a block device or a mount point.
set -euo pipefail
if [[ $(uname -s) != "Linux" || $(uname -m) != "aarch64" ]] || (( EUID == 0 )); then
  echo "Requires an unprivileged user on an isolated native Linux ARM64 builder." >&2
  exit 1
fi
if (( $# < 2 || $# > 3 )); then
  echo "Usage: bash build-rootfs.sh minimal|xfce|gnome INDEX_CACHE [--userspace-only]" >&2
  exit 2
fi
mode=persistent
archive=candidate.tar
if (( $# == 3 )); then
  [[ $3 == "--userspace-only" ]] || exit 2
  mode=userspace
  archive=userspace-only.tar
fi
here=$(cd "$(dirname "$0")" && pwd)
cache=$(cd "$2" && pwd)
profile=$1
case "$profile" in
  minimal|xfce|gnome) ;;
  *) exit 2 ;;
esac
include=$(python3 -B "$here/rootfs.py" "$profile" --cache "$cache" --include)
for feed in kali aurora; do
  cmp "$cache/$feed.gpg" "/usr/share/keyrings/$feed-archive-keyring.gpg"
done
out=$(mktemp -d "$PWD/kali-$profile.XXXXXXXX")
python3 -B "$here/rootfs.py" "$profile" --cache "$cache" > "$out/seeds.json"
# APT must see the same signed releases as the planner, even if a mirror rotates.
export KALI_RELEASE_SHA AURORA_RELEASE_SHA
KALI_RELEASE_SHA=$(sha256sum "$cache/InRelease" | cut -d' ' -f1)
AURORA_RELEASE_SHA=$(sha256sum "$cache/aurora.InRelease" | cut -d' ' -f1)
options=(--mode=unshare --variant=important --architectures=arm64
  --include="$include" --aptopt='Acquire::Check-Valid-Until "true"')
mirrors=(
  "deb [signed-by=/usr/share/keyrings/kali-archive-keyring.gpg] https://archive.kali.org/kali kali-rolling main"
  "deb [signed-by=/usr/share/keyrings/aurora-archive-keyring.gpg] https://aurorasilicon.org/debian-aurora/testing/ aurora main"
)
mmdebstrap --simulate "${options[@]}" kali-rolling "$out/resolve.tar" "${mirrors[@]}"
mmdebstrap "${options[@]}" \
  --extract-hook='set -eu
    cd "$1/var/lib/apt/lists"
    for suite in kali-rolling aurora; do
      set -- *_dists_${suite}_InRelease
      test "$#" -eq 1
      expected=$KALI_RELEASE_SHA
      if test "$suite" = aurora; then expected=$AURORA_RELEASE_SHA; fi
      printf "%s  %s\n" "$expected" "$1" | sha256sum -c -
    done' \
  --customize-hook="upload $here/check-rootfs.sh /tmp/check-rootfs.sh" \
  --customize-hook="chroot \"\$1\" /bin/bash /tmp/check-rootfs.sh $profile $mode" \
  --customize-hook='rm -f "$1/tmp/check-rootfs.sh"' \
  kali-rolling "$out/$archive" "${mirrors[@]}"
cd "$out"
if [[ $mode == "userspace" ]]; then
  python3 -B "$here/check_userspace.py" "$archive" seeds.json > userspace.json
  sha256sum "$archive" seeds.json userspace.json > SHA256SUMS
else
  sha256sum "$archive" seeds.json > SHA256SUMS
fi
printf 'Experimental root archive only: %s/%s\n' "$out" "$archive"

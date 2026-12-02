#!/bin/bash

set -euo pipefail

: "${SUBMUX_VERSION:?SUBMUX_VERSION must be set}"

version="${SUBMUX_VERSION#v}"
binary="/submux/submux"

# Determine the release architecture.
case "$(uname -m)" in
x86_64)
  arch="amd64"
  ;;
aarch64 | arm64)
  arch="arm64"
  ;;
*)
  echo "Unsupported architecture: $(uname -m)" >&2
  exit 1
  ;;
esac

archive="submux_${version}_linux_${arch}.tar.gz"
checksums="submux_${version}_checksums.txt"
url="https://github.com/gi8lino/submux/releases/download/${SUBMUX_VERSION}"

# Prepare a temporary installation directory.
temporary="$(mktemp -d /submux/.install.XXXXXX)"
trap 'rm -rf "$temporary"' EXIT

cd "$temporary"

# Download the release archive and its checksums.
echo "Downloading submux $SUBMUX_VERSION ($arch)"

curl -fLsS --retry 3 "$url/$archive" -o "$archive"
curl -fLsS --retry 3 "$url/$checksums" -o "$checksums"

# Verify the checksum of the selected archive.
awk -v archive="$archive" '
  $2 == archive { print; found++ }
  END { if (found != 1) exit 1 }
' "$checksums" | sha256sum -c -

# Extract and verify the executable.
tar -xzf "$archive" submux
test -s submux
chmod 0755 submux

./submux --version >/dev/null

# Publish the executable after successful verification.
mv -f submux "$binary"

echo "submux $SUBMUX_VERSION installed"

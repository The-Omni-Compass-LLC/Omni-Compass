#!/usr/bin/env bash
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# The cache test rig: installs one cache server as shipped and prints the path of its binary on the last line. Omni never
# reads this file; it only gets the server running (tools/cache_selfwire_v28.py wires itself onto it).
#   bash scripts/cache_rig_install.sh dragonfly|valkey|redis|garnet DIR
set -euo pipefail
server="$1"; dir="${2:-$PWD/cache-rig}"; mkdir -p "$dir"
case "$server" in
  dragonfly)
    curl --fail --location --retry 3 --max-time 180 https://github.com/dragonflydb/dragonfly/releases/download/v2.2.0/dragonfly-x86_64.tar.gz -o "$dir/dragonfly.tar.gz"
    echo "532f86e3a6b6ba87bad41a2600640f7b589d627200a074a26da6da558bec11d8  $dir/dragonfly.tar.gz" | sha256sum -c - >&2
    tar -xzf "$dir/dragonfly.tar.gz" -C "$dir"; cp "$dir/dragonfly-x86_64" "$dir/dragonfly"
    "$dir/dragonfly" --version >&2; echo "$dir/dragonfly" ;;
  valkey|redis)
    pkg="${server}-server"
    sudo apt-get update -q >&2; sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q "$pkg" >&2
    sudo systemctl stop "$pkg" >&2 2>&1 || true; sudo systemctl disable "$pkg" >&2 2>&1 || true
    "$pkg" --version >&2; command -v "$pkg" ;;
  garnet)
    curl -fsSL --retry 3 https://dot.net/v1/dotnet-install.sh -o "$dir/dotnet-install.sh"
    bash "$dir/dotnet-install.sh" --channel 10.0 --install-dir "$dir/dotnet" >&2
    export DOTNET_ROOT="$dir/dotnet" PATH="$dir/dotnet:$PATH" DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
    git clone -q https://github.com/microsoft/garnet "$dir/garnet" >&2
    git -C "$dir/garnet" checkout -q 5d2fe0b2 >&2
    # the build treats one dependency's security advisory (GHSA-jhxf-6qff-p2jg, Microsoft.Bcl.Cryptography 10.0.2) as an
    # error; the audit is turned off for this build only, and that is recorded here
    (cd "$dir/garnet" && dotnet build -v q -nologo -p:NuGetAudit=false main/GarnetServer/GarnetServer.csproj -c Release -f net10.0 >&2)
    dotnet build-server shutdown >&2 || true
    bin="$dir/garnet/main/GarnetServer/bin/Release/net10.0/GarnetServer"
    printf '#!/usr/bin/env bash\nexport DOTNET_ROOT=%q\nexec %q "$@"\n' "$dir/dotnet" "$bin" > "$dir/garnet-server"; chmod +x "$dir/garnet-server"
    git -C "$dir/garnet" rev-parse HEAD >&2; echo "$dir/garnet-server" ;;
  *) echo "unknown server $server" >&2; exit 1 ;;
esac

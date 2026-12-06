#!/usr/bin/env bash
# Build the eSIM Profile Converter (from merged eSIM_DER_parsing).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT/app"
mkdir -p "$ROOT/bin"
go build -o "$ROOT/bin/esim_profile_converter" .
echo "Built $ROOT/bin/esim_profile_converter"
echo "Example:"
echo "  $ROOT/bin/esim_profile_converter -cli -i $ROOT/samples/TS48_BERTLV_SUCI.der -o /tmp/out.json -mode export -format json"

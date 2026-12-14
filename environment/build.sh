#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
base=ghcr.io/arx-lab/deeppcb-base:kicad10.0.8
digest=sha256:7d96b90407656d98ecd4fad650f773f71887ecf790a57be4f7b503963eaf078d
export DOCKER_DEFAULT_PLATFORM=linux/amd64
source_build=false
if [[ ${1:-} == --from-source ]]; then
    source_build=true
    shift
fi
if [[ $# -eq 0 ]]; then set -- claude codex grok; fi
for t in "$@"; do
    case "$t" in
        claude|codex|grok) ;;
        *) echo "Usage: environment/build.sh [--from-source] [claude|codex|grok ...]" >&2; exit 1 ;;
    esac
done
if "$source_build"; then
    docker build -f "$here/Dockerfile.base" -t "$base" "$here"
else
    docker pull "${base%:*}@$digest"
    docker tag "${base%:*}@$digest" "$base"
fi
for t in "$@"; do
    case "$t" in
        claude) tag=2.1.334 ;;
        codex) tag=0.177.3 ;;
        grok) tag=1.0.104 ;;
    esac
    docker build --build-arg "BASE=$base" -t "deeppcb-$t:$tag" -f "$here/Dockerfile.$t" "$here"
done

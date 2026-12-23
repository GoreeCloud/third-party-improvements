#!/usr/bin/env bash
# Build the hardened OpenCloud image from pinned sources. Needs Docker, Git, curl and network access.
# usage: OpenCloud/build.sh EMPTY_FOLDER IMAGE_NAME
# It never touches a running server. Test the image on a copy of your data before you use it.
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
work=$(realpath -m "$1") image=$2
version=9.1.2 revision=0cb3d0a98f89af18cb05af1938a1f1ee31333873
jose=be2f6548701d4ba561cd61c7d4a2f1289b66c273
web=v8.2.4 web_sha256=26eadf98a69d2705ffd7a459870ad1d06883b6a72dc8e362363eaa002017f2df
go_image=golang:1.26.12-bookworm@sha256:d82c8c8dab5c865232fec0667bc1d1e7796800739ec1cac0c9ba88dd744adeb0
node_image=node:24-bookworm-slim@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202

python3 "$repo/tools/validate.py"
mkdir -p "$work"
[ -z "$(ls -A "$work")" ] || { echo "the folder is not empty" >&2; exit 1; }
cd "$work"
fetch() { git init -q "$1"; git -C "$1" fetch -q --depth 1 "$2" "$3"; git -C "$1" checkout -q FETCH_HEAD; test "$(git -C "$1" rev-parse HEAD)" = "$3"; }
fetch src https://github.com/opencloud-eu/opencloud.git "$revision"
fetch jose https://github.com/go-jose/go-jose.git "$jose"
for p in "$repo"/go-jose/patches/*.patch; do git -C jose apply --index "$p"; done
for p in "$repo"/OpenCloud/patches/*.patch; do git -C src apply --index "$p"; done
mkdir -p src/third_party/go-jose-v3 cache home out image
git -C jose archive "$(git -C jose write-tree)" | tar x -C src/third_party/go-jose-v3

curl -sSfL -o web.tar.gz "https://github.com/opencloud-eu/web/releases/download/$web/web.tar.gz"
echo "$web_sha256  web.tar.gz" | sha256sum -c -
tar xzf web.tar.gz -C src/services/web/assets/core/

user="$(id -u):$(id -g)"
docker run --rm -u "$user" -e HOME=/h -e CI=true -e COREPACK_ENABLE_DOWNLOAD_PROMPT=0 -v "$work/home:/h" -v "$work/src:/s" -w /s/services/idp "$node_image" sh -ec '
  corepack pnpm install --frozen-lockfile
  corepack pnpm build
  cp src/images/favicon.svg src/images/icon-lilac.svg assets/identifier/static/
  rm -f assets/identifier/static/favicon.ico'

go() { docker run --rm -u "$user" -e HOME=/h -e GOFLAGS=-mod=mod -e GOTOOLCHAIN=local -e GOCACHE=/c/go -e GOMODCACHE=/c/mod \
  -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e "GIT_CONFIG_VALUE_0=*" \
  -v "$work/home:/h" -v "$work/cache:/c" -v "$work/src:/s" -v "$work/out:/out" -w /s "$go_image" "$@"; }
(cd src && cp go.mod ../go.mod.pinned && cp go.sum ../go.sum.pinned)
go make -C opencloud release-linux-docker-amd64 DIST=/out VERSION="v$version" EDITION=stable
cmp src/go.mod go.mod.pinned
cmp src/go.sum go.sum.pinned

cp out/binaries/opencloud-linux-amd64 image/opencloud
cp "$repo/OpenCloud/Dockerfile" image/
docker build -q --pull --provenance=false --build-arg VERSION="$version-goreecloud-hardened" --build-arg REVISION="$revision" -t "$image" image
# The command also looks for a running server and then fails, so only its text counts.
built=$(docker run --rm --network none --entrypoint opencloud "$image" version 2>/dev/null || true)
case "$built" in *"Version: $version"*) echo "built $image" ;; *) echo "the image does not work" >&2; exit 1 ;; esac

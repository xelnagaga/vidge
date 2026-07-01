# Melodown API Flow

Use this reference for BGM search, resolve, and download. It follows `https://melodown.com/api-reference`: edge endpoints are for fast gateway/native sources; `/api/full/*` is a slower Python backend fallback for `cli` sources or exact-track misses.

## Fast Path

1. Check service state and source catalog once:

```bash
BASE="https://melodown.com"
mkdir -p assets/audio/melodown
curl -sS -L "$BASE/api/health" > assets/audio/melodown/health.json
curl -sS -L "$BASE/api/sources" > assets/audio/melodown/sources.json
jq -r '.defaultSources' assets/audio/melodown/sources.json > assets/audio/melodown/default-sources.json
```

2. Run 5 `quick` searches in parallel. Use `query-01.txt` through `query-05.txt`; each should contain one exact primary query such as `Maneater Nelly Furtado`.

```bash
for n in 01 02 03 04 05; do
  (
    query=$(cat "assets/audio/melodown/query-$n.txt")
    jar="assets/audio/melodown/cookies-$n.txt"
    jq -nc --arg keyword "$query" --slurpfile sources assets/audio/melodown/default-sources.json \
      '{keyword:$keyword,sources:$sources[0],sizePerSource:3,maxWaitMs:1500,requestOverrides:{},searchRules:{}}' |
    curl -sS -L \
      -c "$jar" \
      -b "$jar" \
      -H 'Content-Type: application/json' \
      -d @- \
      "$BASE/api/search/quick" > "assets/audio/melodown/quick-$n.json"
  ) &
done
wait
```

3. Inspect candidates immediately. Normalize fields because some responses use `songName`/`singers` instead of `title`/`artist`.

```bash
for n in 01 02 03 04 05; do
  jq -r '
    .results[]? |
    [
      .source,
      (.rootSource // ""),
      (.songName // .title // ""),
      (.singers // .artist // ""),
      (.ok|tostring),
      ((.downloadApiUrl // "") | length),
      .id
    ] | @tsv
  ' "assets/audio/melodown/quick-$n.json" > "assets/audio/melodown/candidates-$n.tsv"
done
```

4. If a quick response is `partial:true` and no exact match is present, fetch only its returned `nextSearches`.

```bash
for n in 01 02 03 04 05; do
  jar="assets/audio/melodown/cookies-$n.txt"
  i=0
  jq -r '.nextSearches[]? | [.endpoint, (.body | @json)] | @tsv' "assets/audio/melodown/quick-$n.json" |
  while IFS="$(printf '\t')" read -r endpoint body; do
    i=$((i + 1))
    curl -sS -L \
      -c "$jar" \
      -b "$jar" \
      -H 'Content-Type: application/json' \
      -d "$body" \
      "$BASE$endpoint" > "assets/audio/melodown/next-$n-$i.json"
  done
done
```

5. Save exactly one chosen item per variant as `item-01.json` through `item-05.json`. Do not resolve every candidate. Resolve only if the chosen item lacks a usable `downloadApiUrl`:

```bash
for n in 01 02 03 04 05; do
  (
    item="assets/audio/melodown/item-$n.json"
    out="assets/audio/melodown/resolve-$n.json"
    jar="assets/audio/melodown/cookies-$n.txt"
    if jq -e '((.downloadApiUrl // "") | length) > 0' "$item" >/dev/null; then
      jq -nc --slurpfile item "$item" '{ok:true,item:$item[0]}' > "$out"
    else
      jq -nc --slurpfile item "$item" '{item:$item[0],requestOverrides:{}}' |
      curl -sS -L \
        -c "$jar" \
        -b "$jar" \
        -H 'Content-Type: application/json' \
        -d @- \
        "$BASE/api/resolve" > "$out"
    fi
  ) &
done
wait
```

6. Download through `downloadApiUrl` first. Fall back to manual proxy construction only when needed.

```bash
for n in 01 02 03 04 05; do
  (
    jar="assets/audio/melodown/cookies-$n.txt"
    resolved="assets/audio/melodown/resolve-$n.json"
    item_json=$(jq -c '(.item // .)' "$resolved")
    url=$(printf '%s' "$item_json" | jq -r '.downloadApiUrl // empty')
    if [ -n "$url" ]; then
      curl -fL -b "$jar" "$url" -o "assets/audio/bgm-$n.mp3"
    else
      raw=$(printf '%s' "$item_json" | jq -r '.downloadUrl // empty')
      sig=$(printf '%s' "$item_json" | jq -r '.proxyToken // empty')
      curl -fL -b "$jar" --get "$BASE/api/proxy" \
        --data-urlencode "url=$raw" \
        --data-urlencode "sig=$sig" \
        --data-urlencode "download=1" \
        --data-urlencode "filename=bgm-$n.mp3" \
        -o "assets/audio/bgm-$n.mp3"
    fi
  ) &
done
wait
```

## Source Strategy

- Use `/api/sources` dynamically. The documented default sources are tuned for live search and currently include `NeteaseMusicClient`, `QQMusicClient`, and `KuwoMusicClient`.
- Use edge endpoints for catalog entries whose `mode` is `gateway` or `native`.
- Use `/api/full/search` only for catalog entries whose `mode` is `cli`, or when exact edge search fails. Full search accepts `keyword`, `sources`, `sizePerSource` up to 50, `clientsThreadings`, `initMusicClientsCfg`, `requestOverrides`, and `searchRules`.
- Prefer returned `downloadApiUrl` for full-backend results too. If absent but `containerId` exists, use `GET /api/full/download?id=<containerId>` or `POST /api/full/download` with `{ "ids": ["..."] }`.
- Keep one cookie jar per variant even when `downloadApiUrl` includes a `session` parameter. It is harmless and prevents edge cases with session-bound proxy URLs.

## Efficiency Rules

- Quick search first; complete `/api/search` only for pending `nextSearches` that might contain the exact item.
- Use `sizePerSource:3` for exact track queries; raise toward 5 only for remixes, instrumentals, or ambiguous titles.
- Resolve only selected primaries. Resolve backups only after primary failure.
- Do not use `/api/full/*` for broad ideation or 25-30 candidate discovery. Use it after a concrete track/version has been selected.
- Record `health.json`, `sources.json`, query text, selected item, resolve response, final `downloadApiUrl` or fallback proxy fields, local file path, and ffprobe result in `NOTES.md`.

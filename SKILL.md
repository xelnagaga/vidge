---
name: vidge
description: Use when the user gives an Etsy listing URL and asks to create or render TikTok/Instagram product ad videos, shopping reels, profile covers, English Instagram captions/hashtags, HyperFrames output, final videos, or NOTES.md.
---

# Vidge

## Core Rules

- Use HyperFrames as the renderer. Also load the `hyperframes`, `product-launch-video`, `hyperframes-core`, and `hyperframes-cli` skills as needed.
- Do not pause for approval when the user asks for direct rendering.
- This direct-render rule overrides approval or review gates from `product-launch-video` or any other loaded skill. For direct-render vidge work, still write `NOTES.md`, validate, snapshot, QC, and fix obvious issues, then render immediately without asking the user to approve the storyboard, preview, snapshots, or final render.
- Keep all on-video text English only.
- Do not mention prices, discounts, percentages, coupon amounts, or money in video copy.
- Do not put standalone digits, numbered sequence labels, countdowns, list counts, variant ids, or step/tip numbers in on-video copy or cover text. Avoid text such as `1`, `01`, `1/5`, `#1`, `No. 1`, `Step 1`, `Tip 1`, or `3 ways`; rewrite as compact unnumbered phrases. Internal filenames, variant ids, timing notes, and `NOTES.md` headings may still use numbers.
- By default, output the existing 5 distinct music-led ads plus 1 additional, separately edited English product-introduction voiceover ad: 6 videos total. Keep the first 5 concepts and deliverables; the narration ad is variant `06`.
- If the user explicitly specifies a different final total, honor that total and include one narrated product-introduction variant unless the user explicitly requests no narration or an incompatible format. Adapt all per-variant work and commands to the requested total; the narration variant is last.
- Each variant must use a different BGM, structure, lead selling point, target buyer/use case, purchase reason, opening hook, visual style, and text/font style.
- For the 5 music-led ads, BGM is the spine of the edit. For the narration ad, select BGM before editing, but let the finished spoken audio and its word timings drive the picture; music supports the voice.
- Use a BGM-first gate per variant: compare candidates, choose 6 distinct songs by default, then choose the best 15-18s section inside each song. Do not build the edits until this is recorded in `NOTES.md`.
- For each selected BGM, record why it matches that variant's selling point, buyer, use case, and first-3-second hook. Reject BGM mismatch that only matches a generic mood.
- Generate the additional ad's English narration with BreezeBlue, using a suitable auditioned voice from its voice library, expressive English audio tags, and word timestamps. Read `references/breezeblue-voiceover.md` for the complete workflow. Never print or commit credentials.
- Unless the user explicitly asks otherwise, do not filter for copyright or royalty-free status; optimize for strong rhythm, fast hooks, and conversion.
- Prefer BGM with clear downbeats, drops, runway/try-on/transformation energy, or festival/rave momentum. Avoid slow ambient fairy music when the goal is shopping conversion.
- Use the `https://melodown.com` HTTP API to search, resolve, and download selected BGM MP3s. Do not use browser-based music mirrors or ad hoc MP3-search sites for BGM sourcing unless the user explicitly asks for a different source.
- For Melodown API calls, use `references/melodown-api.md`; it contains the current quick-search, `downloadApiUrl`, and full-backend fallback flow.
- Do not reuse local MP3s from previous Etsy ad projects unless the user explicitly asks for reuse. For each new listing, search/download fresh BGM files and record the new source in `NOTES.md`.
- Reuse BGM judgment, not BGM files: consult `references/bgm-library.md` when helpful, but still download fresh MP3s for each listing.
- Open the Etsy listing in the user's already-installed local Google Chrome for media extraction; use that real Chrome profile, rendered page state, extensions, cookies, and network requests before any fallback. Do not launch a fresh Chromium/browser profile for Etsy media capture unless the user explicitly asks.
- If the rendered local Chrome page shows a video/play icon, treat listing video as present. Download the real `.mp4` video file or files from local Chrome network/page state and cut listing video footage into every variant. Do not render or deliver all-photo variants while a visible listing video is present unless local Chrome cannot load/play the listing video after retrying and the reason is recorded in `NOTES.md`.
- If the listing contains multiple playable videos, treat them as a required video set. Download every usable real `.mp4`, number them consistently, and intercut footage from multiple distinct listing videos in every final variant unless only one video remains usable after documented retries. Do not use only the first, longest, cleanest, or easiest-to-download video when more usable listing videos exist.
- Create a click-worthy Instagram profile cover; never rely on the accidental first frame.
- Keep the product dominant. Text is secondary, compact, and placed per shot in available negative space; do not use one fixed lower band or full-width black text blocks.
- Treat Meta/Facebook/Instagram Stories and Reels safe-zone guardrails as a hard text constraint. For every 1080x1920 output, reserve the top 320px for profile/header UI and the bottom 420px for CTA/link UI. Keep all readable text, captions, sticker words, badges, logo/shop-name lockups, and video CTA copy fully inside `x=90..990` and `y=320..1500`; preferred text placement is `y=380..1420`. Product media and non-text motion may be full bleed, but readable words must never enter the unsafe top or bottom bands at any keyframe.
- Do not render bottom CTA buttons, lower-third text bands, or `Shop now` style overlays inside the video. If CTA copy is needed, use one compact line in the middle-safe area or rely on the platform CTA button.
- Preserve the original color of listing images and videos. Do not add full-frame color overlays, LUT-style grading, blend layers, or background-removal treatments that change the product media's overall tone.
- Decorative graphics, text, shadows, borders, flashes, and motion are allowed, but they must not recolor the whole frame or make the product media look different from the source assets.
- Output `outputs/final-01.mp4` through `outputs/final-06.mp4` by default as H.264, 1080x1920, 30fps, 15-18 seconds.
- Produce English Instagram post copy per variant: one caption plus 8-15 product-specific hashtags, with no prices, discounts, percentages, coupon amounts, or money.

## Workflow

1. Extract the Etsy listing URL. If it is still `{url}` or missing, ask for the real URL.
2. Create a project folder named `etsy-ins-ad-<listing-id>` unless the user explicitly gives another name.
   - Create `outputs/` and record the actual variant IDs, one per line, in `outputs/variant-ids.txt`; use `01` through `06` by default. For example, the default is `printf '%s\n' 01 02 03 04 05 06 > outputs/variant-ids.txt`. All per-variant instructions and commands below apply to those IDs. When the user explicitly requests a different total, create exactly that many IDs and make the narrated variant the last ID, subject to the user's format constraints.
3. Run setup only when needed; avoid repeated network initialization when HyperFrames already exists:

```bash
if ! npx --no-install hyperframes --version >/dev/null 2>&1; then
  npx skills add heygen-com/hyperframes
fi

if [ ! -f "<project>/package.json" ]; then
  npx hyperframes init <project> --non-interactive --example blank
fi
```

4. Scrape real listing media, not thumbnails:
   - Open the listing URL in the user's already-installed local Google Chrome first. Use `chrome:control-chrome`; do not use a new Playwright/Chromium profile for Etsy capture unless the user explicitly asks.
   - Inspect local Chrome's rendered DOM, visible media tiles, `<video>` elements, performance/network entries, blob/currentSrc values, and extension-accessible page state from the live page.
   - Keep full-size product display images, model/use images, detail closeups, and product videos.
   - Download product videos before images. If the listing visibly has a play icon or video tile, save the real `.mp4` video file or files and use listing video footage in every variant unless it is unusable.
   - When multiple video/play tiles, carousel videos, variant videos, or shop/listing videos are visible or discoverable from the rendered page state, download all usable real `.mp4` files before moving on to still images. Save them as `assets/source/product-video-01.mp4`, `assets/source/product-video-02.mp4`, and so on; avoid collapsing them into one generic `product-video.mp4`.
   - If the visible video URL is hidden behind a blob/player, click/play it in local Chrome and capture the request URL from performance/network state; retry from the shop tile and the listing page before falling back.
   - Do not accept thumbnails, poster images, screenshots, or still frames as a substitute for listing video when a video is visible.
   - Create a video inventory in `NOTES.md` with each detected video tile/source, local filename, duration, visual content, quality, keep/drop decision, and retry reason for any missing or unusable video.
   - If 2 or more usable listing videos are found, make a video coverage plan in `NOTES.md`: every final variant must include at least 2 distinct listing videos, and the full ad set must include every usable listing video at least once. If a video is too redundant, damaged, or too short to use, record the concrete reason instead of silently dropping it.
   - Drop care instructions, size charts, measurement guides, policy images, and unrelated graphics.
   - Etsy image URLs should generally be `il_fullxfull...jpg`; product videos should be actual `.mp4` files.
   - If CDN video download stalls with `curl`, retry with `ffmpeg -i <url> -c copy`.

5. Analyze the listing into a card for each variant before choosing BGM:
   - Use listing title, description, tags, visible reviews, media, product details, and visual context.
   - Each card must include: variant id (`01`-`06` by default), lead selling point, target buyer, use scenario, purchase reason, product assets to feature, listing video moments to use, opening hook visual, English hook copy, structure, visual style, text/font style, and BGM direction.
   - For the additional narration card, also identify the spoken story, supporting product evidence, intended voice character, and a narration-led editing treatment distinct from the other variants.
   - When multiple usable listing videos exist, `listing video moments to use` must name the specific source videos and time ranges or visual moments that will be intercut for that variant. Do not write vague plans such as `use listing video` when multiple source videos exist.
   - Keep hook copy and all planned on-video phrases unnumbered. Do not write count hooks, sequence hooks, or labels such as `Look 1`, `01`, `3 ways`, or `Tip #1`.
   - No two cards may share the same lead selling point, target buyer/use scenario, purchase reason, structure, BGM lane, visual style, or text/font style.
   - Structure pool: action-first reveal, problem-to-solution, closeup craft/detail, lifestyle/use-case, gift/occasion, contrast/unexpected, transformation, POV/social identity, narrated product demonstration. Pick distinct structures that fit the listing.
   - Style pool: premium editorial, bold street/festival, warm handmade, playful pop/sticker, clean catalog, vintage scrapbook, sleek trend reel. Pick distinct styles that fit the product.
   - Font style pool: elegant serif, bold condensed sans, soft rounded sans, typewriter/vintage, handwritten accent, minimal all-caps. Use CSS font stacks and styling; do not add a font dependency just for variety.

6. Choose conversion-first BGMs before building:
   - Identify the product's visual category, distinct buying triggers, and a concrete song choice for every variant, not just moods.
   - First consult `references/bgm-library.md` for reusable track judgment by product category, energy, and use case. This library may seed candidates and reduce search, but it must not be used to copy local MP3s.
   - Use 2-3 broad web/social searches to gather at least 25 candidate songs with strong rhythm and fast hooks; use 30 if the product tone is not obvious. Do not search one candidate at a time unless filling a specific gap. Favor fashion haul, GRWM, runway, festival, transformation, bass drop, or confident reveal energy.
   - Make a candidate scorecard in `NOTES.md`: variant id, track, artist, candidate source (`library` or search query), best moment, beat strength, hook speed, product fit, selling-point fit, buyer/use-case fit, first-3-second hook fit, conversion fit, and keep/drop reason.
   - For fairycore/festival/fashion accessories, target the energy of tracks like `The Heavy - How You Like Me Now`, `Yeah Yeah Yeahs - Heads Will Roll (A-Trak Remix)`, `Nelly Furtado - Maneater`, `Lady Gaga - Government Hooker`, or `Azealia Banks - 212 Instrumental`. These are examples of direction; still choose what best fits the actual product.
   - Pick a distinct primary BGM and 1 backup per variant only after comparing the scorecard. The narrated variant's music must support both the product and intelligible speech. Record exact track name, artist, reason, and intended edit moment in `NOTES.md`.

7. Download the selected BGM MP3s with the Melodown API:
   - Read `references/melodown-api.md` before calling Melodown. Production base URL is `https://melodown.com`; POST requests use `Content-Type: application/json`; `/api/search/stream` returns NDJSON.
   - Create `assets/audio/melodown/query-01.txt` through `query-06.txt` by default with the exact primary track queries. Only add backup query files when a primary search, resolve, or download fails.
   - Use `POST /api/search/quick` with the current `/api/sources` `defaultSources` first. Inspect the first useful source batch immediately; only call returned `nextSearches` when the first batch does not contain a strong exact match.
   - Keep one cookie jar per variant when running jobs in parallel because proxy tokens can be session-bound. Never share one `cookies.txt` across background jobs.
   - Save the exact chosen search items as `assets/audio/melodown/item-01.json` through `item-06.json` by default. Resolve only the chosen primary item, not every candidate. Resolve backups only when the primary fails.
   - Download with the returned `downloadApiUrl` first; it already includes signed proxy details and is faster and less error-prone than manually building `/api/proxy`. Build `/api/proxy?url=...&sig=...` only when `downloadApiUrl` is absent.
   - Use `/api/full/search` or `/api/full/download` only as fallback for sources whose `/api/sources` catalog `mode` is `cli`, or when edge search cannot find the exact selected version/remix. Do not use the full Python backend for the initial broad candidate search.
   - Save files as `assets/audio/bgm-01.mp3` through `assets/audio/bgm-06.mp3` by default.
   - Do not satisfy this step by copying `assets/audio/bgm-*.mp3` from another local project unless the user explicitly requested reuse.
   - If Melodown cannot resolve a usable MP3 for the exact primary track, retry with alternate query spellings, edge-capable gateway/native sources from `/api/sources`, then the variant's backup BGM, then full-backend exact search. If primary and backup both fail, choose a new backup song and repeat through Melodown instead of switching to unrelated MP3-search sites.
   - Verify every file is real audio before editing:

```bash
xargs -I{} -P 5 bash -c \
  'ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name -of default=nw=1 "assets/audio/bgm-$1.mp3" > "assets/audio/bgm-$1.ffprobe.txt"' _ {} \
  < outputs/variant-ids.txt
```

   - If the MP3 is missing, silent, corrupted, or the wrong version, use a backup BGM and repeat. Do not render with placeholder audio.
   - Record Melodown API source/client, search query, chosen item title/artist/source id, whether `/api/resolve` was needed, proxy/direct download URL if discoverable, local file path, and verification result for every variant in `NOTES.md`.

8. Beat-map each BGM before editing:
   - Find the best 15-18s section inside each chosen BGM. Do not default to the song intro unless it is the strongest conversion segment.
   - Record exact in/out timestamps for each selected section, plus why that section beats the other available hooks/drops/choruses.
   - Create a simple beat map per variant in `NOTES.md` with at least: section in/out, first hit/drop, major cut points, product-detail beats, text reveal beats, and CTA beat.
   - If a beat/BPM tool is already installed, use it. Otherwise, listen and scrub the waveform; do not add a new dependency just for BPM.
   - Optional waveform helper:

```bash
xargs -I{} -P 5 bash -c \
  'ffmpeg -y -i "assets/audio/bgm-$1.mp3" -filter_complex "showwavespic=s=1080x240" "assets/audio/bgm-$1-waveform.png"' _ {} \
  < outputs/variant-ids.txt
```

8a. Produce and time the additional narrated product introduction:
   - Read `references/breezeblue-voiceover.md`. First write a concise, natural English script for a US/European audience from verified listing facts; plan an expressive performance and insert relevant official English audio tags in the spoken text.
   - Search and audition suitable English voices from BreezeBlue's voice library, select one for the actual script and product style, and generate the finished narration with BreezeBlue's timestamped TTS API. Save the tagged script, performance direction, voice ID, audio and word timings in the project. Do not expose the API key.
   - Listen to the generated audio and revise the script or performance when needed. Map each phrase and product claim to matching footage and the actual word timestamps, then edit picture, captions, transitions and BGM against the finished narration. Regenerate and retime if the script changes; never pretend estimated timings are the actual audio.
   - Give this variant a distinct spoken product-demo treatment using techniques such as J/L audio cuts, semantic match cuts, punch-ins, and word-timed captions. Mix its separate BGM under the voice, with ducking where needed, and inspect the final mix for intelligibility.
   - If BreezeBlue is unavailable, credentials fail, or valid narration cannot be generated, keep working on the other deliverables but do not claim the narrated variant is complete or silently substitute another provider. Record the blocked variant and cause; leave its planned ID in `outputs/variant-ids.txt` but exclude it from the renderable IDs in step 12.

9. Choose creative direction and write `NOTES.md` before building:
   - For each variant, choose product tone: cute/playful, premium, warm/healing, vintage, or trendy/cool.
   - For each variant, choose hook mode: action-first, contrast/unexpected, or specific-curiosity.
   - Record the concrete English opening visual and copy for every variant. The first 3 seconds must lead with different selling points.
   - Record all on-video copy as short unnumbered phrases. Do not use numeric ranking, countdown, carousel, chapter, or list language in any visible text.
   - Record kept/dropped asset rationale.
   - Write `Instagram caption` and `Instagram hashtags` per variant in `NOTES.md`; match the product tone, video hook, and CTA, and avoid generic-only tags like `#viral` or `#fyp`.

10. Plan covers and adaptive text layout:
   - Compare at least 5 cover directions from product images or video frames. Record source, crop, product size, text/no-text choice, and keep/drop reason in `NOTES.md`.
   - Output `outputs/cover-01.jpg` through `outputs/cover-06.jpg` by default at 1080x1920. Each cover should match its variant hook and work in an Instagram profile grid: product large, instantly readable, intriguing, and not buried under text.
   - Prefer model/use frames for wearable products; otherwise use the strongest clean closeup, texture, silhouette, or before/after reveal.
   - Do not use care instructions, size charts, policy images, black title cards, or text-heavy frames as the cover.
   - Use no cover text or one short unnumbered phrase only. No black text band on the cover.
   - Make a text placement map in `NOTES.md`: for each variant scene, place text in that shot's negative space based on the product angle/crop. Use different positions when the product moves.
   - The text placement map must include a Meta safe-zone pass for every visible phrase: scene/time, phrase, intended `x,y,w,h` or anchor plus max width, and confirmation that the full rendered text box stays inside `x=90..990` and `y=320..1500` throughout its animation. If the only usable negative space is in the top 320px or bottom 420px, use no text for that shot.
   - Covers that include text must use the same safe-zone bounds; otherwise prefer no cover text. Never place cover text near the top profile area or bottom CTA area.
   - Keep text area compact, usually under 20% of the frame. Use no panel, subtle shadow/outline, or a light translucent blur; avoid solid black rectangles.

11. Build the HyperFrames compositions:
   - Use shared source assets and create `variants/01` through `variants/06` by default with one `index.html` per variant.
   - From variant HTML, reference shared root assets with paths that actually resolve, usually `../../assets/...`.
   - Root duration: 17s by default.
   - Use `assets/audio/bgm-01.mp3` through `assets/audio/bgm-06.mp3` by default as the variant soundtracks. Add the separate finished BreezeBlue narration audio to the narration variant.
   - Give each variant its own visual treatment and typography treatment from the variant card: layout rhythm, text position, font stack, weight, case, outline/shadow, accent shape, and caption motion should not all match another variant.
   - Create `outputs/` if needed and keep every visible on-video and cover phrase in `outputs/video-copy.txt`, one phrase per line, before rendering. This file is the text audit source of truth and must not include standalone digits or numeric sequence labels.
   - Define reusable safe-zone CSS variables or constants in every variant: left `90px`, right `90px`, top `320px`, bottom `420px`, text max width `900px`, and safe bottom edge `1500px`. Clamp or position text containers against these values instead of anchoring to viewport top/bottom.
   - Add `data-safe-text` to every HTML element that renders readable words, including hooks, benefits, stickers, shop names, CTA phrases, badges, and cover text if generated from HTML. Text animations must keep the full bounding box inside the safe rectangle at start, middle, and end; do not slide text in from or out through the top or bottom guardrail.
   - Use listing video footage prominently when available, ideally in the first 8 seconds or the 0:08-0:13 groove/drop section. Recut, crop, speed-ramp, or loop it differently per variant.
   - When 2 or more usable listing videos exist, every variant must visibly mix at least 2 distinct source videos with beat-aligned cuts, split-screen, quick alternation, match cuts, or another intentional recut structure. Do not satisfy the requirement by using a single video plus still images, by hiding a second video under text, or by using another video only as a static poster frame.
   - When more usable listing videos exist than fit naturally in one variant, distribute them across the variants and maintain the `NOTES.md` coverage plan so every usable video appears at least once in the final ad set.
   - Keep source media color-neutral: no root-level tint layer, no scene-wide color overlay, no blend-mode wash, and no keying/background removal solely to impose a theme color.
   - If source photos have hard black or white studio backgrounds, keep them unless the user explicitly asks for cutouts or background replacement.
   - For the music-led variants, use the following timing template; for the narration-led variant, adapt shots to the actual speech and word timings instead of forcing speech into these beats.
   - 0:00-0:02: start on the strongest downbeat or 0.3s before the drop, dynamic/action first frame, English hook within 0.3s, white flash/zoom accent on the first beat. The hook benefit must differ across all variants.
   - 0:02-0:08: beat-synced product/detail cuts, usually 0.7-1.3s each, English benefit copy, light zoom/pan.
   - 0:08-0:13: product video or strongest use image on the groove/drop, minimal copy.
   - 0:13-0:17/18: CTA lands on a clear beat, but it must stay inside the safe rectangle, usually around the middle-lower safe area above `y=1350`. Use shop name plus non-price CTA such as `Made to stand out`, `Grab yours now`, and `Tap link in bio to shop`, or omit video CTA text and rely on the platform CTA when the product fills the safe area.
   - Align scene changes, flash accents, zoom punches, and text reveals to each variant beat map. Do not use random evenly spaced cuts when the BGM has clear beats.
   - Use quick cuts plus subtle zooms. Do not mix CSS transitions with shader transitions.
   - Re-encode source videos with short keyframes if HyperFrames warns about sparse keyframes:

```bash
ffmpeg -y -i assets/source/product-video.mp4 -c:v libx264 -r 30 -g 30 -keyint_min 30 -pix_fmt yuv420p -movflags +faststart -an assets/source/product-video-keyed.mp4
```

12. Validate and render with bounded parallelism:
   - Write `outputs/renderable-ids.txt` with the IDs that have complete, validated media and audio. Normally this is a copy of `outputs/variant-ids.txt`; if the narrated variant is blocked, exclude its ID, record why in `NOTES.md`, and continue with the ready variants. Never create a silent or placeholder narration to make the list pass.
   - Before setting parallelism above 1, run or observe one render in Activity Monitor, `top`, or `htop`. If one render only uses about 30-50% of available CPU/GPU, use `PARALLEL_RENDER_JOBS=2` or `3`; if one render already saturates the machine, keep `PARALLEL_RENDER_JOBS=1` and investigate hardware encoding instead.
   - If HyperFrames exposes ffmpeg encoder options, check available hardware encoders with `ffmpeg -hide_banner -encoders | rg 'h264_(videotoolbox|nvenc|qsv|vaapi)'` and `npx hyperframes render --help | rg -i 'encoder|codec|ffmpeg|hardware|videotoolbox|nvenc|qsv|vaapi'`. Use a hardware H.264 encoder only when you can keep the same resolution, fps, quality/bitrate target, and H.264 output contract.
   - For direct-render vidge requests, snapshots and contact sheets are QC aids, not user approval gates. Fix objective failures and continue to render without pausing for approval.
   - Generate 3 QC snapshots first: hook, mid/drop product moment, and CTA. If automated checks fail or the edit feels uncertain, rerun expanded snapshots with `--at 1,3,5,7,10,15`.
   - Before final render, run a DOM safe-zone audit at 1080x1920 for each renderable variant. Use Playwright, Chrome, or an equivalent browser-driven check to measure every `[data-safe-text]` bounding box at representative times including hook, mid/drop, and CTA. Write `outputs/qc-safe-zone.txt`; it must report `PASS` for each renderable variant and no boxes outside `x=90..990` and `y=320..1500`. If automatic measurement is not possible, create snapshots with visible top/bottom guardrail overlays and manually fix every phrase before rendering.
   - Treat safe-zone audit failure as a render blocker. Do not run the final render command until `outputs/qc-safe-zone.txt` exists and contains no `fail`, `outside`, `violation`, or `unsafe` lines.

```bash
set -euo pipefail

mkdir -p outputs
PARALLEL_RENDER_JOBS="${PARALLEL_RENDER_JOBS:-2}"

test -s outputs/qc-safe-zone.txt
! rg -ni 'fail|outside|violation|unsafe' outputs/qc-safe-zone.txt

xargs -I{} -P "$PARALLEL_RENDER_JOBS" bash -c '
  n="$1"
  cd "variants/$n" &&
    npx hyperframes lint --strict &&
    npx hyperframes validate &&
    npx hyperframes snapshot --at 1,8,15 &&
    npx hyperframes render --output "../../outputs/final-$n.mp4" --quality high --fps 30
' _ {} < outputs/renderable-ids.txt

xargs -I{} -P 5 bash -c \
  'ffprobe -v error -show_entries format=duration:stream=index,codec_type,codec_name,width,height,r_frame_rate,duration -of default=nw=1 "outputs/final-$1.mp4" > "outputs/final-$1.ffprobe.txt"' _ {} \
  < outputs/renderable-ids.txt
```

13. Before final reply:
   - Run objective text checks first. Ensure `outputs/video-copy.txt` exists and contains every visible on-video and cover phrase. These commands should complete without output; fix every real match and record any false positive:

```bash
test -s outputs/video-copy.txt
! rg -nP '(^|[^A-Za-z])(#\s*)?[0-9]+([^A-Za-z]|$)|\b(No\.?|Step|Tip|Part|Look|Reason)\s*#?\s*[0-9]+\b|\b[0-9]+\s*(ways?|reasons?|tips?|looks?|steps?|picks?)\b|\b[0-9]+/[0-9]+\b' outputs/video-copy.txt
! rg -nP '[\$¥€£]|[0-9]+\s*%|\b(off|discount|coupon|sale|promo|promo code|discount code|price|pricing|money|dollar|dollars|usd|eur|gbp|free shipping|percent)\b|[\p{Han}\p{Hiragana}\p{Katakana}\p{Hangul}]' variants/*/index.html NOTES.md
```

   - Use automated QC to narrow human review: inspect `outputs/final-*.ffprobe.txt`, `assets/audio/bgm-*.ffprobe.txt`, and the 3 snapshots per variant before opening full contact sheets.
   - Inspect `outputs/qc-safe-zone.txt` or the guardrail-overlay snapshots. No readable text, text badge, shop-name lockup, or video CTA may overlap the top profile/header band or bottom CTA/link band. Fix and rerender any variant with a safe-zone violation, even if the video otherwise looks good.
   - For source-color fidelity, create `outputs/qc-color-pairs.csv` with `source_asset,rendered_snapshot` pairs for representative scenes. If ImageMagick is available, compare average RGB and only manually review pairs with large deltas or suspicious tint:

```bash
if command -v magick >/dev/null 2>&1; then
  while IFS=, read -r source snapshot; do
    [ "$source" = "source_asset" ] && continue
    src_rgb=$(magick "$source" -resize 1x1 -format '%[fx:round(255*r)],%[fx:round(255*g)],%[fx:round(255*b)]' info:)
    snap_rgb=$(magick "$snapshot" -resize 1x1 -format '%[fx:round(255*r)],%[fx:round(255*g)],%[fx:round(255*b)]' info:)
    awk -F, -v src="$src_rgb" -v snap="$snap_rgb" -v file="$snapshot" \
      'BEGIN{split(src,a,","); split(snap,b,","); d=sqrt((a[1]-b[1])^2+(a[2]-b[2])^2+(a[3]-b[3])^2); if (d > 45) print file ",rgb_delta=" d}'
  done < outputs/qc-color-pairs.csv > outputs/qc-color-warnings.csv
fi
```

   - Manually review only the flagged snapshots, any expanded snapshots you generated, and all covers for Instagram-profile click appeal.
   - Check all Instagram captions and hashtags are English, product-specific, and free of price, money, discount, percent, or coupon language.
   - Check all visible video and cover copy is English, compact, and free of standalone digits, numbered sequence labels, countdown hooks, list counts, variant ids, and step/tip numbers.
   - Check that cuts and accents visibly follow each BGM beat map; use expanded snapshots or quick playback only when the 3-frame QC does not make timing obvious.
   - Check all variants use different visual styles and different text/font styles.
   - Play the entire narrated final video with its BGM; verify natural English pronunciation and expression, audible speech, accurate captions, phrase-to-product visual alignment, clean ending, and no audible or visible audio-tag syntax. Fix and rerender any mismatch.
   - Check every variant includes listing video footage when usable listing video exists.
   - Check every variant visibly intercuts multiple distinct listing videos when the listing has 2 or more usable videos, and check the full ad set includes every usable listing video at least once unless `NOTES.md` documents why a specific video was unusable.
   - Check that product remains dominant and no scene uses a fixed black text block.
   - Return clickable absolute paths to all final videos, all covers, and `NOTES.md`, then include the English Instagram captions and hashtags inline per variant. Identify the narrated variant and disclose any incomplete deliverable.

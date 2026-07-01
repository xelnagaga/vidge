# Vidge

Vidge is a Codex skill for turning an Etsy listing into conversion-focused short-form product ads. It guides an agent through media extraction, music selection, HyperFrames builds, quality checks, final 9:16 videos, profile covers, and Instagram-ready captions.

## What It Produces

- Five distinct TikTok/Instagram ad video variants by default
- Five Instagram profile covers
- English Instagram captions and product-specific hashtags
- A `NOTES.md` project log with strategy, asset choices, BGM decisions, beat maps, QC notes, and final output links
- Final H.264 videos at 1080x1920, 30fps, usually 15-18 seconds

## When To Use It

Use Vidge when you have an Etsy product listing and want ready-to-post short-form ad creative, especially when you need multiple angles from the same listing:

- product launch reels
- shopping ads
- Instagram profile covers
- TikTok-style product edits
- caption and hashtag drafts
- HyperFrames-rendered final videos

## Installation

Copy this directory into your Codex skills folder:

```bash
mkdir -p ~/.agents/skills
cp -R vidge ~/.agents/skills/vidge
```

Then restart Codex or reload skills so `$vidge` becomes available.

## Basic Usage

In Codex, invoke the skill with an Etsy listing URL:

```text
Use $vidge to turn this Etsy listing into five 9:16 Instagram/TikTok ad videos with covers, captions, and hashtags: https://www.etsy.com/listing/...
```

The bundled agent prompt in `agents/openai.yaml` provides the same default shape:

```text
Use $vidge to turn this Etsy listing into five 9:16 Instagram/TikTok ad videos with covers, captions, and hashtags: {url}
```

## Workflow Summary

Vidge instructs the agent to:

1. Extract real listing media from the user's local Chrome session.
2. Build five differentiated ad concepts from the same product listing.
3. Choose BGM before editing, using the Melodown API flow documented in `references/melodown-api.md`.
4. Build each variant in HyperFrames with separate structure, style, typography, hook, and soundtrack.
5. Render final videos and covers.
6. Run objective checks for video specs, audio validity, English-only copy, no price/discount language, no standalone numeric hooks, and product color fidelity.

## Important Creative Rules

Vidge is intentionally opinionated:

- Output five variants unless the user explicitly asks for one.
- Keep all visible video and cover text in English.
- Avoid prices, discounts, percentages, coupons, and money language.
- Avoid numbered hooks, standalone digits, countdowns, rankings, and sequence labels in on-video copy.
- Preserve the product media's original color; do not add full-frame color washes or LUT-style treatments.
- Use real Etsy listing video footage when it exists.
- Make BGM a core editing input, not an afterthought.

## Project Structure

```text
.
|-- SKILL.md
|-- agents/
|   `-- openai.yaml
`-- references/
    |-- bgm-library.md
    `-- melodown-api.md
```

- `SKILL.md` contains the full operating instructions.
- `agents/openai.yaml` defines the Codex-facing display name and default prompt.
- `references/bgm-library.md` stores reusable BGM judgment.
- `references/melodown-api.md` documents the current Melodown search, resolve, and download flow.

## Dependencies

Vidge is a skill, not a standalone app. At runtime it expects the agent environment to have access to the tools referenced by `SKILL.md`, especially:

- Codex skills support
- local Google Chrome access for Etsy media extraction
- HyperFrames for rendering
- `ffmpeg` and `ffprobe` for media inspection and rendering support
- network access for Etsy media and Melodown API calls

The skill also asks the agent to load related skills such as HyperFrames and product-launch-video when needed.

## Generated Files

When used on a listing, Vidge creates a separate project folder named like:

```text
etsy-ins-ad-<listing-id>
```

Generated assets, downloaded music, rendered videos, covers, snapshots, and project notes belong in that per-listing project folder, not in this skill repository.

## License

MIT. See `LICENSE`.

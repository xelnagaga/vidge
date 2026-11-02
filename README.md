# Vidge

Vidge is a Codex skill for turning an Etsy listing into conversion-focused short-form product ads. It guides an agent through media extraction, music selection, HyperFrames builds, quality checks, final 9:16 videos, profile covers, and Instagram-ready captions.

## What It Produces

- Six TikTok/Instagram ad videos by default: five distinct music-led variants and one additional English narrated product introduction
- Six Instagram profile covers
- BreezeBlue narration with a product-matched voice, expressive audio tags, word-timed visuals and captions, and its own background music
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
Use $vidge to turn this Etsy listing into six 9:16 Instagram/TikTok ads: five distinct music-led videos plus one English narrated product introduction, all with covers, captions, and hashtags: https://www.etsy.com/listing/...
```

The bundled agent prompt in `agents/openai.yaml` provides the same default shape:

```text
Use $vidge to turn this Etsy listing into six 9:16 Instagram/TikTok ads: five distinct music-led videos plus one English narrated product introduction, all with covers, captions, and hashtags: {url}
```

## Workflow Summary

Vidge instructs the agent to:

1. Extract real listing media from the user's local Chrome session.
2. Build five differentiated music-led concepts and an additional narrated product-introduction concept.
3. Choose BGM before editing, using the Melodown API flow documented in `references/melodown-api.md`.
4. Write an English script, audition BreezeBlue voices, generate expressive speech with word timings, and align the narrated edit and its music to the actual voiceover.
5. Build each variant in HyperFrames with separate structure, style, typography, hook, and soundtrack.
6. Render final videos and covers.
7. Check video specs, audio validity and synchronization, English-only copy, no price/discount language, no standalone numeric hooks, and product color fidelity.

## Important Creative Rules

Vidge is intentionally opinionated:

- Output five music-led variants plus one additional narrated variant by default; honor an explicitly requested final total.
- Keep all visible video and cover text in English.
- Avoid prices, discounts, percentages, coupons, and money language.
- Avoid numbered hooks, standalone digits, countdowns, rankings, and sequence labels in on-video copy.
- Preserve the product media's original color; do not add full-frame color washes or LUT-style treatments.
- Use real Etsy listing video footage when it exists.
- Make BGM a core editing input, not an afterthought.
- For the narrated variant, let finished speech timings drive the picture and keep BGM below the voice.

## Project Structure

```text
.
|-- SKILL.md
|-- agents/
|   `-- openai.yaml
|-- references/
|   |-- bgm-library.md
|   |-- breezeblue-voiceover.md
|   `-- melodown-api.md
`-- scripts/
    `-- breezeblue.py
```

- `SKILL.md` contains the full operating instructions.
- `agents/openai.yaml` defines the Codex-facing display name and default prompt.
- `references/bgm-library.md` stores reusable BGM judgment.
- `references/breezeblue-voiceover.md` documents voice selection, audio tags, timestamped speech, and voiceover editing.
- `references/melodown-api.md` documents the current Melodown search, resolve, and download flow.
- `scripts/breezeblue.py` browses English voices and generates timestamped narration. It reads `BREEZE_API_KEY` from the environment or the Vidge credential in macOS Keychain; credentials do not belong in the repository.

## Dependencies

Vidge is a skill, not a standalone app. At runtime it expects the agent environment to have access to the tools referenced by `SKILL.md`, especially:

- Codex skills support
- local Google Chrome access for Etsy media extraction
- HyperFrames for rendering
- `ffmpeg` and `ffprobe` for media inspection and rendering support
- network access for Etsy media, Melodown, and BreezeBlue API calls

The skill also asks the agent to load related skills such as HyperFrames and product-launch-video when needed.

## Generated Files

When used on a listing, Vidge creates a separate project folder named like:

```text
etsy-ins-ad-<listing-id>
```

Generated assets, downloaded music, rendered videos, covers, snapshots, and project notes belong in that per-listing project folder, not in this skill repository.

## License

MIT. See `LICENSE`.

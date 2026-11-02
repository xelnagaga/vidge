# BreezeBlue product-introduction voiceover

Read this reference for the additional narrated variant in each Vidge project. The default is variant `06`, in addition to the five existing music-led ads.

## Script and performance

1. After examining the listing and planning the separate BGM, write an original, conversational English product introduction for the intended US/European buyer. Lead with a specific visual hook, explain one or two relevant product details or use cases, and close naturally. Use only facts supported by the listing or shown in its assets; do not invent personal experience, reviews, guarantees, materials, or capabilities. Keep price, discount, coupon, and money language out of the spoken script too.
2. Fit the finished ad into the existing 15-18 second contract. Around 25-38 spoken words is a starting point, not a guarantee: audio tags and pauses also take time. Leave room for a clean opening and ending. If the generated speech does not fit naturally, revise the wording and regenerate, then redo all timing; do not cut a word or hurry the voice unnaturally.
3. Write two or three English performance directions that match the product, audience and script: e.g. friendly conversational delivery, restrained enthusiasm, or soft editorial confidence, with relevant emphasis and pace. Save the tagged script to `assets/audio/breeze/script-<id>.txt` and the performance direction to `assets/audio/breeze/instructions-<id>.txt`.
4. Use the official English audio tags **inside the text sent to TTS**, with the exact parentheses and spelling below. Place meaningful reactions at natural points in the script and use the full range when appropriate to the story: laughter, emotional reactions, breathing, vocal delivery, pauses, or other supported sounds. Do not insert every category mechanically. For example, a warm chuckle or a surprised breath can suit a product reveal; crying or pain should be used only when the scenario actually calls for it. Avoid jarring, excessive or distracting effects. Tags are performance cues, not on-screen text.

| Category | Exact English tags |
| --- | --- |
| Laughter | `(laughs)`, `(chuckles)`, `(giggles)` |
| Crying and pain | `(crying)`, `(sobs)`, `(whimpers)`, `(groans)`, `(moans)` |
| Breathing | `(sighs)`, `(gasps)`, `(inhales)`, `(exhales)`, `(breathing heavily)` |
| Vocal delivery | `(whispers)`, `(shouts)`, `(screams)`, `(singing)`, `(humming)`, `(stutters)`, `(pause)` |
| Throat and nose | `(clears throat)`, `(coughs)`, `(sniffs)` |
| Mouth sounds | `(smacks lips)`, `(clicks tongue)` |
| Body reflexes | `(yawns)`, `(sneezes)`, `(hiccups)`, `(burps)`, `(gulps)`, `(gags)` |
| Reactions | `(grunts)`, `(scoffs)`, `(snorts)` |

The English tag syntax differs from the bracketed syntax used by other languages. Follow the current [official audio-tag reference](https://docs.breezeblue.ai/guides/audio-tags) and do not invent aliases. Tags specify positions in the script, not exact timestamps. Listen for literal tag words or badly rendered sounds and revise or regenerate.

## Browse and audition the voice library

Use the `scripts/breezeblue.py` helper in this skill directory. It uses `BREEZE_API_KEY` if already set; otherwise on macOS it reads the Vidge BreezeBlue credential from Keychain. Do not print the key, pass it on a command line, save it in the project or skill, or include it in `NOTES.md`. If the credential is inaccessible on another machine, use that environment's secure secret mechanism and set `BREEZE_API_KEY` for the process.

From the project directory, set `VIDGE_SKILL_DIR` to the absolute path of this skill and run:

```bash
mkdir -p assets/audio/breeze
python3 "$VIDGE_SKILL_DIR/scripts/breezeblue.py" models \
  --output assets/audio/breeze/models.json
python3 "$VIDGE_SKILL_DIR/scripts/breezeblue.py" voices \
  --search "warm conversational English product introduction" \
  --output assets/audio/breeze/voice-candidates.json
```

- Use `GET /v1/models` results to confirm the chosen TTS 2 model supports `en`. The helper defaults to `breeze-tts-2-multilingual`; choose another compatible model explicitly only if appropriate.
- Search the English catalog for the actual product and script, using different relevant terms or paginating with `--next-page-token` if needed. Inspect voice metadata, descriptions, English accent and `preview_url`; audition at least three suitable available samples when the catalog permits, then choose the voice that best matches the product and script. Do not pick a fixed voice ID for every product. If preview samples are unavailable, use a small number of short, comparable paid auditions only when necessary.
- Download or play a catalog `preview_url` without forwarding the API key to that URL. Record the candidates, listening observations, chosen voice name/ID, accent, and reason in `NOTES.md`, without secrets or signed URLs.
- TTS requests can consume credits. Avoid repeated full-length generations for minor changes; use previews and focused revisions. A read-only model or catalog request does not synthesize speech.

The [voice catalog API](https://docs.breezeblue.ai/api-reference/voices/list-voices) filters on `language_code=en` and returns `preview_url` when available. The [model catalog](https://docs.breezeblue.ai/api-reference/models/list-models) describes supported languages.

## Generate timestamped speech

Use the chosen live catalog ID and your actual project files:

```bash
python3 "$VIDGE_SKILL_DIR/scripts/breezeblue.py" synthesize \
  --voice-id "$BREEZE_VOICE_ID" \
  --text-file assets/audio/breeze/script-06.txt \
  --instructions-file assets/audio/breeze/instructions-06.txt \
  --audio-out assets/audio/breeze/voiceover-06.wav \
  --timestamps-out assets/audio/breeze/voiceover-06.timestamps.json \
  --guidance 1.5
```

Replace `06` with the project's narration variant ID. The helper sends `language_code=en` and requests `wav_24000` from `POST /v1/text-to-speech/{voice_id}/with-timestamps`, decodes `audio_base64`, and writes the returned `word_timestamps` separately. The tagged script is sent unchanged. `instructions` and `voice_settings.guidance_scale` direct performance; start around 1-2 for continuous narration and audition the result. The helper also offers `--speed` when a modest change helps, but changing speed changes actual word timings and is not a substitute for editing an overlong script. See the official [speech timing](https://docs.breezeblue.ai/guides/speech-timing) and [voice instruction](https://docs.breezeblue.ai/guides/voice-instruction-prompting) guides.

The helper checks for a valid nonempty WAV and plausible, nonempty word timings before writing outputs. Inspect audio duration with `ffprobe`, listen to the complete result, and check that every intended word is spoken, every event sounds natural, and timings match the actual audio. If timestamps are missing or visibly wrong, regenerate or obtain a separately verified alignment against the actual waveform; never use unverified estimates as word-accurate timing.

For a 401/403, insufficient credits, invalid input, blocked network, or an unavailable model, stop retrying the same request and record the concrete failure. For a 429 or transient service failure, follow the provider's retry guidance with bounded attempts. Continue the other variants where possible. Do not replace BreezeBlue with another TTS provider, claim a failed voiceover was rendered, or print raw authentication headers or error bodies.

## Narration-led edit and BGM

1. Use the final WAV as the master clock. The API word entries have `word`, `start`, and `end` in seconds relative to that WAV. Add the narration's actual timeline start offset when placing each shot, caption and text emphasis; preserve offsets if trimming. Do not edit to network arrival times or assume music beats equal speech timing.
   - Word timings can include audio-tag tokens, and one tag can be split across multiple entries: `(chuckles)` may arrive as `(`, `chuckles`, and `)`. Match and remove the complete supported tag span from display captions, including split tokens; filtering only entries containing a whole tag is insufficient. Retain the raw timing data for the event itself, keep following spoken words at their original times, and verify the final captions against the audio.
2. Create a phrase-to-picture map in `NOTES.md`: actual speech time, spoken phrase or relevant audio event, product asset and visible detail, intended cut, and caption. Show the relevant detail while it is being discussed. When two or more usable listing videos exist, intercut at least two of them visibly, as for every variant.
3. Use a product-introduction style that feels different from the music-led edits: an early conversational hook, semantic match cuts to the demonstrated detail, motivated punch-ins, and J/L cuts or audio bridges across visual cuts. Make shot changes responsive to the narrated meaning; align with BGM beats where natural without undermining speech synchronization.
4. Add concise, readable English captions timed to actual speech, using phrase or word-level highlighting as appropriate. Keep the wording faithful to what is heard, omit tag syntax, and add every visible phrase to `outputs/video-copy.txt`. Captions and animated highlights must obey the existing safe rectangle at all keyframes. Never claim an emotion or detail that the audio or footage does not support.
5. Use this variant's own freshly sourced and beat-mapped Melodown BGM. Choose a section and arrangement that support the product and the voice; avoid music with competing prominent vocals. Duck or lower BGM while speech and subtle vocal events are audible, then allow it to rise gently in natural gaps. As a starting point, speech may sit roughly 8-15 dB above the music during spoken passages; adjust by listening to the actual mix, preserve headroom, and avoid clipped peaks or abrupt pumping.
6. Record the voice selection, script, tags, performance settings, BGM choice and trim, speech-to-picture map, narration placement, mix/ducking decisions, and listening/QC outcome in `NOTES.md`. Play the entire final render with sound and verify speech, captions, product imagery, transitions, music, and ending together before delivery.

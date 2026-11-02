#!/usr/bin/env python3
"""Browse BreezeBlue voices and save timestamped English narration."""

import argparse
import base64
import binascii
import io
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import wave

API_BASE = "https://api.breeze.blue"
DEFAULT_MODEL = "breeze-tts-2-multilingual"
KEYCHAIN_SERVICE = "com.vidge.breezeblue"
KEYCHAIN_ACCOUNT = "vidge"


class BreezeError(Exception):
    pass


def credential():
    key = os.environ.get("BREEZE_API_KEY", "").strip()
    if key:
        return key
    try:
        result = subprocess.run(
            [
                "security",
                "find-generic-password",
                "-s",
                KEYCHAIN_SERVICE,
                "-a",
                KEYCHAIN_ACCOUNT,
                "-w",
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=True,
        )
    except (FileNotFoundError, subprocess.SubprocessError) as exc:
        raise BreezeError(
            "BreezeBlue credential unavailable. Set BREEZE_API_KEY or "
            "allow access to the Vidge macOS Keychain item."
        ) from exc
    key = result.stdout.rstrip("\r\n")
    if not key:
        raise BreezeError("The Vidge BreezeBlue Keychain item is empty.")
    return key


def request_json(path, key, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {
        "xi-api-key": key,
        "Accept": "application/json",
        "User-Agent": "Vidge/1.0",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(API_BASE + path, data=data, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        code = ""
        try:
            body = json.loads(exc.read().decode("utf-8"))
            if body.get("cloudflare_error"):
                code = "Cloudflare access denied"
            elif re.fullmatch(r"[A-Z0-9_]+", str(body.get("code", ""))):
                code = body["code"]
        except (ValueError, UnicodeError, AttributeError):
            pass
        suffix = f": {code}" if code else ""
        raise BreezeError(f"BreezeBlue API returned HTTP {exc.code}{suffix}.") from None
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        raise BreezeError(f"BreezeBlue request failed ({type(exc).__name__}).") from None


def write_file(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
            temp_path = Path(temp.name)
            temp.write(data)
        os.replace(temp_path, path)
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()


def write_json(path, value):
    write_file(path, (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode())


def save_models(args, key):
    models = request_json("/v1/models", key)
    if not isinstance(models, list):
        raise BreezeError("The model catalog response was not a list.")
    write_json(args.output, models)
    print(f"Saved {len(models)} models to {args.output}.")


def save_voices(args, key):
    params = {"language_code": "en", "page_size": args.page_size}
    if args.search:
        params["search"] = args.search
    if args.next_page_token:
        params["next_page_token"] = args.next_page_token
    catalog = request_json("/v1/voices?" + urllib.parse.urlencode(params), key)
    if not isinstance(catalog, dict) or not isinstance(catalog.get("voices"), list):
        raise BreezeError("The voice catalog response has no voices list.")
    write_json(args.output, catalog)
    print(f"Saved {len(catalog['voices'])} English voices to {args.output}.")


def validate_audio_and_timing(result):
    if not isinstance(result, dict):
        raise BreezeError("The speech response was not an object.")
    try:
        audio = base64.b64decode(result["audio_base64"], validate=True)
        with wave.open(io.BytesIO(audio), "rb") as wav:
            rate = wav.getframerate()
            frame_count = wav.getnframes()
            expected_bytes = frame_count * wav.getnchannels() * wav.getsampwidth()
            if len(wav.readframes(frame_count)) != expected_bytes:
                raise BreezeError("The speech response contained truncated WAV audio.")
            duration = frame_count / rate if rate else 0
    except (KeyError, TypeError, ValueError, binascii.Error, wave.Error, EOFError):
        raise BreezeError("The speech response did not contain a valid WAV file.") from None
    if duration <= 0:
        raise BreezeError("The speech response contained empty audio.")
    timestamps = result.get("word_timestamps")
    if not isinstance(timestamps, list) or not timestamps:
        raise BreezeError("The speech response did not contain word timestamps.")
    previous = -1.0
    for word in timestamps:
        try:
            start, end = float(word["start"]), float(word["end"])
            valid = (
                isinstance(word["word"], str)
                and math.isfinite(start)
                and math.isfinite(end)
                and 0 <= start <= end <= duration + 0.25
                and start >= previous
            )
        except (KeyError, TypeError, ValueError):
            valid = False
        if not valid:
            raise BreezeError("The speech response contained invalid word timing.")
        previous = start
    return audio, timestamps, duration


def synthesize(args, key):
    input_paths = [Path(args.text_file).resolve()]
    if args.instructions_file:
        input_paths.append(Path(args.instructions_file).resolve())
    output_paths = [Path(args.audio_out).resolve(), Path(args.timestamps_out).resolve()]
    if output_paths[0] == output_paths[1] or any(
        output in input_paths for output in output_paths
    ):
        raise BreezeError("Audio, timing, and input paths must be distinct.")
    text = Path(args.text_file).read_text(encoding="utf-8")
    if not text.strip() or len(text) > 1000:
        raise BreezeError("Narration text must contain 1-1000 characters.")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,120}", args.voice_id):
        raise BreezeError("Invalid voice ID.")
    payload = {
        "text": text,
        "model_id": args.model,
        "language_code": "en",
        "voice_settings": {"guidance_scale": args.guidance, "speed": args.speed},
    }
    if args.instructions_file:
        instructions = Path(args.instructions_file).read_text(encoding="utf-8").strip()
        if len(instructions) > 1000:
            raise BreezeError("Performance instructions must not exceed 1000 characters.")
        if instructions:
            payload["instructions"] = instructions
    path = f"/v1/text-to-speech/{args.voice_id}/with-timestamps?output_format=wav_24000"
    audio, timestamps, duration = validate_audio_and_timing(request_json(path, key, payload))
    write_file(args.audio_out, audio)
    write_json(args.timestamps_out, timestamps)
    print(f"Saved {duration:.2f}s of narration and {len(timestamps)} word timings.")


def bounded_float(lower, upper):
    def parse(value):
        number = float(value)
        if not math.isfinite(number) or not lower <= number <= upper:
            raise argparse.ArgumentTypeError(f"must be between {lower} and {upper}")
        return number

    return parse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    models = sub.add_parser("models", help="Save the available model catalog")
    models.add_argument("--output", required=True)
    voices = sub.add_parser("voices", help="Search the English voice library")
    voices.add_argument("--search", default="")
    voices.add_argument("--page-size", type=int, choices=range(1, 101), default=20)
    voices.add_argument("--next-page-token")
    voices.add_argument("--output", required=True)
    speech = sub.add_parser("synthesize", help="Generate narration with word timings")
    speech.add_argument("--voice-id", required=True)
    speech.add_argument("--text-file", required=True)
    speech.add_argument("--instructions-file")
    speech.add_argument("--audio-out", required=True)
    speech.add_argument("--timestamps-out", required=True)
    speech.add_argument("--model", default=DEFAULT_MODEL)
    speech.add_argument("--guidance", type=bounded_float(1, 10), default=1.0)
    speech.add_argument("--speed", type=bounded_float(0.5, 2.0), default=1.0)
    args = parser.parse_args()
    try:
        key = credential()
        {"models": save_models, "voices": save_voices, "synthesize": synthesize}[
            args.command
        ](args, key)
    except (BreezeError, OSError, UnicodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Submit one synchronous ElevenLabs audio request through iCodeEasy."""

import argparse
import http.client
import json
import os
import re
import secrets
import sys
import tempfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener


SOUND_EFFECTS = "elevenlabs-sfx-v3"
TEXT_LIMITS = {"eleven-v3": 5000, "eleven-v4": 5000, "eleven-multilingual-v2": 10000, SOUND_EFFECTS: 450}
HOSTS = ("api.icodeeasy.ai", "jp.icodeeasy.ai", "us.icodeeasy.ai", "sg.icodeeasy.ai", "hk.icodeeasy.ai")
SPEECH_OPTIONS = ("voice", "stability", "language_code", "apply_text_normalization")
MODEL_OPTIONS = {
    "eleven-v3": SPEECH_OPTIONS,
    "eleven-v4": (*SPEECH_OPTIONS, "similarity_boost", "seed"),
    "eleven-multilingual-v2": (*SPEECH_OPTIONS, "similarity_boost", "style", "speed"),
    SOUND_EFFECTS: ("duration_seconds", "loop", "prompt_influence"),
}
ALL_OPTIONS = dict.fromkeys(field for fields in MODEL_OPTIONS.values() for field in fields)
RANGES = {
    "stability": (0, 1),
    "similarity_boost": (0, 1),
    "seed": (0, 4294967295),
    "style": (0, 1),
    "speed": (0.7, 1.2),
    "duration_seconds": (1, 30),
    "prompt_influence": (0, 1),
}


class AudioError(Exception):
    """A public HTTP or audio response error."""


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--model", choices=TEXT_LIMITS, required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", help="Text to read or sound description")
    source.add_argument("--text-file", type=Path, help="Read text from a UTF-8 file")
    parser.add_argument("--voice", help="ElevenLabs voice name or ID (default: Rachel)")
    parser.add_argument("--stability", type=float)
    parser.add_argument("--language-code")
    parser.add_argument("--apply-text-normalization", choices=("auto", "on", "off"))
    parser.add_argument("--similarity-boost", type=float)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--style", type=float)
    parser.add_argument("--speed", type=float)
    parser.add_argument("--duration-seconds", type=int, help="Required for sound effects: 1–30 seconds")
    parser.add_argument("--loop", action="store_true", default=None)
    parser.add_argument("--prompt-influence", type=float)
    parser.add_argument("--host", choices=HOSTS, default=HOSTS[0])
    parser.add_argument("--output", type=Path, help="New .mp3 path (default: unique file under out/audio)")
    execution = parser.add_mutually_exclusive_group(required=True)
    execution.add_argument("--dry-run", action="store_true", help="Print the request locally")
    execution.add_argument("--confirm-paid", action="store_true", help="Send one billable request")
    return parser


def make_request(args):
    sound_effect = args.model == SOUND_EFFECTS
    max_chars = TEXT_LIMITS[args.model]
    text_error = f"text must contain 1–{max_chars} Unicode characters with non-whitespace content"
    try:
        if args.text_file:
            with args.text_file.open("rb") as source:
                raw_text = source.read(max_chars * 4 + 1)
            if len(raw_text) > max_chars * 4:
                raise ValueError(text_error)
            text = raw_text.decode("utf-8")
        else:
            text = args.text
    except UnicodeError as error:
        raise ValueError("--text-file must contain UTF-8") from error
    if not text.strip() or len(text) > max_chars:
        raise ValueError(text_error)

    if sound_effect and args.duration_seconds is None:
        raise ValueError("--duration-seconds is required for sound effects")
    payload = {"model": args.model}
    for field in ALL_OPTIONS:
        value = getattr(args, field)
        if value is None:
            continue
        option = f"--{field.replace('_', '-')}"
        if field not in MODEL_OPTIONS[args.model]:
            raise ValueError(f"{option} is unavailable for {args.model}")
        if field in RANGES:
            lower, upper = RANGES[field]
            if not lower <= value <= upper:
                raise ValueError(f"{option} must be between {lower} and {upper}")
        if field == "language_code" and not re.fullmatch(r"[a-z]{2}", value):
            raise ValueError("--language-code must be two lowercase ISO 639-1 letters")
        payload[field] = value

    if sound_effect:
        payload["text"] = text
        path = "/v1/audio/sound-effects"
    else:
        payload.update(input=text, voice=args.voice or "Rachel", response_format="mp3")
        path = "/v1/audio/speech"
    return f"https://{args.host}{path}", payload


def request_audio(url, body, key, sound_effect):
    request = Request(url, data=body, method="POST", headers={
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    })
    max_bytes = (2 if sound_effect else 64) << 20
    request_id = ""
    message = "Audio request did not complete."
    try:
        with build_opener(NoRedirects()).open(request, timeout=110) as response:
            request_id = response.headers.get("X-Request-Id", "")
            if response.status != 200 or response.headers.get_content_type() != "audio/mpeg":
                raise AudioError("Expected HTTP 200 with audio/mpeg.")
            audio = response.read(max_bytes + 1)
            if len(audio) > max_bytes:
                raise AudioError("Audio response exceeds the model size limit.")
            size = response.headers.get("Content-Length")
            if size is not None and (not size.isdecimal() or int(size) != len(audio)):
                raise AudioError("Audio response length does not match Content-Length.")
            min_size = 4 if sound_effect else 10
            if len(audio) < min_size or not (
                audio.startswith(b"ID3")
                or (audio[0] == 0xFF and audio[1] & 0xE0 == 0xE0 and (sound_effect or audio[1] & 0x06))
            ):
                raise AudioError("Response body is not MP3 audio.")
            return audio, request_id
    except HTTPError as error:
        request_id = error.headers.get("X-Request-Id", "")
        error.close()
        message = f"HTTP {error.code}."
    except AudioError as error:
        message = str(error)
    except (OSError, http.client.HTTPException):
        pass
    suffix = f" X-Request-Id: {request_id}." if request_id else ""
    raise AudioError(f"{message}{suffix} Check usage before resubmitting.")


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    sound_effect = args.model == SOUND_EFFECTS
    try:
        url, payload = make_request(args)
        body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        max_kib = 16 if sound_effect else 128
        if len(body) > max_kib * 1024:
            raise ValueError(f"JSON request body exceeds {max_kib} KiB")
        if args.output and args.output.suffix.lower() != ".mp3":
            raise ValueError("--output must have an .mp3 extension")
    except (ValueError, OSError) as error:
        parser.error(str(error))
    if args.dry_run:
        print(json.dumps({"url": url, "request": payload}, ensure_ascii=False))
        return 0

    key = os.environ.get("ICODEEASY_API_KEY", "").strip()
    if not key or not key.isascii() or any(char.isspace() for char in key):
        parser.error("Set ICODEEASY_API_KEY to an iCodeEasy account API key")
    output = args.output or Path("out/audio") / f"{args.model}-{secrets.token_hex(6)}.mp3"
    request_id = ""
    try:
        output = output.absolute()
        output.parent.mkdir(parents=True, exist_ok=True)
        if output.exists() or output.is_symlink():
            raise FileExistsError(f"Output already exists: {output}")
        temporary = tempfile.NamedTemporaryFile(dir=output.parent, suffix=".part", delete=False)
        try:
            with temporary:
                audio, request_id = request_audio(url, body, key, sound_effect)
                temporary.write(audio)
            os.link(temporary.name, output)
        finally:
            Path(temporary.name).unlink(missing_ok=True)
    except (AudioError, OSError) as error:
        suffix = f" X-Request-Id: {request_id}." if request_id else ""
        print(f"{error}{suffix}", file=sys.stderr)
        return 1
    print(json.dumps({"model": args.model, "output": str(output), "request_id": request_id}))
    return 0


if __name__ == "__main__":
    sys.exit(main())

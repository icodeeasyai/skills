#!/usr/bin/env python3
"""Create, recover, and download iCodeEasy Seed Audio 1.5 tasks."""

import argparse
import http.client
import json
import os
import re
import sys
import time
import uuid
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

MODEL = "seed-audio-1.5"
ROOT = "https://api.icodeeasy.ai/v1/music"
RATES = {"speech_rate": (-50, 100), "loudness_rate": (-50, 100), "pitch_rate": (-12, 12)}
PENDING = ("pending", "submitted", "processing")


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for name in ("create", "run", "poll", "download"):
        cmd = commands.add_parser(name, allow_abbrev=False)
        if name in ("create", "run"):
            source = cmd.add_mutually_exclusive_group(required=True)
            source.add_argument("--prompt")
            source.add_argument("--prompt-file", type=Path, help="UTF-8 prompt")
            cmd.add_argument("--audio-format", choices=("mp3", "wav"), default="mp3")
            cmd.add_argument("--watermark", action="store_true")
            for field, (low, high) in RATES.items():
                cmd.add_argument("--" + field.replace("_", "-"), type=int, help=f"{low} to {high}")
            cmd.add_argument("--idempotency-key")
            mode = cmd.add_mutually_exclusive_group(required=True)
            mode.add_argument("--dry-run", action="store_true")
            mode.add_argument("--confirm-paid", action="store_true")
        else:
            cmd.add_argument("task_id")
        if name in ("run", "download"):
            cmd.add_argument("--output", type=Path, help="New .mp3 or .wav file")
        if name == "poll":
            cmd.add_argument("--wait", action="store_true")
        if name in ("run", "poll"):
            cmd.add_argument("--max-wait", type=int, default=900, help="Polling budget in seconds")
    return parser.parse_args(argv)


def payload(args):
    if args.prompt_file:
        with args.prompt_file.open(encoding="utf-8") as source:
            prompt = source.read(10001)
    else:
        prompt = args.prompt
    if not prompt.strip() or len(prompt) > 10000:
        raise ValueError("Provide 1–10000 Unicode characters with non-whitespace content.")
    data = {"model": MODEL, "prompt": prompt, "audio_format": args.audio_format}
    config = {}
    for field, (low, high) in RATES.items():
        value = getattr(args, field)
        if value is not None:
            if not low <= value <= high:
                raise ValueError(f"{field} must be between {low} and {high}.")
            config[field] = value
    if config:
        data["audio_config"] = config
    if args.watermark:
        data["watermark"] = True
    return data


def fetch(request, expected, limit):
    with build_opener(NoRedirects()).open(request, timeout=60) as response:
        if response.status != expected:
            raise ValueError(f"Unexpected HTTP status {response.status}.")
        body = response.read(limit + 1)
        size = response.headers.get("Content-Length")
        if len(body) > limit or (size and str(len(body)) != size):
            raise ValueError("Response incomplete or too large.")
        return body


def api(path, key, body=None, token=None):
    headers = {"Authorization": f"Bearer {key}"}
    if body is not None:
        headers.update({"Content-Type": "application/json", "Idempotency-Key": token})
    req = Request(ROOT + path, headers=headers, data=body)
    return json.loads(fetch(req, 202 if body is not None else 200, 1 << 20))["data"]


def validate_id(task_id):
    if not isinstance(task_id, str) or not re.fullmatch(r"mus_[A-Za-z0-9_-]{1,124}", task_id):
        raise ValueError("Invalid music task ID.")
    return task_id


def poll(key, task_id, wait):
    deadline = time.monotonic() + wait
    while True:
        task = api("/tasks/" + task_id, key)
        if task["id"] != task_id or task["model"] != MODEL:
            raise ValueError("The returned task ID or model does not match.")
        if task["status"] not in PENDING or not wait:
            return task
        if time.monotonic() + 10 > deadline:
            raise ValueError("Polling timed out. Resume with poll and the same task ID.")
        time.sleep(10)


def download(task, output):
    tracks = task["result"]["music"]
    if len(tracks) != 1:
        raise ValueError("Expected one Seed Audio track.")
    url = tracks[0].get("download_url") or tracks[0]["audio_url"]
    try:
        parts = urlsplit(url)
    except ValueError:
        raise ValueError("Malformed audio URL.") from None
    if parts.scheme != "https" or not parts.hostname or parts.username is not None:
        raise ValueError("Expected a signed HTTPS audio URL.")
    audio = fetch(Request(url), 200, 128 << 20)
    if len(audio) >= 12 and audio[:4] == b"RIFF" and audio[8:12] == b"WAVE":
        suffix = ".wav"
    elif len(audio) >= 12 and (audio[:3] == b"ID3" or
                              (audio[0] == 255 and audio[1] & 224 == 224 and audio[1] & 6)):
        suffix = ".mp3"
    else:
        raise ValueError("Download did not contain MP3 or WAV audio.")
    target = output or Path("out/audio") / (task["id"] + suffix)
    if target.suffix.lower() != suffix:
        raise ValueError(f"The generated audio needs a {suffix} filename.")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as stream:
        try:
            stream.write(audio)
            stream.flush()
        except OSError:
            target.unlink(missing_ok=True)
            raise
    return str(target.resolve())


def main(argv=None):
    args = parse_args(argv)
    stage = "validation"
    try:
        if getattr(args, "max_wait", 1) < 1:
            raise ValueError("--max-wait must be positive.")
        if getattr(args, "output", None):
            if args.output.suffix.lower() not in (".wav", ".mp3"):
                raise ValueError("Choose a .wav or .mp3 path.")
            if args.output.exists() or args.output.is_symlink():
                raise ValueError("Choose a new output path.")
            if args.action == "run" and args.output.suffix.lower() != "." + args.audio_format:
                raise ValueError("Output extension must match --audio-format.")
        if args.action in ("create", "run"):
            data = payload(args)
            body = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
            if len(body) > 64 << 10:
                raise ValueError("JSON body exceeds 64 KiB.")
            token = args.idempotency_key if args.idempotency_key is not None else uuid.uuid4().hex
            if not re.fullmatch(r"[!-~]{1,128}", token):
                raise ValueError("Use 1–128 printable ASCII characters without spaces for the key.")
            if args.dry_run:
                print(json.dumps({"url": ROOT + "/generations", "payload": data}, ensure_ascii=False))
                return 0
        key = os.environ.get("ICODEEASY_API_KEY", "").strip()
        if not re.fullmatch(r"[!-~]+", key):
            raise ValueError("Set ICODEEASY_API_KEY.")
        if args.action in ("create", "run"):
            stage = "submission"
            print(json.dumps({"idempotency_key": token}), file=sys.stderr, flush=True)
            submitted = api("/generations", key, body, token)[0]
            task_id = validate_id(submitted["task_id"])
            receipt = {"task_id": task_id, "idempotency_key": token, "status": submitted["status"]}
            if args.action == "create":
                print(json.dumps(receipt))
                return 0 if submitted["status"] in (*PENDING, "completed") else 1
            print(json.dumps(receipt), file=sys.stderr, flush=True)
        else:
            task_id = validate_id(args.task_id)
        stage = "poll"
        wait = args.max_wait if args.action == "run" or getattr(args, "wait", False) else 0
        task = poll(key, task_id, wait)
        result = {k: task[k] for k in ("id", "model", "status", "progress", "cost_rmb") if k in task}
        if task["status"] == "completed" and args.action != "poll":
            stage = "download"
            result["output"] = download(task, args.output)
        print(json.dumps(result))
        if task["status"] in PENDING and args.action == "poll":
            return 0
        return 0 if task["status"] == "completed" else 1
    except HTTPError as exc:
        exc.close()
        reason = f"HTTP {exc.code}"
    except (OSError, http.client.HTTPException, UnicodeError, json.JSONDecodeError,
            KeyError, IndexError, TypeError, AttributeError):
        reason = "I/O failure or malformed response"
    except ValueError as exc:
        reason = str(exc)
    print(json.dumps({"stage": stage, "error": reason}), file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Preview three ElevenLabs speech requests for the same bilingual line."""

import argparse
import json

from preview import dry_run

LINE = "The rain has stopped. The road ahead is clear. 雨停了。"


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    requests = [
        dry_run(
            "elevenlabs-audio-icodeeasy/scripts/generate_audio.py",
            "--model", model, "--voice", "Rachel", "--text", LINE,
        )
        for model in ("eleven-multilingual-v2", "eleven-v3", "eleven-v4")
    ]
    print(json.dumps(requests, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

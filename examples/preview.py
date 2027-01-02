"""Preview a rainy café scene using offline request builders."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SUBJECT = "a blue ceramic cup with a round handle"
SCENE = f"{SUBJECT} on a wooden table by a rainy window, soft morning light"


def dry_run(script, *args, request=None):
    # Keep the command, offline flag and child environment under this script's control.
    result = subprocess.run(
        [sys.executable, "-B", str(ROOT / script), *args, "--dry-run"],
        env={"PATH": os.defpath, "PYTHONUTF8": "1"},
        input=json.dumps(request) if request is not None else "",
        stdout=subprocess.PIPE, encoding="utf-8", check=True,
    )
    data = json.loads(result.stdout)
    # Keep only request bodies. A 3D preview's temporary key must not travel with a recipe.
    return data.get("payload", data.get("request", data))


def image(variant, ratio):
    return dry_run(
        "icodeeasy-image-generations/scripts/generate_image26.py", "generate",
        "--base-url", "https://api.icodeeasy.ai", "--model", f"gpt-image-2.6-{variant}",
        "--prompt", SCENE, "--aspect-ratio", ratio, "--resolution", "1k", "--json",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["all", "image", "video", "audio", "mesh", "geometry", "compare"],
                        nargs="?", default="all")
    parser.add_argument("--seconds", type=int, choices=range(4, 31), default=6, metavar="4–30")
    parser.add_argument("--ratio", choices=["16:9", "9:16", "1:1"], default="16:9")
    parser.add_argument("--flash", action="store_true", help="Use Hunyuan 3D 3.6 Flash for the 3D request")
    args = parser.parse_args()
    if args.flash and args.task not in ("all", "mesh", "geometry"):
        parser.error("--flash requires all, mesh or geometry")
    mesh_model = "hy-3d-3.6-flash" if args.flash else "hy-3d-3.6"
    seconds = str(args.seconds)
    scene = {}
    if args.task == "compare":
        scene = {variant: image(variant, args.ratio) for variant in ("sunburst", "flare")}
    if args.task in ("all", "image"):
        scene["image"] = image("sunburst", args.ratio)
    if args.task in ("all", "video"):
        scene["video"] = dry_run(
            "icodeeasy-video-generations/scripts/doubao_seedance_2_5_flash.py", "--json", "run",
            "--prompt", f"Slow push toward {SCENE}. Steam rises from the rim.",
            "--ratio", args.ratio, "--resolution", "480p", "--duration", seconds,
            "--output", "./out/cup.mp4",
        )
    if args.task in ("all", "audio"):
        scene["audio"] = dry_run(
            "elevenlabs-audio-icodeeasy/scripts/generate_audio.py",
            "--model", "elevenlabs-sfx-v3", "--text", "Soft rain tapping on a window, no music",
            "--duration-seconds", seconds, "--loop",
        )
    if args.task in ("all", "mesh"):
        scene["mesh"] = dry_run(
            "icodeeasy-3d-generations/scripts/model3d_task.py", "run", "--request", "-",
            request={"model": mesh_model, "prompt": SUBJECT, "texture": False},
        )
    if args.task == "geometry":
        scene["geometry"] = dry_run(
            "icodeeasy-3d-generations/scripts/model3d_task.py", "run", "--request", "-",
            request={"model": mesh_model, "texture": False,
                     "options": {"generate_type": "Geometry", "face_count": 100000},
                     "image_url": "https://example.com/cup.png"},
        )
    print(json.dumps(scene, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

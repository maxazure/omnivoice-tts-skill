#!/usr/bin/env python3
"""Small wrapper around a local OmniVoice CLI install."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import shutil
import subprocess
import sys
from pathlib import Path


DEFAULT_OMNIVOICE_PROJECT = Path("/Users/maxazure/jayhome/projects/OmniVoice")


def omnivoice_project() -> Path:
    return Path(os.environ.get("OMNIVOICE_PROJECT", DEFAULT_OMNIVOICE_PROJECT)).expanduser()


def default_output_dir(project: Path) -> Path:
    return Path(os.environ.get("OMNIVOICE_OUTPUT_DIR", project / "outputs")).expanduser()


def str_bool(value: str) -> str:
    normalized = value.strip().lower()
    if normalized in {"true", "1", "yes", "y"}:
        return "true"
    if normalized in {"false", "0", "no", "n"}:
        return "false"
    raise argparse.ArgumentTypeError("expected true or false")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate speech with the local OmniVoice installation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--text", required=True, help="Text to synthesize.")
    parser.add_argument("--output", help="Output WAV path.")
    parser.add_argument("--model", default="k2-fsa/OmniVoice")
    parser.add_argument("--language", default="Chinese")
    parser.add_argument("--instruct", default="男，中音调")
    parser.add_argument("--ref-audio", help="Reference audio for voice cloning.")
    parser.add_argument("--ref-text", help="Transcript of the reference audio.")
    parser.add_argument("--num-step", type=int, default=16)
    parser.add_argument("--guidance-scale", type=float, default=2.0)
    parser.add_argument("--speed", type=float)
    parser.add_argument("--duration", type=float)
    parser.add_argument("--device", help="Device override: mps, cpu, cuda, cuda:0, etc.")
    parser.add_argument("--class-temperature", type=float, default=0.0)
    parser.add_argument("--position-temperature", type=float, default=0.0)
    parser.add_argument("--postprocess-output", type=str_bool, default="true")
    parser.add_argument("--dry-run", action="store_true", help="Print command without running it.")
    return parser


def default_output_path(project: Path) -> Path:
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    return default_output_dir(project) / f"omnivoice_{stamp}.wav"


def main() -> int:
    args = build_parser().parse_args()
    project = omnivoice_project()

    if not project.exists():
        print(f"OmniVoice project not found: {project}", file=sys.stderr)
        print("Set OMNIVOICE_PROJECT=/path/to/OmniVoice if needed.", file=sys.stderr)
        return 2

    uv = shutil.which("uv")
    if not uv:
        print("uv not found on PATH", file=sys.stderr)
        return 2

    output = Path(args.output).expanduser() if args.output else default_output_path(project)
    output.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        uv,
        "run",
        "omnivoice-infer",
        "--model",
        args.model,
        "--text",
        args.text,
        "--language",
        args.language,
        "--output",
        str(output),
        "--num_step",
        str(args.num_step),
        "--guidance_scale",
        str(args.guidance_scale),
        "--class_temperature",
        str(args.class_temperature),
        "--position_temperature",
        str(args.position_temperature),
        "--postprocess_output",
        args.postprocess_output,
    ]

    if args.instruct:
        cmd.extend(["--instruct", args.instruct])
    if args.ref_audio:
        cmd.extend(["--ref_audio", str(Path(args.ref_audio).expanduser())])
    if args.ref_text:
        cmd.extend(["--ref_text", args.ref_text])
    if args.speed is not None:
        cmd.extend(["--speed", str(args.speed)])
    if args.duration is not None:
        cmd.extend(["--duration", str(args.duration)])
    if args.device:
        cmd.extend(["--device", args.device])

    if args.dry_run:
        print(" ".join(cmd))
        print(f"Output: {output}")
        return 0

    result = subprocess.run(cmd, cwd=project)
    if result.returncode != 0:
        return result.returncode

    print(f"Output: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

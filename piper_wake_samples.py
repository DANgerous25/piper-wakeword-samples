#!/usr/bin/env python3
from __future__ import annotations

import argparse
import random
import re
import shutil
import subprocess
from pathlib import Path

from huggingface_hub import HfApi, hf_hub_download

REPO_ID = "rhasspy/piper-voices"


def list_voices(filter_text: str | None) -> None:
    files = HfApi().list_repo_files(REPO_ID)
    voices: list[tuple[str, str]] = []

    for file in files:
        if not file.endswith(".onnx"):
            continue

        name = Path(file).name.removesuffix(".onnx")
        haystack = f"{name} {file}".lower()
        if filter_text and filter_text.lower() not in haystack:
            continue

        voices.append((name, file))

    if not voices:
        raise SystemExit("No matching voices found.")

    for name, file in sorted(voices):
        print(f"{name}\t{file}")


def find_voice_file(voice: str) -> str:
    files = HfApi().list_repo_files(REPO_ID)
    matches = [
        file
        for file in files
        if file.endswith(".onnx") and Path(file).name.removesuffix(".onnx") == voice
    ]

    if not matches:
        raise SystemExit(f"Voice not found: {voice}. Run with --list to see available names.")

    return matches[0]


def download_voice(voice: str) -> Path:
    model_file = find_voice_file(voice)
    config_file = f"{model_file}.json"

    model_path = Path(hf_hub_download(REPO_ID, model_file))
    hf_hub_download(REPO_ID, config_file)

    return model_path


def phrase_slug(phrase: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", phrase.lower()).strip("_")
    if not slug:
        raise ValueError("Phrase produced an empty folder name.")
    return slug


def safe_name(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", value).strip("_")


def run_command(command: list[str], *, input_text: str | None = None) -> None:
    subprocess.run(command, input=input_text, text=True, check=True)


def generate_sample(model: Path, phrase: str, output: Path) -> None:
    tmp = output.with_suffix(".tmp.wav")

    length_scale = random.uniform(0.88, 1.15)
    noise_scale = random.uniform(0.55, 0.85)
    noise_w = random.uniform(0.55, 0.90)

    run_command(
        [
            "piper",
            "--model",
            str(model),
            "--output_file",
            str(tmp),
            "--length-scale",
            f"{length_scale:.3f}",
            "--noise-scale",
            f"{noise_scale:.3f}",
            "--noise-w",
            f"{noise_w:.3f}",
        ],
        input_text=phrase,
    )

    run_command(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(tmp),
            "-ac",
            "1",
            "-ar",
            "16000",
            "-sample_fmt",
            "s16",
            str(output),
        ]
    )

    tmp.unlink(missing_ok=True)


def generate_samples(voices: list[str], phrases: list[str], count: int, out_dir: Path) -> None:
    if not shutil.which("piper"):
        raise SystemExit("Missing `piper` command. Install dependencies with: pip install -r requirements.txt")

    if not shutil.which("ffmpeg"):
        raise SystemExit("Missing `ffmpeg` command. Install ffmpeg with your OS package manager.")

    if count < 1:
        raise SystemExit("--count must be at least 1.")

    models = {voice: download_voice(voice) for voice in voices}

    for phrase in phrases:
        slug = phrase_slug(phrase)
        phrase_dir = out_dir / slug
        phrase_dir.mkdir(parents=True, exist_ok=True)

        for voice, model in models.items():
            voice_name = safe_name(voice)
            for index in range(1, count + 1):
                output = phrase_dir / f"{voice_name}_{index:04d}.wav"
                if output.exists():
                    continue
                generate_sample(model, phrase, output)
                print(output)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate Piper TTS WAV samples for wake-word training."
    )
    parser.add_argument(
        "--list",
        nargs="?",
        const="",
        help="List available Piper voices, optionally filtered by text such as en_GB.",
    )
    parser.add_argument("--voice", action="append", default=[], help="Piper voice name.")
    parser.add_argument("--phrase", action="append", default=[], help="Wake phrase to synthesize.")
    parser.add_argument("--count", type=int, default=100, help="Samples per voice per phrase.")
    parser.add_argument("--out", default="personal_samples", help="Output directory.")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.list is not None:
        list_voices(args.list or None)
        return

    if not args.voice:
        raise SystemExit("Provide at least one --voice, or use --list to discover voices.")

    if not args.phrase:
        raise SystemExit("Provide at least one --phrase.")

    generate_samples(args.voice, args.phrase, args.count, Path(args.out))


if __name__ == "__main__":
    main()

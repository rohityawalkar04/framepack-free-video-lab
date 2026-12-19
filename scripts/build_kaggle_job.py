#!/usr/bin/env python3
"""Render a Kaggle CogVideoX image-to-video job."""
import json
import os
from pathlib import Path

root = Path(__file__).resolve().parents[1]
template = (root / "kaggle" / "runner_template.py").read_text(encoding="utf-8")
prompt = os.environ["VIDEO_PROMPT"].strip()
image_url = os.environ["FIRST_FRAME_URL"].strip()

if not prompt:
    raise SystemExit("VIDEO_PROMPT cannot be empty.")
if len(prompt) > 1800:
    raise SystemExit("VIDEO_PROMPT must be at most 1800 characters.")
if not image_url.startswith("https://"):
    raise SystemExit("FIRST_FRAME_URL must be a public HTTPS URL.")

# Replace placeholders in one pass so placeholder-like text inside user input is safe.
replacements = {
    "__PROMPT_JSON__": json.dumps(prompt),
    "__IMAGE_URL_JSON__": json.dumps(image_url),
}
import re
pattern = re.compile("|".join(re.escape(key) for key in replacements))
rendered = pattern.sub(lambda match: replacements[match.group(0)], template)

job = root / "kaggle_job"
job.mkdir(exist_ok=True)
(job / "main.py").write_text(rendered, encoding="utf-8")
metadata = {
    "id": f'{os.environ["KAGGLE_USERNAME"]}/cogvideox-free-video-lab',
    "title": "CogVideoX Free Video Lab",
    "code_file": "main.py",
    "language": "python",
    "kernel_type": "script",
    "is_private": True,
    "enable_gpu": True,
    "enable_internet": True,
    "machine_shape": "NvidiaTeslaT4",
    "dataset_sources": [],
    "competition_sources": [],
    "kernel_sources": [],
}
(job / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
print("Prepared Kaggle kernel:", metadata["id"])

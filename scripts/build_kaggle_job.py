#!/usr/bin/env python3
"""Render the Kaggle runner with workflow-dispatch inputs."""
import json
import os
from pathlib import Path

root = Path(__file__).resolve().parents[1]
template = (root / "kaggle" / "runner_template.py").read_text(encoding="utf-8")
prompt = os.environ["VIDEO_PROMPT"]
image_url = os.environ["FIRST_FRAME_URL"]
duration = int(os.environ.get("DURATION_SECONDS", "5"))

if not prompt.strip():
    raise SystemExit("VIDEO_PROMPT cannot be empty.")
if not image_url.startswith(("https://", "http://")):
    raise SystemExit("FIRST_FRAME_URL must be a public HTTP(S) URL.")
if duration < 1 or duration > 20:
    raise SystemExit("Pilot duration must be between 1 and 20 seconds.")

rendered = (
    template
    .replace("__PROMPT_JSON__", json.dumps(prompt))
    .replace("__IMAGE_URL_JSON__", json.dumps(image_url))
    .replace("__DURATION_JSON__", str(duration))
)
job = root / "kaggle_job"
job.mkdir(exist_ok=True)
(job / "main.py").write_text(rendered, encoding="utf-8")

metadata = {
    "id": f'{os.environ["KAGGLE_USERNAME"]}/framepack-free-video-lab',
    "title": "FramePack Free Video Lab",
    "code_file": "main.py",
    "language": "python",
    "kernel_type": "script",
    "is_private": True,
    "enable_gpu": True,
    "enable_internet": True,
    "dataset_sources": [],
    "competition_sources": [],
    "kernel_sources": [],
}
(job / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2) + "\\n", encoding="utf-8")
print("Prepared Kaggle kernel:", metadata["id"])

# CogVideoX Free Video Lab

An isolated image-to-video experiment using the official **CogVideoX-5B-I2V** Diffusers pipeline on Kaggle's free GPU tier. GitHub Actions orchestrates the job; Kaggle provides the GPU.

## Current pilot target

- Model: `zai-org/CogVideoX-5b-I2V`
- Task: image-to-video (I2V)
- Runtime: Kaggle GPU T4 ×2 pool; the first T4 is used with FP16 + sequential CPU offload
- Output: 49 frames at 8 FPS (about 6.1 seconds), 720×480
- Inference: 30 steps for the first pilot
- Audio: not generated; add voice/music in a separate editing step
- Artifact: MP4 stored in the GitHub Actions run for 7 days

This is a best-effort free-tier experiment. T4 compatibility is plausible, but actual generation must be proven by a completed Kaggle run and a decoded MP4. CPU offload can make inference slow.

## One-time setup

1. Ensure your Kaggle account can run GPU notebooks and has internet access.
2. In this repository, open **Settings → Secrets and variables → Actions**.
3. Add:
   - `KAGGLE_USERNAME`: your exact Kaggle username
   - `KAGGLE_API_TOKEN`: the API token from Kaggle account settings
4. Keep both secrets private; never commit them.

## Run

1. Open the **Actions** tab.
2. Select **Generate video with CogVideoX on Kaggle Free GPU**.
3. Select **Run workflow**.
4. Enter an English prompt describing the motion.
5. Supply a public HTTPS direct image URL (PNG/JPG). For this repository's sample image, use:
   `https://raw.githubusercontent.com/rohityawalkar04/framepack-free-video-lab/main/IMG_1713.png`
6. Start the workflow. On success, download `cogvideox-generated-video` from the run's Artifacts section.

## Runtime notes

- The first run downloads the model and dependencies. The model cache is directed to `/kaggle/temp` rather than the 20 GB autosaved `/kaggle/working` output area.
- The runner stops before model download if less than 26 GiB is free in `/kaggle/temp`.
- The runner does not replace Kaggle's CUDA-enabled PyTorch. It installs Diffusers, Transformers, Accelerate and video/image utilities, then runs `pip check`.
- The runner validates the input image, GPU, disk space, and final MP4 decode.
- CogVideoX is not a real-time generator. Do not assume a 6-second output will complete quickly.
- Kaggle free GPU availability, weekly quota, queue times, session limits, and storage can change. A successful workflow is not guaranteed.
- The model card documents CogVideoX I2V at 720×480 and 8 FPS. Its performance/memory figures are not a guarantee for T4 hardware.
- This pipeline does not generate voice, dialogue, sound effects, or captions.

## Troubleshooting

- **Kaggle authentication:** verify the username and regenerate the API token if needed.
- **GPU queue/availability:** retry later; Kaggle controls free GPU allocation.
- **Disk preflight failure:** the runner exits before downloading weights if temporary storage is insufficient.
- **Out of memory:** the current pilot uses sequential CPU offload and VAE tiling/slicing. If it still fails, we must reduce the model workload or use a smaller alternative; do not just remove the offload settings.
- **Dependency failure:** inspect the Kaggle kernel logs. PyTorch is intentionally left untouched.
- **No artifact:** inspect the GitHub Actions logs and Kaggle kernel logs; do not treat a queued or partially completed kernel as success.

## References

- [Official CogVideoX repository](https://github.com/zai-org/CogVideo)
- [CogVideoX-5B-I2V model card](https://huggingface.co/zai-org/CogVideoX-5b-I2V)
- [Kaggle GPU accelerator documentation](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md)

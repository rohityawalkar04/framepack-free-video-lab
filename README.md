# FramePack Free Video Lab

A small, isolated experiment for generating short image-to-video clips with the official [FramePack](https://github.com/lllyasviel/FramePack) project on Kaggle's free GPU tier. GitHub Actions submits and monitors the Kaggle job; **GitHub Actions does not provide the GPU**.

> **Start with a 5-second pilot.** This is an experimental pipeline, not a guarantee of free, uninterrupted or 120-second generation. Kaggle GPU availability, account limits, session limits, internet access and model-download time apply.

## Architecture

1. You manually start **Generate video on Kaggle Free GPU** in the Actions tab.
2. The workflow sends your prompt and a public first-frame image URL to a private Kaggle script kernel.
3. Kaggle enables GPU + internet, installs FramePack's dependencies, downloads the official model weights and generates an MP4.
4. GitHub Actions downloads the MP4 from Kaggle and stores it as a workflow artifact for 7 days.

The runner calls the official FramePack inference worker directly (without opening the desktop Gradio UI). It uses the official model and its default 25 sampling steps / TeaCache settings.

## One-time setup

### 1. Kaggle account and API token

- Sign in to [Kaggle](https://www.kaggle.com/).
- Confirm that your account can create and run GPU notebooks. Kaggle may require account verification before enabling accelerators.
- Open Kaggle account settings → API → create a new API token.
- Copy the token once. **Never commit it to this repository or paste it into chat.**

### 2. Add GitHub repository secrets

Open this repository → **Settings → Secrets and variables → Actions → New repository secret**.

Create these two secrets:

| Secret | Value |
|---|---|
| `KAGGLE_USERNAME` | Your Kaggle username (not your GitHub username unless they happen to match) |
| `KAGGLE_API_TOKEN` | The API token generated in Kaggle |

The Kaggle kernel is created as `<KAGGLE_USERNAME>/framepack-free-video-lab` and is private.

### 3. Run a 5-second pilot

- Open the **Actions** tab.
- Select **Generate video on Kaggle Free GPU**.
- Choose **Run workflow**.
- Enter an English prompt describing the action and scene.
- Enter a direct, publicly accessible HTTPS image URL (PNG/JPG) for the first frame. A normal web-page URL or a private Drive link will not work.
- Keep duration at **5** for the first test (allowed range: 1–20 seconds).
- Start the workflow and watch its logs.

When it succeeds, open the workflow run → **Artifacts** → download `framepack-generated-video`.

## Important limitations

- The first run must download FramePack model weights (the upstream project notes downloads exceeding 30 GB). This may consume a substantial part of a Kaggle session.
- The official FramePack project requires an NVIDIA GPU that supports both FP16 and BF16, and at least 6 GB VRAM. The workflow requests Kaggle's `NvidiaL4` accelerator because the previously requested T4 does not support BF16. L4 availability is not guaranteed on a free Kaggle account; if Kaggle rejects the accelerator or assigns an incompatible GPU, the run will stop during preflight before downloading the large model weights.
- Free GPU sessions are not guaranteed and can be interrupted or capped by Kaggle. GitHub Actions only orchestrates the remote job.
- The current workflow deliberately caps pilot duration at 20 seconds. Do not assume a 120-second job will finish within a free session. Test quality and speed first.
- FramePack is image-to-video: the first-frame image is required. Audio/dialogue generation is not included.
- Only use images you own or have permission to use. The image URL must be reachable by Kaggle.
- The generated video is kept as a GitHub Actions artifact for 7 days; it is not committed into the repository.

## Troubleshooting

- **Missing Kaggle secrets:** add both repository secrets exactly as named above.
- **Kaggle authentication/permission error:** check the Kaggle username and regenerate the API token if needed.
- **GPU unavailable / accelerator rejected:** verify that GPU access is enabled for your Kaggle account and that Kaggle makes an L4 available to your account. The free tier may not offer this accelerator at the time of the run.
- **Image download error:** use a direct HTTPS link to a public PNG/JPG.
- **Kernel fails during setup/model download:** inspect the Kaggle kernel logs. The first run is the heaviest because it downloads dependencies and model weights.
- **No MP4 artifact:** open the Actions run and inspect the Kaggle status/log output before retrying.

## Upstream references

- [Official FramePack repository and requirements](https://github.com/lllyasviel/FramePack)
- [Kaggle API documentation](https://www.kaggle.com/docs/api)
- [Kaggle CLI kernel commands](https://github.com/Kaggle/kaggle-cli/blob/main/skills/references/kernels.md)

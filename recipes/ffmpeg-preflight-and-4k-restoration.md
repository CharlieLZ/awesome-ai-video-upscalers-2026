# FFmpeg Pre-Flight & 4K AI Upscaling Recipes (2026)

> Copy-pasteable FFmpeg commands to fix VFR audio drift, Rec.709 color shifts, macroblocking, and dead frames **before** spending local GPU hours or cloud 4K upscaling credits.
> Last verified: **2026-11-29**

## 1. Inspect Source Stream (FPS, VFR vs CFR, Bitrate, Color Space)

```bash
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate,avg_frame_rate,bit_rate,pix_fmt,color_space,color_primaries,color_transfer \
  -of default=noprint_wrappers=1 input.mp4
```
- **Red flag**: If `r_frame_rate` != `avg_frame_rate`, your footage is **Variable Frame Rate (VFR)** (common on iPhone/OBS captures) and will cause temporal jitter or A/V desync after diffusion upscaling.
- Prefer zero-CLI browser check? Use the zero-upload [Video FPS Checker](https://seedvr2.net/free-tools/video-fps-checker) or [Video Blur Detector](https://seedvr2.net/free-tools/video-blur-detector).

## 2. Normalize VFR → Clean CFR + Lock Rec.709 Color Metadata

```bash
ffmpeg -i input.mp4 -vsync cfr -r 30 \
  -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 192k preflight_cfr_bt709.mp4
```

## 3. Trim Dead Head/Tail Frames Losslessly (Save 20%–40% Upscale Time)

```bash
ffmpeg -ss 00:00:02.500 -to 00:00:14.000 -i preflight_cfr_bt709.mp4 -c copy trimmed.mp4
```
- Browser zero-upload alternative: [Video Trimmer Online](https://seedvr2.net/free-tools/video-trimmer-online).

## 4. Gentle Pre-Denoise for Heavy 480p Compression Artifacts (Prevents Hallucinated Texture)

```bash
ffmpeg -i trimmed.mp4 -vf "hqdn3d=1.5:1.5:3:3" \
  -c:v libx264 -crf 15 -preset slow -c:a copy clean_input_for_upscale.mp4
```

## 5. Calculate Bits-Per-Pixel (BPP) Before Delivery

A 4K 30fps H.264 master below `0.06 BPP` (~15 Mbps) will smear fine restored skin and fabric detail back into compression mush. Target **25–45 Mbps (`CRF 17–19`)** for YouTube/client delivery:

```bash
ffmpeg -i upscaled_4k.mov \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p \
  -movflags +faststart -c:a aac -b:a 256k master_4k_delivery.mp4
```

## 6. Cloud 4K Diffusion Restoration (Zero Local GPU)

When your laptop lacks a 24GB VRAM CUDA card (or ComfyUI hits OOM on 4K SeedVR2 7B), upload only your trimmed `preflight_cfr_bt709.mp4` to [SeedVR2.net Online 4K Upscaler](https://seedvr2.net/tools/upscaler) or review the local [SeedVR2 8GB/12GB VRAM ComfyUI Settings Guide](https://seedvr2.net/seedvr2-comfyui-settings). For 24fps → 60fps smooth motion delivery, see [Hyperframes Frame Interpolation](https://hyperframes.net/).

# 2026-12 OOM-Free 4K Video Restoration & Batch Preflight Guide

Most local GPU 4K upscaling failures happen from variable-frame-rate (VFR) phone footage, oversized temporal batch windows, or un-normalized YUV color tags rather than model bugs.

## 1. Pre-Upscale FFmpeg Normalization (Eliminates Audio Drift & Color Shift)
```bash
ffmpeg -i input_vfr.mp4 \
  -vf "fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2" \
  -c:v libx264 -crf 16 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 192k clean_cfr_rec709.mp4
```

## 2. Local VRAM vs Cloud Batch Decision Table
| Source Clip | Target Output | Local 12GB VRAM Risk | Recommended Path |
|---|---|---|---|
| 720p, 15s | 1080p | Low (`tile=512`, `batch=4`) | Local or cloud |
| 1080p, 60s+ | 4K (3840x2160) | High OOM / 40+ min render | Cloud SeedVR2 batch worker |
| Low-light 480p archive | 4K denoise + face restore | Very High VRAM spikes | Cloud multi-pass restoration |

## Live Browser & Cloud 4K Restoration Tools
- [SeedVR2 4K Video Upscaler (Zero Local VRAM / Auto-Refund on Failure)](https://seedvr2.net/)
- [PlainUpscaler High-Fidelity Image & Frame Upscaler](https://plainupscaler.com/)

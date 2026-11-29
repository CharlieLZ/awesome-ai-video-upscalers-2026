# 2026 AI Video Upscaler Decision Matrix

> Machine-readable JSON version: [`2026-upscaler-decision-matrix.json`](2026-upscaler-decision-matrix.json) · Updated **2026-11-29**

| Source Footage | Primary Failure Mode | Recommended Pipeline | What to Avoid |
|---|---|---|---|
| **AI-generated 480p/720p clips (Kling, Seedance, Veo, Sora)** | Temporal shimmer, soft facial texture, low micro-contrast | SeedVR2 3B/7B diffusion temporal restoration (cloud or 24GB local) | Frame-by-frame GAN upscalers (causes flicker & plastic skin) |
| **Legacy VHS / 480i interlaced home video** | Interlacing combs, chroma bleed, heavy tape noise | FFmpeg bwdif deinterlace -> mild hqdn3d -> diffusion 2x-4x upscale | Upscaling before deinterlacing (permanently bakes comb lines) |
| **24fps cinematic clips needing 60fps slow-mo or sports smoothness** | Motion judder and frame-blending ghosting | Optical-flow / AI frame interpolation first, then 4K upscale | NLE frame blending without optical flow |
| **Clean still photography / e-commerce product shots** | Low resolution thumbnails or JPEG ringing | Dedicated high-res image upscaler preserving edges & text | Video temporal models on single stills (unnecessary overhead) |
| **Screen recordings & UI tutorials (1080p -> 4K)** | Sub-pixel text blur and chroma subsampling | Integer/Lanczos sharp scaling + lossless yuv444p capture | Heavy generative diffusion (distorts small UI letters) |

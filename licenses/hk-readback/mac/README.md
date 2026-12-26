---
base_model: koelony/Qwen3-ASR-1.7B-Cantonese-HK
base_model_relation: quantized
language:
- yue
- zh
- en
license: apache-2.0
library_name: mlx-audio
pipeline_tag: automatic-speech-recognition
tags:
- mlx
- mlx-audio
- apple-silicon
- 8-bit
- qwen3-asr
- cantonese
- yue-HK
- code-switching
---

# Qwen3-ASR-1.7B-Cantonese-HK-MLX-8bit

This is a clean **8-bit MLX quantization** (`affine`, `bits=8`, `group_size=64`) of [`koelony/Qwen3-ASR-1.7B-Cantonese-HK`](https://huggingface.co/koelony/Qwen3-ASR-1.7B-Cantonese-HK) (v2.1, full-parameter Hong Kong Cantonese + English code-switching fine-tune of `Qwen/Qwen3-ASR-1.7B`) by **Koelony** ([@joe2643](https://huggingface.co/joe2643)), converted for Apple Silicon inference via [`mlx-audio`](https://github.com/Blaizzy/mlx-audio).

## Why This Quantization Exists

Built for [Subpapaya](https://github.com/AFewWordsFromLeo/Subpapaya) (`v1.0.1+`) after benchmarking across 10 real-world Hong Kong Cantonese videos (~39 minutes total across short-form clips, explainers, outdoor demos and long-form reviews from the **Leo#講兩句** channel):

- **Why Koelony's fine-tune:** Beat stock `mlx-community/Qwen3-ASR-1.7B-8bit` on **10 out of 10 videos** (+0.94/10 average quality score: 8.35 vs 7.41), cut Simplified Chinese character leakage by **97%+** (154 → 4 chars across 39 minutes), captured **+11% more** Cantonese–English code-switching terms, and worked cleanly with `Qwen3-ForcedAligner-0.6B-8bit`.
- **Why a standalone MLX 8-bit build:** Upstream publishes BF16 / GGUF / FP8 / NVFP4 weights (no official MLX 8-bit repo), and pulling the upstream BF16 repo downloads bundled duplicate ComfyUI weights (~8.17 GB total), runs **42–46% slower** than 8-bit, and uses **~1.5 GB more peak RAM** (8.8 GB vs 7.8 GB on Apple M4 Pro) with no measurable accuracy gain. Stripping non-MLX files and quantizing to 8-bit keeps downloads to **~2.3 GB** (>70% smaller), matches the exact memory footprint of stock `Qwen3-ASR-1.7B-8bit`, and runs ~4% faster.

## Highlights

- **Native Hong Kong Traditional Cantonese**: Directly outputs Hong Kong colloquial Traditional Chinese (`係`, `喺`, `嘅`, `咗`, `啲`, `嘢`, `嚟`, `㗎`, `畀`) with accurate Cantonese–English code-switching.
- **Hotword / Context Biasing (v2.1)**: Retains upstream v2.1 domain-vocabulary biasing alignment.
- **Drop-in Replacement**: Compatible with `mlx-audio` and `Qwen3-ForcedAligner-0.6B-8bit`.

## Conversion Details

Converted directly from [`koelony/Qwen3-ASR-1.7B-Cantonese-HK`](https://huggingface.co/koelony/Qwen3-ASR-1.7B-Cantonese-HK) using `mlx_audio.convert`:

```bash
python3 -m mlx_audio.convert \
  --hf-path koelony/Qwen3-ASR-1.7B-Cantonese-HK \
  --mlx-path ./Qwen3-ASR-1.7B-Cantonese-HK-MLX-8bit \
  --quantize --q-bits 8 --model-domain stt
```

Non-MLX files (`comfyui/`, `trainer_state.json`) were removed to keep downloads minimal (~2.3 GB total).

## Quick Start (`mlx-audio`)

```python
from mlx_audio.stt.utils import load_model

model = load_model("AFewWordsFromLeo/Qwen3-ASR-1.7B-Cantonese-HK-MLX-8bit")
result = model.generate(
    "audio_16k_mono.wav",
    language="Cantonese",
    context="香港廣東話影片，夾雜英文術語。",
)
print(result.text)
```

## Credits & License

- **Upstream Fine-Tune Creator**: **Koelony** / [@joe2643](https://huggingface.co/joe2643) — [`koelony/Qwen3-ASR-1.7B-Cantonese-HK`](https://huggingface.co/koelony/Qwen3-ASR-1.7B-Cantonese-HK) ([GitHub](https://github.com/koelony/qwen3-asr-cantonese-hk))
- **Base Model**: [`Qwen/Qwen3-ASR-1.7B`](https://huggingface.co/Qwen/Qwen3-ASR-1.7B)
- **License**: Apache-2.0 (inherited from upstream)

---
base_model: Qwen/Qwen3-ASR-1.7B
base_model_relation: finetune
language:
- yue
- zh
- en
license: apache-2.0
pipeline_tag: automatic-speech-recognition
tags:
- qwen3-asr
- cantonese
- yue-HK
- speech-to-text
- speech-recognition
- hong-kong
- code-switching
- comfyui
---

<a href="https://koelony.com">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/koelony/qwen3-asr-cantonese-hk/main/assets/koelony-lockup-inverse.svg">
    <img src="https://raw.githubusercontent.com/koelony/qwen3-asr-cantonese-hk/main/assets/koelony-lockup.svg" alt="Koelony" width="220">
  </picture>
</a>

# Qwen3-ASR-1.7B-Cantonese-HK

[![Live Demo](https://img.shields.io/badge/Live%20Demo-demo.koelony.com-d0201a)](https://demo.koelony.com)
[![Koelony ASR](https://img.shields.io/badge/Project-koelony.com%2Fasr-1f2937)](https://koelony.com/asr/)
[![GitHub](https://img.shields.io/badge/GitHub-qwen3--asr--cantonese--hk-181717?logo=github)](https://github.com/koelony/qwen3-asr-cantonese-hk)
[![Buy Me a Lemon Tea](https://img.shields.io/badge/%F0%9F%8D%8B%20Buy%20Me%20a%20Lemon%20Tea-ffdd00)](https://buymeacoffee.com/joe2643)

**Live Demo:** [demo.koelony.com](https://demo.koelony.com) · **Project Page:** [koelony.com/asr/](https://koelony.com/asr/) · **GitHub:** [koelony/qwen3-asr-cantonese-hk](https://github.com/koelony/qwen3-asr-cantonese-hk) · **Author:** [@joe2643](https://huggingface.co/joe2643)

Open-weight **Cantonese ASR (speech-to-text) model** for Hong Kong Cantonese mixed with English.
香港廣東話（粵語）語音識別模型，支援中英夾雜，將語音轉做文字。

Full-parameter fine-tune of [`Qwen/Qwen3-ASR-1.7B`](https://huggingface.co/Qwen/Qwen3-ASR-1.7B) (revision `7278e1e`) for **Hong Kong Colloquial Cantonese (`yue-HK`) + English code-switching**, with **context / hotword vocabulary biasing** support.
It natively outputs **Hong Kong Traditional Chinese** with colloquial characters (`係`, `喺`, `嘅`, `咗`, `㗎`, `閂`) and keeps English words in English.

This repo holds the original **BF16 weights** in Hugging Face Transformers format (`config.json` + `model.safetensors`).
It is a full fine-tune, so there is no separate LoRA / PEFT adapter.

**Current version: v2.1 (2026-11-14)** — adds context / domain-vocabulary biasing alignment (reducing short-utterance + long-glossary CER from `21.88%` to `7.19%` with `0.0%` prompt parroting) and improves 5 of 6 standard Cantonese benchmarks over v2 (v2 is revision [`5c1df898`](https://huggingface.co/koelony/Qwen3-ASR-1.7B-Cantonese-HK/tree/5c1df898), v1 is revision `399c5ef`).
**GitHub:** [koelony/qwen3-asr-cantonese-hk](https://github.com/koelony/qwen3-asr-cantonese-hk) (quick start, client and evaluation scripts).

## Other formats

| Repo | Format | For |
|---|---|---|
| this repo | BF16, Transformers (v2.1) | `transformers`, `qwen-asr`, vLLM, further fine-tuning, conversion |
| this repo, `comfyui/` | BF16, ComfyUI-Drama3 layout (v2.1) | [ComfyUI-Drama3](https://github.com/PedroMarinhoDev/ComfyUI-Drama3) native Qwen3-ASR loader |
| [`-GGUF`](https://huggingface.co/koelony/Qwen3-ASR-1.7B-Cantonese-HK-GGUF) | GGUF `Q4_K_M` / `Q6_K` / **`Q6_K_H` (recommended)** / `Q8_0` + `mmproj` (v2.1); plus [`transcribe-cpp/`](https://huggingface.co/koelony/Qwen3-ASR-1.7B-Cantonese-HK-GGUF/tree/main/transcribe-cpp) single-file GGUF (`Q8_0` / `Q6_K` / `Q4_K_M`, no `mmproj`) | `llama.cpp` (`llama-server`), Munia; also compatible with [`transcribe.cpp`](https://github.com/handy-computer/transcribe.cpp) / Hex (macOS) |
| [`-FP8`](https://huggingface.co/koelony/Qwen3-ASR-1.7B-Cantonese-HK-FP8) | FP8 W8A8 (compressed-tensors, v2) | vLLM, more KV-cache room |
| [`-NVFP4`](https://huggingface.co/koelony/Qwen3-ASR-1.7B-Cantonese-HK-NVFP4) | NVFP4A16 (compressed-tensors, v2) | vLLM, smallest and fastest |

## Benchmark (Character Error Rate, greedy, BF16 `transformers`)

| Test Set | Stock `Qwen3-ASR-1.7B` | v1 | v2 | **v2.1 (this)** | `whisper-large-v3` |
|---|---:|---:|---:|---:|---:|
| FLEURS (`yue_hant_hk`) | 4.20% | 4.00% | 3.95% | **3.89%** | 20.97% |
| Common Voice `yue` | 5.46% | **3.80%** | 3.86% | 3.94% | 36.44% |
| Common Voice 23 `zh-HK` | 7.65% | 5.18% | 5.09% | **5.02%** | 41.76% |
| MDCC | 4.25% | 2.53% | 2.49% | **2.47%** | 34.52% |
| LegCo (HK Legislative Council) | 7.22% | 7.17% | **7.16%** | **7.16%** | 32.15% |
| MCE (Cantonese-English Code-Switching) | 11.74% | 5.61% | 5.62% | **5.52%** | 24.00% |

### Held-Out YouTube Test Suite (`T1`, 1,292 Segments, Script-Neutral `L1_PURE_NEUTRAL` MER)

To avoid penalisations caused by OpenCC `s2hk` character-conversion artifacts on simplified outputs from the stock model, cross-model comparisons use script-neutral Mixed Error Rate (`L1_PURE_NEUTRAL`: Hong Kong pure variant normalisation + uniform `t2s` folding, while strictly keeping written/spoken lexical errors such as `的/嘅` and `是/係` distinct):

| Arm (`BF16`, `language="Cantonese"`) | `T1 Pooled` (1,292) ↓ | `legacy` (279) | `jimpae` (431) | `unseen` (582) | `code_switch` | EN Word Recall ↑ | Simplified % ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stock `Qwen3-ASR-1.7B` | 14.28% | 12.26% | 19.80% | 12.25% | 14.95% | 63.53% | *(simplified)* |
| **`v2.1` (this)** | **12.33%** | **10.05%** | **18.47%** | **10.09%** | **12.66%** | **76.22%** | 0.20% |

### Context / Hotword Vocabulary Biasing Benchmark

- **210-clip biasing suite**:

| Condition (70 clips each) | v2 CER | **v2.1 CER** | v2.1 Prompt Parroting |
|---|---:|---:|---:|
| Short command + long glossary (`short_long_prompt`) | 21.88% | **7.19%** | **0.0%** |
| Homophone / domain target hit (`hit_homo`) | 7.50% | **6.54%** | **0.0%** |
| Pure distractor glossary (`pure_distractor`) | 10.14% | **10.02%** | **0.0%** |

- **Held-out HK entity probe (`entity_probe_v1`: `220` utterances, `271` mentions, `20` distractors/utt)**:
  - **`v2.1` BF16**: entity recall **`89.67% → 94.83%`**, **`fix-rate 53.57%`** (`15/28`), `break-rate 0.41%`, distractor **false-copy `0.00%` (`0/4,400`)**.

Before scoring standard benchmarks, text is converted to Simplified (OpenCC `t2s`), numbers are normalised and spaces removed. Language is forced to Cantonese.
Only Cantonese and Cantonese–English speech were evaluated; other languages may be worse than the stock model.

## Usage (`qwen-asr`, Transformers backend)

```python
import torch
from qwen_asr import Qwen3ASRModel  # pip install qwen-asr

asr = Qwen3ASRModel.from_pretrained("koelony/Qwen3-ASR-1.7B-Cantonese-HK",
                                    dtype=torch.bfloat16, device_map="cuda:0", max_new_tokens=256)
# Recommended: keep language="Cantonese" forced for Hong Kong Cantonese + English code-switching
print(asr.transcribe(audio="sample.wav", language="Cantonese")[0].text)

# Optional hotword / domain vocabulary biasing (comma-separated)
print(asr.transcribe(
    audio="command.wav",
    language="Cantonese",
    context="閂燈, 開燈, 閂冷氣, OraType, GitHub, PR",
)[0].text)
```

### Deployment Best Practices (Voice Activity & Non-Speech Guard)
- **Language parameter**: Keep `language="Cantonese"` forced. Leaving `language=None` showed no significant code-switching improvement (`-0.06 pt`) while risking language misdetection on short/noisy clips.
- **Non-speech & silence filtering**: Like stock Qwen3-ASR (`100%` raw triggers on synthetic silence/ambient `T3`), the fine-tuned model can emit conversational HK priors such as `"我哋嘅生活，就係咁樣嘅。"` (`53.5%` raw on synthetic `T3` BF16, `1.0%` after guard) when fed pure silence or steady noise. Always pair inference with an energy/VAD gate (`RMS` / `FireRedVAD`) and a rate-aware hallucination filter for known `"我哋嘅生活…"` prefixes + extreme token-rate loops.

## ComfyUI (ComfyUI-Drama3)

`comfyui/qwen3_asr_1.7b_cantonese_hk_bf16.safetensors` was made with ComfyUI-Drama3's own converter (commit `8cb3c64`):

```sh
hf download koelony/Qwen3-ASR-1.7B-Cantonese-HK comfyui/qwen3_asr_1.7b_cantonese_hk_bf16.safetensors --local-dir ComfyUI/models/asr
```

Put it in `ComfyUI/models/asr/` and pick it in **Load Qwen3-ASR**; set `language` to Cantonese in **Qwen3-ASR Transcribe**.

## Used by

- [Munia](https://koelony.com/munia/): a free, open-source voice keyboard for macOS and Windows. For Cantonese dictation, Munia can download a pinned `Q6_K` build and `mmproj-Q8_0` audio projector from the corresponding GGUF repository.

## Support

If this model is useful to you, consider buying me a lemon tea (請飲杯檸檬茶) to support future open-source Cantonese speech training runs: **[buymeacoffee.com/joe2643](https://buymeacoffee.com/joe2643)** 🍋

## Credits

- Fine-tuning, quantization, and GGUF export: [@joe2643](https://github.com/joe2643) ([HF](https://huggingface.co/joe2643))
- Fine-tuning strategy, data collection direction: [@sennett-lau](https://github.com/sennett-lau)
- ComfyUI conversion tool: [ComfyUI-Drama3](https://github.com/PedroMarinhoDev/ComfyUI-Drama3) by PedroMarinhoDev

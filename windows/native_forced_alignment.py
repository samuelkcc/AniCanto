"""Run the pinned 4-bit alignment checkpoint with the Windows Torch runtime."""
from pathlib import Path


def windows_weight_name(name):
    if name == "lm_head.weight":
        return "score.weight"
    if name.startswith("audio_tower.proj1."):
        return name.replace("audio_tower.proj1.", "model.multi_modal_projector.linear_1.")
    if name.startswith("audio_tower.proj2."):
        return name.replace("audio_tower.proj2.", "model.multi_modal_projector.linear_2.")
    if name.startswith("model."):
        return "model.language_model." + name.removeprefix("model.")
    return "model." + name


def load_weights(model, file):
    """Expand MLX affine groups as each layer loads. Keep the download packed."""
    import torch
    from safetensors import safe_open

    pending = dict(model.named_parameters())
    with safe_open(file, framework="pt", device="cpu") as source, torch.no_grad():
        keys = set(source.keys())
        for name in sorted(keys):
            if name.endswith((".scales", ".biases")):
                continue
            target = pending.pop(windows_weight_name(name))
            value = source.get_tensor(name)
            stem = name.removesuffix(".weight")
            if name.endswith(".weight") and stem + ".scales" in keys:
                scales, biases = map(source.get_tensor, (stem + ".scales", stem + ".biases"))
                # Split packed rows in groups to bound intermediate allocation for embeddings.
                for start in range(0, target.shape[0], 1024):
                    end = min(target.shape[0], start + 1024)
                    packed = value[start:end].to(torch.int64)
                    shifts = torch.arange(0, 32, 4, dtype=torch.int64)
                    quantized = ((packed[..., None] >> shifts) & 15).reshape(end - start, -1, 64)
                    expanded = quantized.to(torch.float32) * scales[start:end, :, None] + biases[start:end, :, None]
                    target[start:end].copy_(expanded.reshape(end - start, -1))
            elif name.startswith("audio_tower.conv2d") and value.ndim == 4:
                target.copy_(value.permute(0, 3, 1, 2))
            else:
                target.copy_(value)
    if pending:
        raise ValueError("Forced alignment checkpoint is incomplete.")


def aligner(path):
    import torch
    from transformers import AutoConfig, AutoModelForTokenClassification, AutoProcessor

    path = Path(path)
    processor = AutoProcessor.from_pretrained(str(path), local_files_only=True)
    config = AutoConfig.from_pretrained(str(path), local_files_only=True)
    model = AutoModelForTokenClassification.from_config(config, dtype=torch.float16)
    load_weights(model, path / "model.safetensors")
    model.eval()

    def align(audio, text):
        inputs, words = processor.prepare_forced_aligner_inputs(audio=audio, transcript=text, language="Japanese")
        with torch.inference_mode():
            output = model(**inputs.to(model.device, model.dtype))
        timestamps = processor.decode_forced_alignment(
            logits=output.logits, input_ids=inputs["input_ids"], word_lists=words,
            timestamp_token_id=model.config.timestamp_token_id,
        )[0]
        return [dict(text=w["text"], start=w["start_time"], end=w["end_time"]) for w in timestamps]

    return align

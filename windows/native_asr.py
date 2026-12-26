"""Official Transformers-native Qwen ASR. Expected dialogue is never a prompt."""
import os
from pathlib import Path
from types import SimpleNamespace


class NativeASR:
    def __init__(self,model,processor):self.model,self.processor=model,processor
    def generate(self,audio,language=None,max_tokens=256,verbose=False):
        import numpy as np
        import torch
        audio=np.asarray(audio,dtype=np.float32)
        if audio.ndim!=1 or not len(audio) or not np.isfinite(audio).all():raise ValueError('Invalid ASR waveform.')
        # No transcript, expected text or hotwords are supplied to independent QA.
        kwargs=dict(audio=audio)
        if language:kwargs['language']=language
        inputs=self.processor.apply_transcription_request(**kwargs).to(self.model.device,self.model.dtype)
        with torch.inference_mode():ids=self.model.generate(**inputs,max_new_tokens=max(16,min(512,int(max_tokens))))
        generated=ids[:,inputs['input_ids'].shape[1]:]
        parsed=self.processor.decode(generated,return_format='parsed')[0]
        if not isinstance(parsed,dict):raise ValueError('ASR returned malformed transcription.')
        return SimpleNamespace(text=str(parsed.get('transcription','')),language=str(parsed.get('language','')))


def hk_key(key):
    for before, after in [('thinker.audio_tower.proj1.', 'model.multi_modal_projector.linear_1.'),
                          ('thinker.audio_tower.proj2.', 'model.multi_modal_projector.linear_2.'),
                          ('thinker.audio_tower.', 'model.audio_tower.'),
                          ('thinker.model.', 'model.language_model.')]:
        if key.startswith(before):
            return after + key[len(before):]
    raise ValueError('Unexpected Hong Kong ASR tensor: '+key)


def load(root,variant=None):
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    from model_catalog import resolve,selected
    variant=variant or selected(root,'asr')
    if variant not in ('asr-native-1.7b','hk-asr-native'):raise ValueError('Select the native Windows ASR model; MLX weights are incompatible.')
    folder=resolve(root,variant)
    import torch
    from transformers import AutoProcessor,AutoModelForMultimodalLM
    from compute_policy import torch_device
    device=torch_device(torch,root,'qwen-asr',minimum_gb=4.5)
    dtype=torch.bfloat16 if device!='cpu' and torch.cuda.is_bf16_supported() else torch.float16 if device!='cpu' else torch.float32
    options=dict(device_map=device,dtype=dtype,local_files_only=True,attn_implementation='sdpa')
    if variant=='hk-asr-native':
        from safetensors.torch import load_file
        from transformers import AutoConfig
        weights=load_file(str(folder/'model.safetensors'),device='cpu')
        # Use the pinned HF architecture and processor, never the source model weights.
        folder=resolve(root,'asr-native-1.7b')
        config=AutoConfig.from_pretrained(str(folder),local_files_only=True)
        model,report=AutoModelForMultimodalLM.from_pretrained(None,config=config,
            state_dict={hk_key(k):v for k,v in weights.items()},output_loading_info=True,**options)
        if (set(report.get('missing_keys',[]))-{'lm_head.weight'} or report.get('unexpected_keys')
                or report.get('mismatched_keys') or report.get('error_msgs')):
            raise ValueError('Incomplete Hong Kong ASR weights.')
        model.tie_weights()
    else:
        model=AutoModelForMultimodalLM.from_pretrained(str(folder),**options)
    processor=AutoProcessor.from_pretrained(str(folder),local_files_only=True)
    return NativeASR(model,processor)

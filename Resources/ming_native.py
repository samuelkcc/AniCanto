"""Ming Q8 voice cloning. Use the local audio.cpp C ABI in the worker process."""
import ctypes as c
from pathlib import Path


MODEL = 'ming3-0.5b-q8'
PIN = '2eb8d37c7f10672e69c8aa33091baa04c461b66c'
FILE = 'ming-3.0-tts-0.5b-q8_0.gguf'
REVISION = MODEL + '-' + PIN + '-audiocpp-97530273-1'
P, S, I, Z = c.c_void_p, c.c_char_p, c.c_int, c.c_size_t
FP = c.POINTER(c.c_float)


class Backend(c.Structure):
    _fields_ = [('backend', S), ('device', I), ('threads', I)]


class NativeMing:
    def __init__(self, weights, library=None):
        library = library or Path(__file__).resolve().parent.parent/'tools'/'anicanto_ming.dll'
        self.lib = c.CDLL(str(library))
        for name, ret, args in (
            ('last_error', S, ()), ('registry_create', I, (S, P)),
            ('model_load', I, (P, S, P, P, P)), ('session_create', I, (P, S, S, P, P, P)),
            ('request_create', P, ()), ('request_set_text', I, (P, S, S)),
            ('request_set_option', I, (P, S, S)), ('request_set_voice_audio', I, (P, FP, Z, I, I)),
            ('session_run', I, (P, P, P)), ('result_audio', I, (P, P, P, P, P)),
            *((kind+'_free', None, (P,)) for kind in ('registry','model','session','request','result'))
        ):
            fn = getattr(self.lib, 'audiocpp_'+name)
            fn.restype, fn.argtypes = ret, args
            setattr(self, name, fn)
        self.registry, self.model, self.session = P(), P(), P()
        try:
            self.check(self.registry_create(None, c.byref(self.registry)))
            self.check(self.model_load(self.registry, str(weights).encode(), None, None, c.byref(self.model)))
            backend = Backend(b'cpu', 0, 4)
            self.check(self.session_create(self.model, b'clon', b'offline', c.byref(backend), None, c.byref(self.session)))
        except Exception:
            self.close()
            raise

    def check(self, status):
        if status:
            raise RuntimeError((self.last_error() or b'Ming inference failed').decode(errors='replace'))

    def close(self):
        for name in ('session','model','registry'):
            h = getattr(self,name)
            if h:
                getattr(self,name+'_free')(h)
                setattr(self,name,None)

    def generate(self, text, language, reference, transcript, seed):
        import numpy as np
        import soundfile as sf
        if isinstance(reference,(str,Path)):
            data,rate=sf.read(reference,dtype='float32',always_2d=True)
            data=data.mean(axis=1)
        else:
            data,rate=reference,44100
        data=np.ascontiguousarray(data,dtype=np.float32)
        if not data.size or not np.isfinite(data).all() or not transcript.strip() or not text.strip():
            raise ValueError('Missing reference or script for Ming.')
        options={'reference_text':transcript,'seed':str(seed)}
        if language=='yue':
            options.update(template_name='dialect',dialect='cantonese')
        elif language in ('en','zh'):
            options.update(template_name='multilingual')
        else:
            raise ValueError('Unsupported Ming language.')
        req=self.request_create()
        if not req:
            raise RuntimeError('Cannot allocate Ming request.')
        result=P()
        try:
            self.check(self.request_set_text(req,text.encode(),b'zh' if language=='yue' else language.encode()))
            for k,v in options.items():
                self.check(self.request_set_option(req,k.encode(),v.encode()))
            self.check(self.request_set_voice_audio(req,data.ctypes.data_as(FP),len(data),rate,1))
            self.check(self.session_run(self.session,req,c.byref(result)))
            samples,frames,hz,channels=FP(),Z(),I(),I()
            self.check(self.result_audio(result,c.byref(samples),c.byref(frames),c.byref(hz),c.byref(channels)))
            if not samples or not frames.value or hz.value!=44100 or channels.value!=1:
                raise ValueError('Invalid Ming PCM format.')
            return np.ctypeslib.as_array(samples,shape=(frames.value,)).copy()
        finally:
            if result:self.result_free(result)
            self.request_free(req)

"""Run a local FFmpeg pass with an output-time inactivity limit."""

import subprocess
import time


def output_time(path):
    try:
        with path.open('rb') as stream:
            stream.seek(max(0, stream.seek(0, 2) - 8192))
            text = stream.read()
    except FileNotFoundError:
        return 0
    stamps = []
    for line in text.splitlines():
        if line.startswith(b'out_time_us='):
            value = line.partition(b'=')[2]
            if value.isdigit():
                stamps.append(int(value))
    return max(stamps, default=0)


def run(command, progress_path, on_progress, check, idle_seconds=300):
    progress_path.unlink(missing_ok=True)
    args = [str(value) for value in command]
    args[1:1] = ['-nostdin', '-nostats', '-stats_period', '2', '-progress', str(progress_path)]
    child = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    last_time = 0
    last_advance = time.monotonic()
    try:
        while True:
            check()
            try:
                _, error = child.communicate(timeout=1)
                finished = True
            except subprocess.TimeoutExpired:
                finished = False
            current = output_time(progress_path)
            if current > last_time:
                last_time = current
                last_advance = time.monotonic()
                on_progress(current / 1_000_000)
            if finished:
                if child.returncode:
                    raise RuntimeError(error.decode(errors='replace').strip()[-2000:]
                                       or f'FFmpeg exited with code {child.returncode}.')
                return
            if time.monotonic() - last_advance >= idle_seconds:
                raise RuntimeError('FFmpeg did not advance its output audio clock.')
    finally:
        if child.poll() is None:
            child.kill()
            child.communicate()
        progress_path.unlink(missing_ok=True)

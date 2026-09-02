import numpy as np
import threading


class Mixer:
    """Mixes together all currently-playing one-shot samples."""

    def __init__(self):
        self.voices = []  # list of [data, position]
        self.lock = threading.Lock()

    def trigger(self, data):
        with self.lock:
            self.voices.append([data, 0])

    def render(self, frames):
        """Return an (frames, 2) float32 block mixing all active voices."""
        out = np.zeros((frames, 2), dtype=np.float32)
        with self.lock:
            still_active = []
            for data, pos in self.voices:
                remaining = len(data) - pos
                n = min(frames, remaining)
                out[:n] += data[pos:pos + n]
                pos += n
                if pos < len(data):
                    still_active.append([data, pos])
            self.voices = still_active
        return out

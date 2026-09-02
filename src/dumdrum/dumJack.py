import sys
import time

import jack
import numpy as np
import soundfile as sf

from dumdrum.config import Config
from dumdrum.mixer import Mixer


class DumJack:
    def __init__(self):
        self.config = Config()
        self.client = jack.Client(self.config.client_name)

    def close(self):
        if self.client: self.client.close()


    def connect(self, midi_inport, out_l, out_r):
        """Connect our ports to Pisound's MIDI input and the system audio output."""
        midi_sources = [
            p for p in self.client.get_ports(is_midi=True, is_output=True)
            if self.config.midi_source.lower() in p.name.lower() and "ctl" not in p.name.lower()
        ]
        if midi_sources:
            self.client.connect(midi_sources[0], midi_inport)
            print(f"connected {midi_sources[0].name} -> {midi_inport.name}")
        else:
            print(f"WARNING: no MIDI source matching '{self.config.midi_source}' found!")

        audio_dests = [
            p for p in self.client.get_ports(is_audio=True, is_input=True)
            if self.config.audio_dest.lower() in p.name.lower()
        ]
        audio_dests.sort(key=lambda p: p.name)
        if len(audio_dests) >= 2:
            self.client.connect(out_l, audio_dests[0])
            self.client.connect(out_r, audio_dests[1])
            print(f"connected {out_l.name} -> {audio_dests[0].name}")
            print(f"connected {out_r.name} -> {audio_dests[1].name}")
        else:
            print(f"WARNING: no audio destination matching '{self.config.audio_dest}' found!")


    def run(self, listen_only):
        print(f"JACK sample rate: {self.client.samplerate}, block size: {self.client.blocksize}")

        midi_inport = self.client.midi_inports.register("midi_in")
        out_l = self.client.outports.register("out_L")
        out_r = self.client.outports.register("out_R")

        samples = {}
        if not listen_only:
            samples = self.load_samples()

        if not listen_only and not samples:
            print("NO SAMPLES LOADED")
            print("check your config - sample_base_dir and active_drum_machine")
            sys.exit(1)

        mixer = Mixer()

        @self.client.set_process_callback
        def process(frames):
            NOTE_ON = 0x90
            for offset, data in midi_inport.incoming_midi_events():
                data = bytes(data)
                if len(data) < 3: continue
                status = data[0]
                message = status & 0xF0
                channel = status & 0x0F
                note = str(data[1])
                velocity = data[2]

                if not (message == NOTE_ON and velocity > 0): continue

                if listen_only:
                    print(f"note_on  channel={channel}  note={note}  velocity={velocity}")
                    continue

                if self.config.midi_channel is not None and channel != self.config.midi_channel: continue

                if note not in samples:
                    print(f"note {note} not found in samples")
                    continue

                mixer.trigger(samples[note])
                print(f"triggered note {note} (velocity {velocity})")

            if listen_only: return

            block = mixer.render(frames)
            out_l.get_array()[:] = block[:, 0]
            out_r.get_array()[:] = block[:, 1]

        with self.client:
            self.connect(midi_inport, out_l, out_r)
            mode = "listening for MIDI (no playback)" if listen_only else "ready to trigger samples..."
            print(f"\n{mode}. Ctrl+C to stop.\n")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\nSTOPPED")


    def load_samples(self):
        loaded = {}
        for note, filename in self.config.note_map.items():
            path = f"{self.config.sample_dir}/{filename}"
            try:
                data, samplerate = sf.read(path, dtype="float32")
                loaded[note] = self.to_stereo_float32(data, samplerate, self.client.samplerate)
                print(f"loaded note {note}: {filename}")
            except Exception as e:
                print(f"WARNING: could not load '{path}' for note {note}: {e}")
        return loaded


    def list_ports(self):
        print("MIDI ports:")
        for p in self.client.get_ports(is_midi=True):
            print(f"  {p.name}  (input={p.is_input}, output={p.is_output})")
        print("\naudio ports:")
        for p in self.client.get_ports(is_audio=True):
            print(f"  {p.name}  (input={p.is_input}, output={p.is_output})")


    def to_stereo_float32(self, data, samplerate, target_rate):
        """Convert loaded sample data to float32, stereo, at target_rate."""
        data = data.astype(np.float32)
        if data.ndim == 1:
            data = np.column_stack([data, data])
        elif data.shape[1] == 1:
            data = np.column_stack([data[:, 0], data[:, 0]])

        if samplerate != target_rate:
            # simple linear-interpolation resample -- fine for one-shot drum hits
            duration = data.shape[0] / samplerate
            new_len = int(duration * target_rate)
            old_idx = np.linspace(0, data.shape[0] - 1, data.shape[0])
            new_idx = np.linspace(0, data.shape[0] - 1, new_len)
            resampled = np.zeros((new_len, 2), dtype=np.float32)
            for ch in range(2):
                resampled[:, ch] = np.interp(new_idx, old_idx, data[:, ch])
            data = resampled

        return data

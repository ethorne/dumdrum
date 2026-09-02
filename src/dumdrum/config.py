import yaml


class Config:
    def __init__(self):
        with open("config.yaml", "r") as config_file:
            data = yaml.load(config_file, Loader=yaml.SafeLoader)
            sample_base_dir = data["sample_base_dir"]
            self.midi_source = data["midi_source"]
            self.midi_channel = data["midi_channel"]
            self.audio_dest = data["audio_dest"]
            self.client_name = data["client_name"]

            active_drum_machine = data["active_drum_machine"]
            self.note_map = data["drum_machines"][active_drum_machine]['notes']
            self.sample_dir = f"{sample_base_dir}/{active_drum_machine}"

import librosa
import argparse
import numpy as np
from typing import Literal, get_args


Mode = Literal['normal', 'beats_only', 'no_beats']



parser = argparse.ArgumentParser()

parser.add_argument('input')
parser.add_argument('-o', '--output', default="output.hr.txt", help="Set output file.")
parser.add_argument('-m', '--mode', choices=get_args(Mode), default='beats_only', help="Set conversion mode.")
parser.add_argument('-s', '--strength', type=float, default=5, help="Set strength of vibrations. Defaults to 5.")
args = parser.parse_args()


class Audio:
    def __init__(self, file):
        self.file = file
        self.load_audio()
        self.beats = None

    def load_audio(self):
        self.y, self.sr = librosa.load(self.file)

    def get_beats(self):
        tempo, beats = librosa.beat.beat_track(y=self.y, sr=self.sr)
        beats_timestamps = librosa.frames_to_time(beats, sr=self.sr)
        self.beats = beats_timestamps
        return beats_timestamps

    def map_values(self, val, in_min, in_max, out_min, out_max):
        return out_min + ((val - in_min) / (in_max - in_min)) * (out_max - out_min)

    def convert_to_durations_beats(self):
        durations = []
        strength = []
        prev = 0
        for i in self.beats:
            durations.append(int(round(float(i-prev), 2)*100))
            prev = i
        for i in range(len(self.beats)):
            if i%2 == 0:
                strength.append(0)
            else:
                strength.append(255)
        return durations, strength

    def convert_to_intensity(self, window_ms=150):
        sample_window = max(1, round(self.sr * window_ms / 1000))
        duration = []
        intensity = []

        for i in range(0, len(self.y), sample_window):
            part = self.y[i:i + sample_window]
            if len(part) == 0:
                continue

            duration.append(max(1, round(len(part) / self.sr * 100)))
            intensity.append(float(np.sqrt(np.mean(part ** 2))))

        mapped_intensity = []
        for i in intensity:
            mapped = self.map_values(i * args.strength, 0, 1, 0, 255)
            if mapped < 13:
                mapped = 0
            if mapped > 255:
                mapped = 255
            mapped = int(round(mapped))
            mapped_intensity.append(mapped)

        return duration, mapped_intensity
    

    def convert(self, mode: Mode):
        handlers = {
            'normal': None,
            'beats_only': self.convert_to_durations_beats,
            'no_beats': self.convert_to_intensity,
        }

        try:
            return handlers[mode]()
        except KeyError:
            raise ValueError(f"Invalid mode: {mode}. Valid modes are: {list(handlers.keys())}")

class Writer:
    def __init__(self, save_file: str):
        self.file = save_file

    def save(self, duration, strength):
        with open(self.file, "w") as f:
            f.write(str(duration))
            f.write("\n")
            f.write(str(strength))


if __name__ == "__main__":
    # print("Starting...")
    aud = Audio(args.input)
    beats = aud.get_beats()

    saver = Writer(f"./{args.output}")
    dur, beat = aud.convert(mode=str(args.mode))
    saver.save(dur, beat)


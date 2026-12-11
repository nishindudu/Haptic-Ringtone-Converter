import librosa
import argparse
import numpy as np
from typing import Literal, get_args


Mode = Literal['normal', 'beats_only', 'no_beats']



parser = argparse.ArgumentParser()

parser.add_argument('input')
parser.add_argument('-o', '--output', default="output.hr.txt", help="Set output file")
parser.add_argument('-m', '--mode', choices=get_args(Mode), default='beats_only', help="Set conversion mode")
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

    def convert_to_intensity(self, window_ms=50):
        pass
    

    def convert(self, mode: Mode):
        handlers = {
            'normal': None,
            'beats_only': self.convert_to_durations_beats,
            'no_beats': None,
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


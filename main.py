import math, random, numpy as np
from jnius import autoclass
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.graphics import Color, RoundedRectangle
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.core.audio import SoundLoader
from android.permissions import request_permissions, Permission

BARS = 36
SMOOTHING = 0.65
COLOR_BOTTOM = (0.09, 0.58, 0.82, 1.0)
COLOR_TOP = (0.53, 0.75, 0.82, 1.0)
Window.clearcolor = (0.04, 0.05, 0.07, 1)

class CavaApkWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bar_heights = np.zeros(BARS)
        self.target_heights = np.zeros(BARS)
        self.visualizer = None
        self.fft_bytes = None
        self.t = 0.0

        self.sound = SoundLoader.load('music.mp3')
        if self.sound:
            self.sound.loop = True
            self.sound.play()

        request_permissions([Permission.RECORD_AUDIO], self.init_visualizer)
        self.bind(size=self.update_ui, pos=self.update_ui)
        Clock.schedule_interval(self.update_ui, 1.0 / 60.0)

    def init_visualizer(self, perms, grants):
        if all(grants):
            try:
                Visualizer = autoclass('android.media.audiofx.Visualizer')
                self.visualizer = Visualizer(0)
                self.visualizer.setCaptureSize(Visualizer.getCaptureSizeRange()[1])
                self.fft_bytes = bytearray(self.visualizer.getCaptureSize())
                self.visualizer.setEnabled(True)
            except Exception:
                self.visualizer = None

    def update_ui(self, *args):
        self.t += 1.0 / 60.0
        got_real_audio = False

        if self.visualizer:
            try:
                if self.visualizer.getFft(self.fft_bytes) == 0:
                    data = np.frombuffer(bytes(self.fft_bytes), dtype=np.int8).astype(np.float32)
                    mags = np.hypot(data[0::2], data[1::2])
                    freqs = np.logspace(np.log10(2), np.log10(len(mags) - 1), BARS + 1).astype(int)
                    for i in range(BARS):
                        val = np.mean(mags[freqs[i]:max(freqs[i]+1, freqs[i+1])])
                        self.target_heights[i] = min(1.0, (val * (1.2 + i / BARS * 2.5)) / 45.0)
                    got_real_audio = True
            except Exception:
                pass

        if not got_real_audio:
            beat = abs(math.sin(self.t * 4.5)) ** 3
            for i in range(BARS):
                self.target_heights[i] = min(1.0, (beat * 0.8 * (1.0 - i / BARS * 0.5)) + abs(math.sin(self.t * (3.2 + i * 0.35) + i)) * 0.5 * random.uniform(0.6, 1.15))

        for i in range(BARS):
            self.bar_heights[i] = self.target_heights[i] * 0.8 + self.bar_heights[i] * 0.2 if self.target_heights[i] > self.bar_heights[i] else self.bar_heights[i] * SMOOTHING + self.target_heights[i] * (1 - SMOOTHING)

        self.canvas.clear()
        if self.width <= 1 or self.height <= 1:
            return
        with self.canvas:
            pad = 6
            step = (self.width - pad * 2) / BARS
            w = max(2, step * 0.72)
            for i in range(BARS):
                r = float(self.bar_heights[i])
                Color(COLOR_BOTTOM[0] + (COLOR_TOP[0] - COLOR_BOTTOM[0]) * r, COLOR_BOTTOM[1] + (COLOR_TOP[1] - COLOR_BOTTOM[1]) * r, COLOR_BOTTOM[2] + (COLOR_TOP[2] - COLOR_BOTTOM[2]) * r, 1.0)
                RoundedRectangle(pos=(self.x + pad + i * step, self.y + 10), size=(w, max(8, r * (self.height - 20))), radius=[4, 4, 0, 0])

class CavaApkApp(App):
    def build(self):
        return CavaApkWidget()

if __name__ == '__main__':
    CavaApkApp().run()

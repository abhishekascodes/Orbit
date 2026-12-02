# top deck knob, privacy switch, and bezel rgbw leds
# pins match hardware/wiring.md and J5 on the carrier board

import time
import math
import subprocess
import argparse

try:
    from gpiozero import RotaryEncoder, Button, DigitalOutputDevice
    HAVE_GPIO = True
except ImportError:
    HAVE_GPIO = False

PIN_ENC_A = 17
PIN_ENC_B = 27
PIN_ENC_SW = 22
PIN_PRIV_SENSE = 23
PIN_AMP_MUTE = 4

# (r, g, b, warm_white) - using the warm white led channel for idle instead of mixing rgb
RING_COLORS = {
    "IDLE": (0, 0, 0, 28),
    "LISTENING": (32, 140, 72, 15),
    "SPEAKING": (220, 90, 20, 35),
    "PRIVACY": (180, 35, 10, 0),
    "SLEEP": (0, 0, 0, 0),
}


class Controls:
    def __init__(self, start_vol=45, sim=False):
        self.vol = start_vol
        self.muted = False
        self.privacy_on = False
        self.state = "IDLE"
        self.sim = sim or (not HAVE_GPIO)

        if not self.sim:
            self.enc = RotaryEncoder(PIN_ENC_A, PIN_ENC_B, wrap=False, max_steps=0)
            self.btn = Button(PIN_ENC_SW, pull_up=True, bounce_time=0.05)
            self.priv_sw = Button(PIN_PRIV_SENSE, pull_up=True, bounce_time=0.05)
            # keep amp muted on boot so speakers dont pop
            self.amp_mute = DigitalOutputDevice(PIN_AMP_MUTE, initial_value=False)

            self.enc.when_rotated_clockwise = lambda: self.set_vol(3)
            self.enc.when_rotated_counter_clockwise = lambda: self.set_vol(-3)
            self.btn.when_pressed = self.toggle_mute
            self.priv_sw.when_pressed = lambda: self.set_privacy(True)
            self.priv_sw.when_released = lambda: self.set_privacy(False)
            self.amp_mute.on()
        else:
            print("no gpiozero here, running desktop sim")

    def set_vol(self, step):
        self.vol = max(0, min(100, self.vol + step))
        if self.muted and step > 0:
            self.muted = False
        print(f"vol -> {self.vol}%")
        if not self.sim:
            subprocess.run(["amixer", "sset", "PCM", f"{self.vol}%"], check=False, stdout=subprocess.DEVNULL)

    def toggle_mute(self):
        self.muted = not self.muted
        print("muted" if self.muted else "unmuted")
        if not self.sim:
            if self.muted:
                self.amp_mute.off()
            else:
                self.amp_mute.on()

    def set_privacy(self, on):
        self.privacy_on = on
        self.state = "PRIVACY" if on else "IDLE"
        print("privacy switch ON (mic 5v cut)" if on else "privacy switch OFF")

    def get_led_color(self, t):
        mode = "PRIVACY" if self.privacy_on else self.state
        r, g, b, w = RING_COLORS.get(mode, (0, 0, 0, 0))
        if mode in ("LISTENING", "SPEAKING"):
            k = 0.65 + 0.35 * math.sin(t * 4.0)
            return (int(r * k), int(g * k), int(b * k), int(w * k))
        return (r, g, b, w)


def test_sequence():
    print("testing knob + privacy + rgbw led states...")
    c = Controls(start_vol=40, sim=True)
    seq = [
        (0.2, lambda: None),
        (0.6, lambda: c.set_vol(5)),
        (1.0, lambda: c.set_vol(5)),
        (1.4, lambda: setattr(c, "state", "LISTENING")),
        (1.8, lambda: setattr(c, "state", "SPEAKING")),
        (2.2, lambda: c.set_privacy(True)),
        (2.6, lambda: c.set_privacy(False)),
    ]
    for t, fn in seq:
        fn()
        print(f"t={t:.1f}s | {c.state} | vol={c.vol}% | rgbw={c.get_led_color(t)}")
        time.sleep(0.12)
    print("done.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--demo", action="store_true")
    args = p.parse_args()
    if args.demo or not HAVE_GPIO:
        test_sequence()
    else:
        c = Controls()
        print("watching rotary knob + privacy switch...")
        while True:
            time.sleep(0.05)

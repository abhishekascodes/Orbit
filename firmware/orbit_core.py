# ties together radar wake/sleep, bme680 readings, voice states, and top deck controls

import time
import argparse
from controls_leds import Controls


class OrbitApp:
    def __init__(self, sleep_after=45.0, sim=False):
        self.sleep_after = sleep_after
        self.ctrl = Controls(start_vol=45, sim=sim)
        self.temp_c = 24.2
        self.humidity = 49.0
        self.screen_on = True
        self.last_seen = time.time()
        self.mode = "IDLE"

    def on_radar(self, present, dist_cm):
        if present and dist_cm <= 85:
            self.last_seen = time.time()
            if not self.screen_on:
                self.screen_on = True
                self.mode = "IDLE"
                self.ctrl.state = "IDLE"
                print(f"radar spotted person at {dist_cm}cm -> waking screen")

    def loop_tick(self):
        idle_s = time.time() - self.last_seen
        if self.screen_on and idle_s > self.sleep_after:
            self.screen_on = False
            self.mode = "SLEEP"
            self.ctrl.state = "SLEEP"
            print(f"nobody at desk for {self.sleep_after:.0f}s -> turning display off")

        if self.ctrl.privacy_on and self.mode == "LISTENING":
            self.mode = "IDLE"
            print("privacy flipped on mid-listen, dropping back to idle")

    def on_voice(self, ev):
        if self.ctrl.privacy_on:
            print(f"ignoring {ev}, privacy switch is on")
            return
        if ev == "wake_word":
            self.mode = "LISTENING"
            self.ctrl.state = "LISTENING"
        elif ev == "reply_start":
            self.mode = "SPEAKING"
            self.ctrl.state = "SPEAKING"
        elif ev == "reply_done":
            self.mode = "IDLE"
            self.ctrl.state = "IDLE"
        print(f"voice {ev} -> mode={self.mode} rgbw={self.ctrl.get_led_color(time.time())}")


def run_sim():
    print("running orbit_core sim...")
    app = OrbitApp(sleep_after=2.0, sim=True)

    app.screen_on = False
    app.mode = "SLEEP"
    app.on_radar(True, 68)
    print(f"bme680 reading: {app.temp_c}C, {app.humidity}% rh")

    app.ctrl.set_vol(5)
    app.on_voice("wake_word")
    time.sleep(0.15)
    app.on_voice("reply_start")
    time.sleep(0.15)
    app.on_voice("reply_done")

    app.ctrl.set_privacy(True)
    app.on_voice("wake_word")
    app.ctrl.set_privacy(False)

    print("waiting for screen sleep timeout...")
    app.last_seen = time.time() - 2.5
    app.loop_tick()
    print("sim finished.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--sim", action="store_true")
    args = p.parse_args()
    if args.sim:
        run_sim()
    else:
        app = OrbitApp(sim=False)
        print("orbit_core running...")
        while True:
            app.loop_tick()
            time.sleep(0.1)

# 10.1" display and touch setup

bring-up notes for rotating the waveshare 10.1" dsi lcd (e) (1200x1920 native portrait) into landscape desktop mode on pi os.

panel specs:
- native panel resolution is 1200 x 1920 portrait, connected over dsi ribbon to pi 5 cam/disp 0
- capacitive multi-touch over i2c (goodix gt911 / ft6336)
- runs off the 5v rail from the carrier pcb (~650-700ma at full backlight)

## rotating 90 degrees into landscape
because the screen sits wide on the desk (1920x1200), wayfire needs a 90 degree transform in `~/.config/wayfire.ini`:

```ini
[output:DSI-1]
mode = 1200x1920@60000
position = 0,0
transform = 90
```

or to test from terminal:
```bash
wlr-randr --output DSI-1 --transform 90
```

## fixing touch rotation
rotating the display without fixing the touch matrix makes finger taps swap x and y axes. udev rule in `/etc/udev/rules.d/99-touchscreen.rules`:

```udev
ENV{ID_INPUT_TOUCHSCREEN}=="1", ENV{LIBINPUT_CALIBRATION_MATRIX}="0 1 0 -1 0 1"
```

(for x11 fallback: `xinput set-prop "Goodix Capacitive TouchScreen" "Coordinate Transformation Matrix" 0 1 0 -1 0 1 0 0 1`)

## backlight dimming + radar sleep
sysfs path `/sys/class/backlight/rpi_backlight/brightness` takes 0 to 255. `radar_presence.py` will dim backlight down when nobody is at the desk and turn off display output (`wlr-randr --output DSI-1 --off`) after 45s idle so the panel doesnt bake inside the enclosure (~3.5w screen active vs <0.4w sleeping).

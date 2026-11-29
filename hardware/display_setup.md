# Display and Touchscreen Configuration

Setup notes for the 10.1-inch 1200x1920 IPS capacitive touchscreen on Raspberry Pi 5.

## Panel specifications
- **Resolution**: 1200 x 1920 (native portrait orientation).
- **Interface**: DSI ribbon cable to Pi 5 CAM/DISP port 0, or micro-HDMI via internal adapter.
- **Touch controller**: Goodix GT911 / FT6336 I2C capacitive multi-touch interface.
- **Power**: 5V logic rail from the MP2315 buck converter (approx 650mA with backlight at 100%).

## Display rotation (Portrait to Desktop Landscape)
Because the LCD panel is physically mounted sideways to give a wide 16:10 desktop aspect ratio (1920x1200):

### Wayland / Wayfire (`~/.config/wayfire.ini`)
Add display transform block:
```ini
[output:DSI-1]
mode = 1200x1920@60000
position = 0,0
transform = 90
```
Or set via command line dynamically:
```bash
wlr-randr --output DSI-1 --transform 90
```

## Capacitive touch matrix alignment
When the display is rotated 90 degrees clockwise, the touch coordinates must be remapped to match the pixel grid.

In `/etc/udev/rules.d/99-touchscreen.rules`:
```udev
ENV{ID_INPUT_TOUCHSCREEN}=="1", ENV{LIBINPUT_CALIBRATION_MATRIX}="0 1 0 -1 0 1"
```
Or for X11 / xinput:
```bash
xinput set-prop "Goodix Capacitive TouchScreen" "Coordinate Transformation Matrix" 0 1 0 -1 0 1 0 0 1
```

## Backlight brightness and sleep control
The display backlight driver exposes standard sysfs handles:
- **Path**: `/sys/class/backlight/rpi_backlight/brightness`
- **Max level**: 255 (value read from `max_brightness`)
- **Idle dimming**: Script dims brightness down to 30 when idle before turning display off completely via DPMS (`wlr-randr --output DSI-1 --off`).

## Bench notes
- Tested cold boot with 65W GaN adapter: screen initializes in under 4 seconds.
- Touch tracking is responsive with zero noticeable jitter across the entire 10.1-inch glass surface.
- Idle power draw at full brightness: 3.2W. Drops down to 0.4W when the LD2410 radar triggers screen sleep.

"""Bring-up for the OLED eyes (mini_bdx_runtime/oled_eyes.py): finds the
screens on the bus, then cycles the eyes' expressions, in every style (or the
one given), then the expressions, until Ctrl-C.

Stop the walk first (it owns the screens when oled_eyes is on):
    sudo systemctl stop open-duck-walk
    open-duck-oled-eyes-test            # bus 0, 0x3c left, 0x3d right
    open-duck-oled-eyes-test --scan     # only list what answers on the bus
    open-duck-oled-eyes-test --style cartoon
"""

import argparse
import fcntl
import math
import os
import time

from mini_bdx_runtime.oled_eyes import (
    DEFAULT_BUS,
    DEFAULT_LEFT_ADDRESS,
    DEFAULT_RIGHT_ADDRESS,
    EXPRESSIONS,
    I2C_SLAVE,
    STYLES,
    EyeState,
    OledEyes,
    parse_address,
)

# Where SSD1306 modules sit: 0x3C, or 0x3D with the address resistor moved.
SSD1306_ADDRESSES = (0x3C, 0x3D)
STEP_S = 2.0


def scan(bus: int) -> list[int]:
    """Addresses that ACK a one-byte write of an SSD1306 NOP command (0xE3),
    harmless to anything else in that range."""
    found = []
    fd = os.open(f"/dev/i2c-{bus}", os.O_RDWR)
    try:
        for address in SSD1306_ADDRESSES:
            try:
                fcntl.ioctl(fd, I2C_SLAVE, address)
                os.write(fd, bytes((0x00, 0xE3)))
                found.append(address)
            except OSError:
                pass
    finally:
        os.close(fd)
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--bus", type=int, default=DEFAULT_BUS)
    parser.add_argument("--left", type=parse_address, default=DEFAULT_LEFT_ADDRESS)
    parser.add_argument("--right", type=parse_address, default=DEFAULT_RIGHT_ADDRESS)
    parser.add_argument("--rotate-180", action="store_true")
    parser.add_argument("--scan", action="store_true", help="only scan the bus")
    parser.add_argument("--style", choices=list(STYLES), help="only this style")
    args = parser.parse_args()

    if not os.path.exists(f"/dev/i2c-{args.bus}"):
        raise SystemExit(
            f"/dev/i2c-{args.bus} doesn't exist: is dtparam=i2c_vc=on in "
            "/boot/firmware/config.txt, and the duck rebooted since?"
        )
    found = scan(args.bus)
    print(f"i2c-{args.bus}: " + (", ".join(f"0x{a:02x}" for a in found) or "nothing answers"))
    for name, address in (("left", args.left), ("right", args.right)):
        if address not in found:
            print(f"  {name} eye 0x{address:02x}: missing (wiring, power, or its address resistor)")
    if args.scan:
        return

    eyes = OledEyes(args.bus, args.left, args.right, rotate_180=args.rotate_180)
    styles = [args.style] if args.style else list(STYLES)
    steps = [
        ("open, looking ahead", EyeState()),
        ("looking to the duck's left", EyeState(gaze_x=1.0)),
        ("looking to the duck's right", EyeState(gaze_x=-1.0)),
        ("looking up", EyeState(gaze_y=1.0)),
        ("looking down", EyeState(gaze_y=-1.0)),
        ("sleepy (paused)", EyeState(openness=0.35)),
        ("fallen", EyeState(fallen=True)),
    ]
    try:
        while True:
            for style in styles:
                # Bypasses next_style() so the test doesn't overwrite the
                # style saved from the D-pad.
                eyes.style = style
                print(f"== {style}")
                for label, state in steps:
                    print(label)
                    eyes.force(state)
                    time.sleep(STEP_S)
            eyes.force(None)
            for expression in EXPRESSIONS:
                print(f"expression {expression}")
                eyes.show_expression(expression, STEP_S)
                time.sleep(STEP_S)
            print("walk behaviour: random blinks, gaze going round")
            eyes.force(None)
            start = time.time()
            while time.time() - start < 3 * STEP_S:
                a = (time.time() - start) * 2
                # Fake head commands: yaw, then the gaze pitch split neck/head.
                head = (0.5 * math.sin(a), 0.5 * math.sin(a), 1.5 * math.cos(a), 0.0)
                eyes.update(False, head, 9.8)
                time.sleep(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        eyes.stop()


if __name__ == "__main__":
    main()

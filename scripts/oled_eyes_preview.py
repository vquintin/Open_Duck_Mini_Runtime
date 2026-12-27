"""Draws docs/oled_eyes.png: every OLED eye style (mini_bdx_runtime/oled_eyes.py)
open, looking around, paused, blinking and fallen, then the expressions,
both screens side by side as the duck wears them (its right eye on the
left), from the very code the duck runs, pixel for pixel at 128x64.

Off the robot; needs numpy and Pillow, not the runtime (whose package
imports onnxruntime), so it loads oled_eyes.py on its own:
    uv run --no-project --with numpy --with pillow python scripts/oled_eyes_preview.py
"""

import importlib.util
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULE = os.path.join(ROOT, "mini_bdx_runtime", "mini_bdx_runtime", "oled_eyes.py")
OUT = os.path.join(ROOT, "docs", "oled_eyes.png")

SCALE = 2  # screen pixels -> image pixels
PAD = 10
LABEL_W = 120
HEADER_H = 46
ON = (235, 240, 255)  # a lit white OLED pixel
OFF = (0, 0, 0)
BG = (30, 30, 34)
TEXT = (230, 230, 230)
ACCENT = (255, 210, 120)
# The expressions are animated: drawn at this time, s.
EXPRESSION_T = 0.2


def load_eyes():
    spec = importlib.util.spec_from_file_location("oled_eyes", MODULE)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["oled_eyes"] = module  # dataclasses look their module up
    spec.loader.exec_module(module)
    return module


def font(size: int):
    for path in (
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def tile(screen: np.ndarray) -> Image.Image:
    rgb = np.zeros((*screen.shape, 3), dtype=np.uint8)
    rgb[:] = OFF
    rgb[screen] = ON
    image = Image.fromarray(rgb)
    return image.resize((image.width * SCALE, image.height * SCALE), Image.Resampling.NEAREST)


def main() -> None:
    oe = load_eyes()
    states = [
        ("open", oe.EyeState()),
        ("looking right, up", oe.EyeState(gaze_x=1.0, gaze_y=0.6)),
        ("looking left, down", oe.EyeState(gaze_x=-1.0, gaze_y=-0.6)),
        ("paused", oe.EyeState(openness=oe.SLEEPY_OPEN)),
        ("blinking", oe.EyeState(openness=0.1)),
        ("fallen", oe.EyeState(fallen=True)),
    ]
    w, h = oe.WIDTH * SCALE, oe.HEIGHT * SCALE
    cell_w = 2 * w + 3 * PAD
    row_h = h + 2 * PAD
    rows = len(oe.STYLES) + 1
    image = Image.new("RGB", (LABEL_W + len(states) * cell_w, HEADER_H + rows * row_h + 24), BG)
    draw = ImageDraw.Draw(image)
    small, big = font(14), font(17)
    draw.text(
        (PAD, 4),
        "OLED eyes - styles: D-pad left/right; expressions: square = love, "
        "circle = happy, dizzy after getting up from a fall",
        fill=ACCENT,
        font=big,
    )
    for j, (label, _) in enumerate(states):
        draw.text((LABEL_W + j * cell_w + PAD, 26), label, fill=TEXT, font=small)

    def pair(x: int, y: int, left: np.ndarray, right: np.ndarray) -> None:
        # Facing the duck: its right eye (mirrored) on the viewer's left.
        image.paste(tile(right), (x, y))
        image.paste(tile(left), (x + w + PAD // 2, y))

    for i, style in enumerate(oe.STYLES):
        y = HEADER_H + i * row_h + PAD
        draw.text((PAD, y + h // 2 - 8), style, fill=TEXT, font=big)
        for j, (_, state) in enumerate(states):
            pair(
                LABEL_W + j * cell_w + PAD,
                y,
                oe.draw_eye(state, style),
                oe.draw_eye(state, style, mirrored=True),
            )
    y = HEADER_H + len(oe.STYLES) * row_h + PAD + 18
    draw.text((PAD, y + h // 2 - 8), "expressions", fill=ACCENT, font=big)
    for j, name in enumerate(oe.EXPRESSIONS):
        x = LABEL_W + j * cell_w + PAD
        draw.text((x, y - 18), name, fill=ACCENT, font=small)
        pair(
            x,
            y,
            oe.draw_expression(name, EXPRESSION_T),
            oe.draw_expression(name, EXPRESSION_T, mirrored=True),
        )
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    image.save(OUT, optimize=True)
    print(f"{OUT}: {image.width}x{image.height}")


if __name__ == "__main__":
    main()

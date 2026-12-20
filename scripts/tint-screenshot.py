"""Give a Unity editor screenshot the docs' cool tint.

The older inspector images were tinted in After Effects, because Unity's neutral
dark gray looks warm next to the docs palette. This reproduces that tint with one
curve per channel, measured from those images: Unity's neutral grays and their
tinted values (gray 56 became 58, 60, 64). Darks and mid grays move toward blue
the most; black and white stay as they are.

    python scripts/tint-screenshot.py input.png output.png

Needs Pillow. Run it once on an untinted capture: running it twice tints twice.
"""
import sys

from PIL import Image

# Unity gray -> tinted (R, G, B), from the pre-1.2 docs screenshots.
ANCHORS = [
    (0, (0, 0, 0)),
    (42, (42, 43, 45)),
    (56, (58, 60, 64)),
    (60, (62, 64, 68)),
    (81, (84, 86, 91)),
    (88, (91, 93, 99)),
    (181, (181, 183, 187)),
    (196, (197, 198, 202)),
    (210, (210, 212, 215)),
    (255, (255, 255, 255)),
]


def channel_table(channel):
    """256 output values for one channel, linear between the anchors."""
    table = []
    for value in range(256):
        for (x0, y0), (x1, y1) in zip(ANCHORS, ANCHORS[1:]):
            if x0 <= value <= x1:
                a, b = y0[channel], y1[channel]
                table.append(round(a + (b - a) * (value - x0) / (x1 - x0)))
                break
    return table


def tint(source, target):
    image = Image.open(source)
    alpha = image.getchannel("A") if image.mode == "RGBA" else None
    rgb = image.convert("RGB")
    tinted = rgb.point(channel_table(0) + channel_table(1) + channel_table(2))
    if alpha is not None:
        tinted.putalpha(alpha)
    tinted.save(target, optimize=True)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    tint(sys.argv[1], sys.argv[2])

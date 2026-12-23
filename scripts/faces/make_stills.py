"""Make every interviewer's and mentor's photo (<persona>.webp) from its FLUX portrait alone.

    python scripts/faces/make_stills.py [--portraits DIR ...]

The photo is what every page shows: the interview room before (or without) the
3D head, the plan, the mentor page, the viva. `build_face.write_still` makes it
from LAM's crop with StyleMatte removing the background; both ship in LAM's model
package under CC BY-NC 4.0 (faces/ATTRIBUTION.md), so those stills are not
committed. This makes them from the portrait FLUX.1-schnell drew (Apache-2.0)
with a fixed centre crop and a resize: no face tracking, no matting, no LAM.
Every portrait came from one prompt template (scripts/faces/portraits.json), so
one crop frames them all the same way. The studio background stays.

Later folders win over earlier ones, so a persona rebuilt in `portraits/`
replaces its `portraits_v1/` copy.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BUILDER = ROOT / ".face_builder"
FACES = ROOT / "Backend" / "backend_M11_Voice_Engine" / "faces"
STILL_PX = 512  # build_face.STILL_PX: what the pages are drawn for
#: The square kept from a 3:4 head-and-shoulders portrait: nine tenths of its
#: width, centred, starting 3% down: the whole head and a little shoulder, as before.
SIDE, TOP = 0.9, 0.03


def still(portrait: Path, out: Path) -> None:
    with Image.open(portrait) as image:
        image = image.convert("RGB")
        w, h = image.size
        side = round(w * SIDE)
        left, top = (w - side) // 2, round(h * TOP)
        crop = image.crop((left, top, left + side, min(h, top + side)))
        crop.resize((STILL_PX, STILL_PX), Image.LANCZOS).save(out, "WEBP", quality=88, method=6)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--portraits", type=Path, nargs="*",
                    default=[BUILDER / "portraits_v1", BUILDER / "portraits"],
                    help="folders of <persona>.png, earliest first")
    ap.add_argument("--out", type=Path, default=FACES)
    args = ap.parse_args()
    found: dict[str, Path] = {}
    for folder in args.portraits:
        for png in sorted(folder.glob("*.png")):
            found[png.stem] = png
    args.out.mkdir(parents=True, exist_ok=True)
    for persona, png in sorted(found.items()):
        still(png, args.out / f"{persona}.webp")
    print(f"{len(found)} stills -> {args.out}")


if __name__ == "__main__":
    main()

"""Turn family photos into 1920x1080 photo-frame pictures for the TV, without cropping anyone.

Photos close to 16:9 fill the screen. Any other photo (most WhatsApp pictures are portrait) is shown
whole in the middle, with rounded corners and a soft shadow, over a blurred and darkened copy of
itself, in the manner of an Apple photo frame.

Usage: python -I gerar-porta-retrato.py "<photos folder>" "<output folder>"
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

W, H = 1920, 1080
FILL_RATIO_TOLERANCE = 0.12   # within 12% of 16:9 the photo fills the screen
MARGIN = 70                    # space around a framed photo
RADIUS = 28
SHADOW_BLUR = 40
JPEG_QUALITY = 88

# Prints de Instagram/WhatsApp: guarde só a foto, sem legenda, figurinha ou nome de usuário.
# Nome do arquivo original -> recorte em frações (esquerda, topo, direita, base). Exemplo:
#   "IMG-20260101-WA0001.jpg": (0.0, 0.06, 1.0, 0.80),
CROPS = {
}


def cover(img: Image.Image, w: int, h: int) -> Image.Image:
    return ImageOps.fit(img, (w, h), Image.LANCZOS, centering=(0.5, 0.45))


def backdrop(img: Image.Image) -> Image.Image:
    """The photo itself, enlarged, blurred and darkened: the frame's background."""
    bg = cover(img, W // 4, H // 4).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BICUBIC)
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    return ImageEnhance.Color(bg).enhance(1.15)


def rounded_mask(size: tuple, radius: int) -> Image.Image:
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return mask


def framed(img: Image.Image) -> Image.Image:
    out = backdrop(img).convert("RGBA")
    scale = min((W - 2 * MARGIN) / img.width, (H - 2 * MARGIN) / img.height)
    photo = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    x, y = (W - photo.width) // 2, (H - photo.height) // 2

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (x, y + 14, x + photo.width, y + photo.height + 14), radius=RADIUS, fill=(0, 0, 0, 150))
    out.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(SHADOW_BLUR)))

    photo = photo.convert("RGBA")
    photo.putalpha(rounded_mask(photo.size, RADIUS))
    out.alpha_composite(photo, (x, y))
    return out.convert("RGB")


def compose(path: Path) -> Image.Image:
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    box = CROPS.get(path.name)
    if box:
        l, t, r, b = box
        img = img.crop((round(l * img.width), round(t * img.height), round(r * img.width), round(b * img.height)))
    ratio = (img.width / img.height) / (W / H)
    if abs(ratio - 1) <= FILL_RATIO_TOLERANCE:
        return cover(img, W, H)
    return framed(img)


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit('usage: python -I gerar-porta-retrato.py "<photos folder>" "<output folder>"')
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    photos = sorted(p for p in src.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
    if not photos:
        sys.exit(f"no photos in {src}")
    dst.mkdir(parents=True, exist_ok=True)
    for n, p in enumerate(photos, 1):
        out = dst / f"foto-{n:02d}.jpg"
        compose(p).save(out, "JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True)
        print(f"{out.name}  <- {p.name}")


if __name__ == "__main__":
    main()

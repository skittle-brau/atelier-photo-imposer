# Test photos: a red bar marks each photo's visual top, a blue bar its visual left.
import sys
from PIL import Image, ImageDraw, ImageCms, ImageOps
out = sys.argv[1]
def scene(w, h, col):
    im = Image.new("RGB", (w, h), col); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h // 10], fill=(255, 0, 0)); d.rectangle([0, 0, w // 10, h], fill=(0, 0, 255))
    return im
def exif(o): e = Image.Exif(); e[0x0112] = o; return e.tobytes()
srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
scene(3000, 2000, (0, 200, 0)).save(f"{out}/a_land.jpg", quality=92)
scene(2000, 3000, (230, 230, 0)).rotate(90, expand=True).save(f"{out}/b_exif6.jpg", quality=92, exif=exif(6), icc_profile=srgb)
scene(3000, 2000, (0, 220, 220)).rotate(-90, expand=True).save(f"{out}/c_exif8.jpg", quality=92, exif=exif(8))
scene(1200, 1800, (255, 128, 0)).save(f"{out}/d_port.png")
scene(1800, 1200, (200, 0, 200)).save(f"{out}/e_land.webp", quality=95)
scene(1500, 2100, (255, 255, 255)).convert("CMYK").save(f"{out}/f_cmyk.jpg", quality=92)
scene(2000, 3000, (120, 120, 255)).rotate(180).save(f"{out}/g_exif3.jpg", quality=90, progressive=True, exif=exif(3))

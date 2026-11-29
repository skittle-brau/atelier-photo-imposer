# Rasterise out.pdf and compare each page with the preview canvas of the same sheet.
import sys, glob, subprocess
from PIL import Image, ImageChops, ImageStat
out = sys.argv[1]
subprocess.run(["pdftoppm", "-r", "72", "-png", f"{out}/out.pdf", f"{out}/pdf"], check=True)
for k, f in enumerate(sorted(glob.glob(f"{out}/pdf-*.png"))):
    a = Image.open(f).convert("RGB"); b = Image.open(f"{out}/prev-{k + 1}.png").convert("RGB").resize(a.size)
    d = ImageChops.difference(a, b).convert("L")
    big = sum(1 for v in d.point(lambda v: 255 if v > 60 else 0).get_flattened_data() if v) / (a.width * a.height)
    print(f"sheet {k + 1}: mean diff {ImageStat.Stat(d).mean[0]:.2f}, pixels off by >60: {big:.2%}")

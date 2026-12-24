import os
from PIL import Image

ASSETS_DIR = "assets"
# 适配 iPhone 2x 视网膜屏的最佳边长（清晰不糊，体积降 90%+）
MAX_SIZES = {
    "chars": 512,
    "sets": 512,
    "tiles": 192,
    "rooms": 900,
}
RESAMPLE = getattr(Image, "Resampling", Image).LANCZOS


def scan_top_files():
    all_files = []
    for root, _, files in os.walk("."):
        for f in files:
            p = os.path.join(root, f)
            all_files.append((os.path.getsize(p), p))
    all_files.sort(reverse=True)
    total_mb = sum(s for s, _ in all_files) / (1024 * 1024)
    print(f"当前目录总大小: {total_mb:.2f} MB\n体积最大的前 5 个文件:")
    for size, path in all_files[:5]:
        print(f"  - {size / (1024 * 1024):.2f} MB  {path}")
    print("-" * 40)


def shrink_images():
    if not os.path.isdir(ASSETS_DIR):
        print("未找到 assets 文件夹，请确认脚本位置。")
        return

    before_total = 0
    after_total = 0
    for sub, max_side in MAX_SIZES.items():
        folder = os.path.join(ASSETS_DIR, sub)
        if not os.path.isdir(folder):
            continue
        for fname in sorted(os.listdir(folder)):
            if not fname.lower().endswith(".png"):
                continue
            path = os.path.join(folder, fname)
            before = os.path.getsize(path)
            before_total += before

            img = Image.open(path)
            if max(img.size) > max_side:
                img.thumbnail((max_side, max_side), RESAMPLE)

            # rooms 不需要透明通道，转 RGB 可进一步减小体积
            if sub == "rooms" and img.mode != "RGB":
                img = img.convert("RGB")

            img.save(path, "PNG", optimize=True, compress_level=9)
            after = os.path.getsize(path)
            after_total += after
            print(f"[OK] {sub}/{fname}: {before/1024:.0f}KB -> {after/1024:.0f}KB")

    print("-" * 40)
    print(f"素材总计: {before_total/1024/1024:.2f} MB -> {after_total/1024/1024:.2f} MB")


if __name__ == "__main__":
    scan_top_files()
    shrink_images()
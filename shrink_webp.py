import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image

MAX_WIDTH = 1280
WEBP_QUALITY = 72


def recompress(path: Path):
    orig_size = path.stat().st_size
    # Skip tiny icons/thumbnails under 15 KB
    if orig_size < 15 * 1024:
        return (0, 0)

    tmp_path = path.with_suffix(".tmp.webp")
    try:
        with Image.open(path) as im:
            resized = False
            if im.width > MAX_WIDTH:
                ratio = MAX_WIDTH / float(im.width)
                im = im.resize((MAX_WIDTH, int(im.height * ratio)), Image.Resampling.LANCZOS)
                resized = True

            # Skip if already <= 1280px and under 40 KB
            if not resized and orig_size < 40 * 1024:
                return (0, 0)

            im.save(tmp_path, "WEBP", quality=WEBP_QUALITY, method=6)

        new_size = tmp_path.stat().st_size
        if new_size < orig_size:
            tmp_path.replace(path)
            return (orig_size, new_size)
        else:
            tmp_path.unlink(missing_ok=True)
            return (0, 0)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        return (0, 0)


def main():
    files = list(Path(".").rglob("*.webp"))
    print(f"Scanning {len(files)} WebP files...")

    saved_orig = 0
    saved_new = 0
    count = 0

    with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        futures = [ex.submit(recompress, f) for f in files]
        for fut in as_completed(futures):
            o, n = fut.result()
            if o > 0:
                saved_orig += o
                saved_new += n
                count += 1

    print(f"Optimized {count} WebP files.")
    print(f"Before: {saved_orig / 1048576:.2f} MB -> After: {saved_new / 1048576:.2f} MB")
    print(f"Saved:  {(saved_orig - saved_new) / 1048576:.2f} MB")


if __name__ == "__main__":
    main()
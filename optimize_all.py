import os
import re
import sys
import argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image

# Configuration
IMAGE_EXTS = {".jpg", ".jpeg", ".png"}
CODE_EXTS = {".html", ".htm", ".css", ".js"}
SKIP_KEYWORDS = {"favicon", "apple-touch-icon", "mstile", "android-chrome"}
MAX_WIDTH = 1920
WEBP_QUALITY = 82


def should_skip_image(path: Path) -> bool:
    name_lower = path.name.lower()
    return any(k in name_lower for k in SKIP_KEYWORDS)


def convert_image(img_path: Path, dry_run: bool = False):
    """Converts a single JPG/PNG to WebP, resizing if wider than MAX_WIDTH."""
    if should_skip_image(img_path):
        return None

    webp_path = img_path.with_suffix(".webp")
    orig_size = img_path.stat().st_size

    if dry_run:
        return (img_path, webp_path, orig_size, int(orig_size * 0.22))

    try:
        with Image.open(img_path) as im:
            # Handle EXIF orientation
            try:
                from PIL import ImageOps
                im = ImageOps.exif_transpose(im)
            except Exception:
                pass

            # Resize if oversized
            if im.width > MAX_WIDTH:
                ratio = MAX_WIDTH / float(im.width)
                new_height = int(float(im.height) * ratio)
                im = im.resize((MAX_WIDTH, new_height), Image.Resampling.LANCZOS)

            # Preserve alpha channel for PNGs, convert CMYK/P to RGB/RGBA
            if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
                im = im.convert("RGBA")
            else:
                im = im.convert("RGB")

            im.save(webp_path, "WEBP", quality=WEBP_QUALITY, method=6)

        new_size = webp_path.stat().st_size

        # Keep original if WebP isn't smaller
        if new_size >= orig_size:
            webp_path.unlink(missing_ok=True)
            return None

        return (img_path, webp_path, orig_size, new_size)

    except Exception as e:
        print(f"[ERROR] Failed on {img_path}: {e}")
        return None


def update_code_references(root_dir: Path, converted_map: dict, dry_run: bool = False):
    """
    Replaces image filename extensions (.jpg/.jpeg/.png -> .webp) in HTML, CSS, and JS files,
    only for images that were actually converted.
    """
    # Build lookup of lowercased filename -> new webp filename (e.g. "slider-1.png" -> "slider-1.webp")
    name_map = {
        orig.name.lower(): new.name
        for orig, new in converted_map.items()
    }

    if not name_map:
        return 0

    # Regex matches filenames ending in .jpg, .jpeg, or .png (with optional query/hash)
    pattern = re.compile(
        r'([a-zA-Z0-9_\-\.\(\)% ]+\.(?:jpg|jpeg|png))(?=["\'\)\s\?\#])',
        re.IGNORECASE
    )

    code_files = [
        p for p in root_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in CODE_EXTS
    ]

    updated_files = 0

    for code_path in code_files:
        try:
            content = code_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            print(f"[WARN] Could not read {code_path}: {e}")
            continue

        def replacer(match):
            matched_str = match.group(1)
            base_name = Path(matched_str).name.lower()
            if base_name in name_map:
                # Preserve the original directory prefix, swap extension to .webp
                return re.sub(r'\.(jpg|jpeg|png)$', '.webp', matched_str, flags=re.IGNORECASE)
            return matched_str

        new_content, count = pattern.subn(replacer, content)

        if count > 0 and new_content != content:
            updated_files += 1
            if not dry_run:
                code_path.write_text(new_content, encoding="utf-8")

    return updated_files


def main():
    parser = argparse.ArgumentParser(description="Optimize template images to WebP and update HTML/CSS/JS.")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without modifying files.")
    parser.add_argument("--delete-originals", action="store_true", help="Delete original JPG/PNG files after updating references.")
    args = parser.parse_args()

    root_dir = Path(".").resolve()
    images = [
        p for p in root_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS
    ]

    print(f"Found {len(images)} JPG/PNG images in {root_dir}")
    if args.dry_run:
        print("--- DRY RUN MODE (No files will be modified) ---")

    converted_map = {}
    total_orig = 0
    total_new = 0

    with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as executor:
        futures = {executor.submit(convert_image, img, args.dry_run): img for img in images}
        for i, future in enumerate(as_completed(futures), 1):
            res = future.result()
            if res:
                orig_path, webp_path, orig_size, new_size = res
                converted_map[orig_path] = webp_path
                total_orig += orig_size
                total_new += new_size
            if i % 500 == 0 or i == len(images):
                print(f"Processed {i}/{len(images)} images...")

    print(f"\nConverted: {len(converted_map)} images")
    print(f"Original size: {total_orig / (1024*1024):.2f} MB")
    print(f"New WebP size: {total_new / (1024*1024):.2f} MB")
    print(f"Saved: {(total_orig - total_new) / (1024*1024):.2f} MB")

    print("\nUpdating references in HTML, CSS, and JS files...")
    updated_files = update_code_references(root_dir, converted_map, args.dry_run)
    print(f"Updated references in {updated_files} code files.")

    if args.delete_originals and not args.dry_run:
        deleted = 0
        for orig_path, webp_path in converted_map.items():
            if webp_path.exists() and webp_path.stat().st_size > 0:
                orig_path.unlink()
                deleted += 1
        print(f"Deleted {deleted} original JPG/PNG files.")
    elif not args.dry_run and not args.delete_originals:
        print("\nOriginals were kept as backup. Re-run with --delete-originals once verified to reclaim disk space.")


if __name__ == "__main__":
    main()
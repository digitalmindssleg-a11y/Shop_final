import os
import re
import sys
import hashlib
import argparse
from io import BytesIO
from pathlib import Path
from urllib.parse import unquote
import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageOps

# Optional: Paste a free Pexels API key (https://www.pexels.com/api/) for cleaner studio product photos.
# Leave empty to use automatic no-key stock photos via LoremFlickr.
PEXELS_API_KEY = ""

MAX_WIDTH = 1920
JPEG_QUALITY = 82
MIN_PLACEHOLDER_SIZE = 120  # Ignore small icons/logos


def is_placeholder_image(img_path: Path) -> bool:
    """Detect flat grey/solid-color placeholder boxes with dimension text (e.g. 382X540)."""
    try:
        with Image.open(img_path) as img:
            w, h = img.size
            if w < MIN_PLACEHOLDER_SIZE or h < MIN_PLACEHOLDER_SIZE:
                return False

            rgb = img.convert("RGB").resize((80, 80))
            pixels = list(rgb.getdata())

            # 1. Check if image is nearly grayscale (low color saturation)
            avg_sat = sum(max(p) - min(p) for p in pixels) / len(pixels)
            if avg_sat > 15:
                return False

            # 2. Check if >65% of pixels match the top-left background color
            bg = pixels[0]
            matching = sum(
                1 for p in pixels
                if abs(p[0] - bg[0]) < 18 and abs(p[1] - bg[1]) < 18 and abs(p[2] - bg[2]) < 18
            )
            return (matching / len(pixels)) > 0.65
    except Exception:
        return False


def extract_page_theme(html_path: Path) -> str:
    """Infer shop theme from HTML filename (e.g., index-cosmetics.html -> cosmetics)."""
    stem = html_path.stem.lower()
    stem = re.sub(r'\b(index|home|shop|page|default|v\d+|layout|\d+)\b', ' ', stem)
    words = [w for w in re.split(r'[^a-z]+', stem) if len(w) > 2]
    return " ".join(words[:2]) if words else "fashion ecommerce"


def extract_card_keyword(img_tag, page_theme: str) -> str:
    """Find the most relevant product/category keyword near the <img> tag."""
    candidates = []

    # Check alt/title attributes if they aren't generic
    for attr in ("alt", "title"):
        val = (img_tag.get(attr) or "").strip()
        if val and val.lower() not in ("image", "img", "banner", "product", "preview", "thumb"):
            candidates.append(val)

    # Walk up 1-3 parent containers to grab card headings or links (e.g., "Bag", "Blazers", "Shoes")
    parent = img_tag.parent
    for _ in range(3):
        if not parent:
            break
        for tag in parent.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "a", "span"], limit=4):
            txt = tag.get_text(" ", strip=True)
            txt = re.sub(r'\d+\s*items?', '', txt, flags=re.I).strip()
            if 2 <= len(txt) <= 35:
                candidates.append(txt)
                break
        if candidates:
            break
        parent = parent.parent

    raw = candidates[0] if candidates else page_theme
    words = [w for w in re.split(r'[^a-zA-Z]+', raw.lower()) if len(w) > 2]
    if not words:
        words = page_theme.split()

    # Combine card keyword with page theme for better relevance
    theme_word = page_theme.split()[0] if page_theme else ""
    if theme_word and theme_word not in words:
        words.append(theme_word)
    return ",".join(words[:3])


def download_replacement(keywords: str, width: int, height: int, seed_str: str) -> Image.Image | None:
    """Fetch a real image matching keywords and fit it cleanly to width x height."""
    headers = {"User-Agent": "Mozilla/5.0"}
    lock_id = int(hashlib.md5(seed_str.encode()).hexdigest()[:6], 16) % 10000

    # Option A: Pexels API (if key provided)
    if PEXELS_API_KEY:
        try:
            q = keywords.replace(",", " ")
            r = requests.get(
                "https://api.pexels.com/v1/search",
                headers={"Authorization": PEXELS_API_KEY},
                params={"query": q, "per_page": 10},
                timeout=15,
            )
            photos = r.json().get("photos", [])
            if photos:
                photo = photos[lock_id % len(photos)]
                img_url = photo["src"]["large"]
                img_data = requests.get(img_url, headers=headers, timeout=15).content
                img = Image.open(BytesIO(img_data)).convert("RGB")
                return ImageOps.fit(img, (width, height), Image.Resampling.LANCZOS)
        except Exception:
            pass

    # Option B: LoremFlickr (zero-config fallback)
    try:
        url = f"https://loremflickr.com/{width}/{height}/{keywords}?lock={lock_id}"
        r = requests.get(url, headers=headers, timeout=20, allow_redirects=True)
        if r.status_code == 200 and r.headers.get("Content-Type", "").startswith("image"):
            img = Image.open(BytesIO(r.content)).convert("RGB")
            return ImageOps.fit(img, (width, height), Image.Resampling.LANCZOS)
    except Exception:
        pass

    return None


def optimize_image_file(img_path: Path, apply: bool) -> int:
    """Optimize JPG/PNG/WEBP in place without losing visible web quality. Returns bytes saved."""
    orig_size = img_path.stat().st_size
    ext = img_path.suffix.lower()

    try:
        with Image.open(img_path) as img:
            w, h = img.size
            resized = False
            if w > MAX_WIDTH:
                new_h = int(h * (MAX_WIDTH / w))
                img = img.resize((MAX_WIDTH, new_h), Image.Resampling.LANCZOS)
                resized = True

            buf = BytesIO()
            if ext in (".jpg", ".jpeg"):
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                img.save(buf, format="JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True)
            elif ext == ".png":
                img.save(buf, format="PNG", optimize=True, compress_level=9)
            elif ext == ".webp":
                img.save(buf, format="WEBP", quality=JPEG_QUALITY, method=6)
            else:
                return 0

            new_bytes = buf.getvalue()
            if len(new_bytes) < orig_size or resized:
                saved = max(0, orig_size - len(new_bytes))
                if apply:
                    img_path.write_bytes(new_bytes)
                return saved
    except Exception:
        return 0
    return 0


def main():
    parser = argparse.ArgumentParser(description="Replace placeholder images and optimize all web images.")
    parser.add_argument("target", nargs="?", default=".", help="Target folder (e.g., bazaro or . for all)")
    parser.add_argument("--apply", action="store_true", help="Apply changes (without this, runs in preview mode)")
    parser.add_argument("--skip-replace", action="store_true", help="Only optimize images, skip placeholder replacement")
    args = parser.parse_args()

    root = Path(args.target).resolve()
    print(f"Target: {root}")
    print("Mode:   " + ("APPLY (modifying files)" if args.apply else "DRY RUN (preview only)\n"))

    replaced_paths = set()

    # Step 1: Scan HTML files to replace placeholder images with context-matched photos
    if not args.skip_replace:
        html_files = list(root.rglob("*.html")) + list(root.rglob("*.htm"))
        for html_file in html_files:
            try:
                soup = BeautifulSoup(html_file.read_text(encoding="utf-8", errors="ignore"), "html.parser")
            except Exception:
                continue

            page_theme = extract_page_theme(html_file)
            for img_tag in soup.find_all("img"):
                src = img_tag.get("src")
                if not src or src.startswith(("http://", "https://", "data:")):
                    continue

                clean_src = unquote(src.split("?")[0].split("#")[0])
                img_path = (html_file.parent / clean_src).resolve()
                if not img_path.is_file() or img_path in replaced_paths:
                    continue

                if is_placeholder_image(img_path):
                    keywords = extract_card_keyword(img_tag, page_theme)
                    with Image.open(img_path) as im:
                        w, h = im.size

                    print(f"[REPLACE] {img_path.name} ({w}x{h}) -> keywords: '{keywords}'")
                    if args.apply:
                        new_img = download_replacement(keywords, w, h, str(img_path))
                        if new_img:
                            ext = img_path.suffix.lower()
                            if ext in (".jpg", ".jpeg"):
                                new_img.save(img_path, format="JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True)
                            elif ext == ".png":
                                new_img.save(img_path, format="PNG", optimize=True, compress_level=9)
                            elif ext == ".webp":
                                new_img.save(img_path, format="WEBP", quality=JPEG_QUALITY, method=6)
                            replaced_paths.add(img_path)

    # Step 2: Optimize all images in the target folder
    total_saved = 0
    opt_count = 0
    for ext in ("*.jpg", "*.jpeg", "*.png", "*.webp"):
        for img_path in root.rglob(ext):
            saved = optimize_image_file(img_path, args.apply)
            if saved > 0:
                total_saved += saved
                opt_count += 1

    print(f"\nPlaceholders replaced: {len(replaced_paths)}")
    print(f"Images optimized:      {opt_count}")
    print(f"Total space saved:     {total_saved / (1024 * 1024):.2f} MB")


if __name__ == "__main__":
    main()
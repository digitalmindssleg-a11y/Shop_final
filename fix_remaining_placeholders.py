import re
import io
import time
import argparse
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageOps

# Option 1 (Recommended): Paste your instant free key from https://pixabay.com/api/docs/
# Option 2: Leave empty "" to use the keyless Openverse API automatically
PIXABAY_API_KEY = "58847319-b4acd026f1b0d6bd257392801"

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
SKIP_NAME_PATTERNS = re.compile(r"(logo|icon|fav|flag|payment|visa|master|paypal|arrow|star|badge|avatar|loader|spinner|bg-pattern)", re.I)

JPEG_QUALITY = 82
WEBP_QUALITY = 82
POOL_CACHE: dict[str, list[Image.Image]] = {}


def clean_keyword(text: str) -> str:
    txt = re.sub(r"[^a-zA-Z\s]", " ", text or "").strip()
    stop = {
        "items", "item", "shop", "now", "view", "more", "sale", "new", "buy",
        "lorem", "ipsum", "nemo", "enim", "best", "seller", "the", "for", "and",
        "you", "placeholder", "images", "image", "img", "assets", "products",
        "product", "home", "index", "inner", "cart", "banner", "slider", "default",
        "layout", "style", "page", "html", "with", "from", "all", "our", "your"
    }
    words = [w.lower() for w in txt.split() if len(w) > 2 and w.lower() not in stop]
    return " ".join(words[:2])


def get_photo_pool(keyword: str) -> list[Image.Image]:
    """Fetch and cache up to 15 real photos per keyword using Pixabay (or keyless Openverse)."""
    if keyword in POOL_CACHE:
        return POOL_CACHE[keyword]

    POOL_CACHE[keyword] = []
    headers = {"User-Agent": "ShopTemplateOptimizer/1.0"}

    # 1. Try Pixabay if key is provided
    if PIXABAY_API_KEY:
        try:
            r = requests.get(
                "https://pixabay.com/api/",
                params={
                    "key": PIXABAY_API_KEY,
                    "q": keyword,
                    "image_type": "photo",
                    "per_page": 15,
                    "safesearch": "true",
                },
                timeout=15,
            )
            hits = r.json().get("hits", [])
            if not hits and keyword != "fashion store":
                return get_photo_pool("fashion store")

            print(f"  [PIXABAY] Downloading {len(hits)} photos for '{keyword}'...")
            for h in hits:
                img_r = requests.get(h["webformatURL"], headers=headers, timeout=15)
                if img_r.status_code == 200:
                    POOL_CACHE[keyword].append(Image.open(io.BytesIO(img_r.content)).convert("RGB"))
            if POOL_CACHE[keyword]:
                return POOL_CACHE[keyword]
        except Exception as e:
            print(f"  [WARN] Pixabay error for '{keyword}': {e}")

    # 2. Keyless fallback: Openverse API (no API key required)
    try:
        r = requests.get(
            "https://api.openverse.org/v1/images/",
            headers=headers,
            params={"q": keyword, "page_size": 10},
            timeout=15,
        )
        results = r.json().get("results", [])
        if not results and keyword != "fashion store":
            return get_photo_pool("fashion store")

        print(f"  [OPENVERSE] Downloading {len(results)} photos for '{keyword}'...")
        for item in results:
            url = item.get("thumbnail") or item.get("url")
            if not url:
                continue
            try:
                img_r = requests.get(url, headers=headers, timeout=10)
                if img_r.status_code == 200 and img_r.headers.get("content-type", "").startswith("image"):
                    POOL_CACHE[keyword].append(Image.open(io.BytesIO(img_r.content)).convert("RGB"))
            except Exception:
                continue
        time.sleep(0.5)  # Respect Openverse anonymous rate limit
    except Exception as e:
        print(f"  [WARN] Openverse error for '{keyword}': {e}")

    return POOL_CACHE[keyword]


def collect_html_images(target_dir: Path) -> dict[Path, str]:
    image_map = {}

    for html_file in target_dir.rglob("*.html"):
        try:
            soup = BeautifulSoup(html_file.read_text(encoding="utf-8", errors="ignore"), "html.parser")
        except Exception:
            continue

        page_topic = clean_keyword(html_file.stem)

        for tag in soup.find_all(True):
            candidates = [tag.get(a) for a in ("src", "data-src", "data-lazyload", "data-bg", "data-background") if tag.get(a)]
            style = tag.get("style") or ""
            candidates.extend(re.findall(r'url\(["\']?([^"\')]+)["\']?\)', style, flags=re.I))

            for src in candidates:
                if src.startswith(("http://", "https://", "data:")):
                    continue
                img_path = (html_file.parent / src.split("?")[0]).resolve()
                if not img_path.exists() or img_path.suffix.lower() not in IMAGE_EXTS:
                    continue
                if img_path in image_map or SKIP_NAME_PATTERNS.search(img_path.name):
                    continue

                kw = ""
                parent = tag.parent
                for _ in range(3):
                    if not parent:
                        break
                    heading = parent.find(["h1", "h2", "h3", "h4", "h5", "h6", "a", "p", "span"])
                    if heading:
                        kw = clean_keyword(heading.get_text(" ", strip=True))
                        if kw:
                            break
                    parent = parent.parent

                if not kw:
                    kw = clean_keyword(tag.get("alt") or "")
                if not kw:
                    kw = page_topic or "fashion store"

                image_map[img_path] = kw

    return image_map


def save_optimized(im: Image.Image, path: Path):
    ext = path.suffix.lower()
    if ext in {".jpg", ".jpeg"}:
        im.convert("RGB").save(path, format="JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True)
    elif ext == ".webp":
        im.save(path, format="WEBP", quality=WEBP_QUALITY, method=6)
    elif ext == ".png":
        im.convert("RGB").save(path, format="PNG", optimize=True, compress_level=9)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", default=".", help="Subfolder to process (e.g. betadesign or bazaro)")
    args = parser.parse_args()

    mode = "Pixabay API" if PIXABAY_API_KEY else "Openverse (Keyless)"
    target_dir = Path(args.folder).resolve()
    print(f"Mode: {mode} | Scanning: {target_dir}")

    image_map = collect_html_images(target_dir)
    print(f"Found {len(image_map)} HTML-linked content images.\n")

    replaced = 0
    for idx, (img_path, keyword) in enumerate(image_map.items(), 1):
        try:
            with Image.open(img_path) as orig:
                w, h = orig.size
                if w < 150 or h < 120:
                    continue
                if orig.mode in ("RGBA", "LA") and orig.getchannel("A").getextrema()[0] < 240:
                    continue

            pool = get_photo_pool(keyword)
            if not pool:
                continue

            base_im = pool[idx % len(pool)]
            fitted = ImageOps.fit(base_im, (w, h), method=Image.Resampling.LANCZOS)
            save_optimized(fitted, img_path)
            replaced += 1

            if idx % 25 == 0 or idx == len(image_map):
                print(f"[{idx}/{len(image_map)}] Updated {replaced} images (latest: '{keyword}')")
        except Exception as e:
            print(f"  [SKIP] {img_path.name}: {e}")

    print(f"\nDone! Replaced {replaced} images matched to their HTML content.")


if __name__ == "__main__":
    main()
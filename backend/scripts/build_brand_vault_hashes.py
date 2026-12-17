"""
Fetch real official brand logo images for all 37 brands in BRAND_VAULT,
store them under backend/app/data/brand_logos/, and compute genuine 64-bit pHashes.
"""
import io
import json
import re
import sys
from pathlib import Path
from typing import Optional

import httpx
import imagehash
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.modules.visual_hashing import BRAND_VAULT, compute_hamming_distance

LOGOS_DIR = PROJECT_ROOT / "backend" / "app" / "data" / "brand_logos"
CATALOG_JSON = PROJECT_ROOT / "frontend" / "src" / "data" / "brandVaultCatalog.json"


def _slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def _normalize_image(raw_bytes: bytes) -> Image.Image:
    """Convert raw image bytes cleanly to opaque RGB (compositing transparency on white)."""
    img = Image.open(io.BytesIO(raw_bytes))
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        img = Image.alpha_composite(bg, rgba).convert("RGB")
    else:
        img = img.convert("RGB")
    return img


def _fetch_best_logo(domains: list[str]) -> Optional[Image.Image]:
    """Try multiple real official favicon/logo sources and return the highest-resolution valid image."""
    candidates: list[Image.Image] = []
    endpoints = []
    for dom in domains[:3]:
        endpoints.extend([
            f"https://www.google.com/s2/favicons?domain={dom}&sz=256",
            f"https://icons.duckduckgo.com/ip3/{dom}.ico",
            f"https://{dom}/apple-touch-icon.png",
        ])

    with httpx.Client(follow_redirects=True, timeout=10.0, headers={"User-Agent": "Mozilla/5.0"}) as client:
        for url in endpoints:
            try:
                r = client.get(url)
                if r.status_code != 200 or len(r.content) < 100:
                    continue
                img = _normalize_image(r.content)
                w, h = img.size
                if w >= 16 and h >= 16:
                    candidates.append(img)
                    if w >= 128 and h >= 128:
                        return img
            except Exception:
                continue

    if not candidates:
        return None
    return max(candidates, key=lambda im: im.size[0] * im.size[1])


def main() -> None:
    LOGOS_DIR.mkdir(parents=True, exist_ok=True)
    updated_hashes: dict[str, str] = {}

    for brand_name, data in BRAND_VAULT.items():
        domains = data.get("official_domains", [])
        img = _fetch_best_logo(domains)
        if img is None:
            raise RuntimeError(f"Could not fetch real logo for {brand_name} ({domains})")

        out_path = LOGOS_DIR / f"{_slugify(brand_name)}.png"
        img.save(out_path, format="PNG")
        phash_hex = str(imagehash.phash(img))
        updated_hashes[brand_name] = phash_hex
        print(f"{brand_name:18s} -> {out_path.name:24s} size={img.size} phash={phash_hex}")

    # Check minimum distance to dummy test hash '00000000ffffffff' and pair collisions
    for b, h in updated_hashes.items():
        d_dummy = compute_hamming_distance(h, "00000000ffffffff")
        if d_dummy <= 12:
            print(f"WARNING: {b} ({h}) is within threshold of dummy hash (dist={d_dummy})")

    min_pair = (64, "", "")
    names = list(updated_hashes.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            d = compute_hamming_distance(updated_hashes[names[i]], updated_hashes[names[j]])
            if d < min_pair[0]:
                min_pair = (d, names[i], names[j])
    print(f"Closest distinct brand pair: {min_pair[1]} vs {min_pair[2]} (Hamming dist={min_pair[0]})")

    # Save summary JSON inside brand_logos
    manifest = {
        brand: {
            "logo_file": f"{_slugify(brand)}.png",
            "phash_hex": updated_hashes[brand],
            "official_domains": BRAND_VAULT[brand]["official_domains"],
        }
        for brand in BRAND_VAULT
    }
    (LOGOS_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    sync_vault_files(manifest)
    print(f"Saved {len(updated_hashes)} real brand logos and manifest to {LOGOS_DIR}")


def sync_vault_files(manifest: dict) -> None:
    """Sync computed real pHash values into visual_hashing.py and brandVaultCatalog.json."""
    vh_path = PROJECT_ROOT / "backend" / "app" / "modules" / "visual_hashing.py"
    vh_text = vh_path.read_text(encoding="utf-8")
    for brand, info in manifest.items():
        pattern = r'("' + re.escape(brand) + r'":\s*\{\s*"hash_hex":\s*")[0-9a-fA-F]{16}(")'
        vh_text, count = re.subn(pattern, rf'\g<1>{info["phash_hex"]}\g<2>', vh_text, count=1)
        if count != 1:
            raise RuntimeError(f"Failed to update {brand} in {vh_path}")
    vh_path.write_text(vh_text, encoding="utf-8")

    catalog = json.loads(CATALOG_JSON.read_text(encoding="utf-8"))
    for entry in catalog:
        bname = entry.get("brand_name")
        if bname in manifest:
            entry["hash_hex"] = manifest[bname]["phash_hex"]
    CATALOG_JSON.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    print(f"Synced {len(manifest)} real pHash signatures into visual_hashing.py and {CATALOG_JSON.name}")


if __name__ == "__main__":
    if "--sync-only" in sys.argv:
        manifest_data = json.loads((LOGOS_DIR / "manifest.json").read_text(encoding="utf-8"))
        sync_vault_files(manifest_data)
    else:
        main()

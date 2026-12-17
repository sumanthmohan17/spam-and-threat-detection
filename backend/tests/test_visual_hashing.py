from pathlib import Path
import pytest
from backend.app.modules.visual_hashing import (
    compute_image_phash, compute_hamming_distance, match_brand_visual, BRAND_VAULT
)

def test_compute_hamming_distance():
    # Exact same hash has distance 0
    assert compute_hamming_distance("b865c79ecac39c41", "b865c79ecac39c41") == 0
    # Slightly different hash
    dist = compute_hamming_distance("b865c79ecac39c41", "b865c79ecac39c40")
    assert dist > 0 and dist < 10

def test_match_brand_visual_exact():
    paypal_hash = BRAND_VAULT["PayPal"]["hash_hex"]
    res = match_brand_visual(paypal_hash)

    assert res["is_impersonation_detected"] is True
    assert res["matched_brand"] == "PayPal"
    assert res["hamming_distance"] == 0

def test_match_brand_visual_real_logo_image_and_authentic_domain():
    paypal_logo = Path("backend/app/data/brand_logos/paypal.png")
    assert paypal_logo.exists()
    phash = compute_image_phash(paypal_logo.read_bytes())
    assert phash == BRAND_VAULT["PayPal"]["hash_hex"]

    spoof_res = match_brand_visual(phash, target_domain="fake-signin-portal.xyz")
    assert spoof_res["is_impersonation_detected"] is True
    assert spoof_res["matched_brand"] == "PayPal"
    assert spoof_res["hamming_distance"] == 0

    auth_res = match_brand_visual(phash, target_domain="www.paypal.com")
    assert auth_res["is_impersonation_detected"] is False
    assert auth_res["is_authentic_brand"] is True
    assert auth_res["matched_brand"] == "PayPal"

def test_match_brand_visual_unmatched():
    random_hash = "00000000ffffffff"
    res = match_brand_visual(random_hash)

    assert res["is_impersonation_detected"] is False
    assert res["matched_brand"] is None

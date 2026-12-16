import pytest
from backend.app.modules.visual_hashing import (
    compute_hamming_distance, match_brand_visual, BRAND_VAULT
)

def test_compute_hamming_distance():
    # Exact same hash has distance 0
    assert compute_hamming_distance("8f0f0f0f0f0f0f0f", "8f0f0f0f0f0f0f0f") == 0
    # Slightly different hash
    dist = compute_hamming_distance("8f0f0f0f0f0f0f0f", "8f0f0f0f0f0f0f00")
    assert dist > 0 and dist < 10

def test_match_brand_visual_exact():
    paypal_hash = BRAND_VAULT["PayPal"]["hash_hex"]
    res = match_brand_visual(paypal_hash)

    assert res["is_impersonation_detected"] is True
    assert res["matched_brand"] == "PayPal"
    assert res["hamming_distance"] == 0

def test_match_brand_visual_unmatched():
    random_hash = "00000000ffffffff"
    res = match_brand_visual(random_hash)

    assert res["is_impersonation_detected"] is False
    assert res["matched_brand"] is None

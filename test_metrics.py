"""Checks that the fake data behaves like real Amazon data and that the
"What this means" rules catch the situation built into it.

Run with:  pytest
"""

import pandas as pd

import metrics as m
from generate_data import generate

ADS, ACCOUNT = generate()


def test_data_follows_amazon_rules():
    assert (ACCOUNT["sessions"] > ACCOUNT["orders"]).all()
    assert (ACCOUNT["units"] >= ACCOUNT["orders"]).all()
    assert (ADS["units"] >= ADS["orders"]).all()
    total = ACCOUNT["ad_sales"] + ACCOUNT["organic_sales"]
    assert ((ACCOUNT["total_sales"] - total).abs() < 0.01).all()


def test_tacos_is_always_below_acos():
    acos = ACCOUNT["ad_spend"] / ACCOUNT["ad_sales"]
    tacos = ACCOUNT["ad_spend"] / ACCOUNT["total_sales"]
    assert (tacos < acos).all()


def test_same_seed_gives_same_data():
    ads_again, account_again = generate()
    pd.testing.assert_frame_equal(ADS, ads_again)
    pd.testing.assert_frame_equal(ACCOUNT, account_again)


def test_kpis_match_their_definitions():
    k = m.kpis(ADS, ACCOUNT)
    assert abs(k["ACoS"] - ADS["spend"].sum() / ADS["sales"].sum()) < 1e-9
    assert abs(k["TACoS"] - ADS["spend"].sum() / ACCOUNT["total_sales"].sum()) < 1e-9
    assert abs(k["ROAS"] * k["ACoS"] - 1) < 1e-9
    assert k["TACoS"] < k["ACoS"]


def test_insights_catch_the_sb_scale_up():
    notes = m.insights(ADS, ACCOUNT)
    sb = [n for n in notes if n.startswith("SB spend is up")]
    assert len(sb) == 1
    assert "TACoS held steady" in sb[0]
    # SP and SD budgets didn't change, so they shouldn't be flagged
    assert not any(n.startswith(("SP spend", "SD spend")) for n in notes)


def test_budget_pacing_note():
    notes = m.insights(ADS, ACCOUNT)
    assert any("budget runs out on Dec 29" in n for n in notes)


def test_safe_div_handles_zero():
    assert m.safe_div(5, 0) == 0.0
    assert m.safe_div(6, 3) == 2.0

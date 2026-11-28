import os
import time

from qubesbuilder.plugins.template import (
    source_date_epoch_from_template_timestamp,
)


def test_source_date_epoch_from_template_timestamp():
    # TEMPLATE_TIMESTAMP ("%Y%m%d%H%M") is UTC; the epoch must match `date -u`.
    assert (
        source_date_epoch_from_template_timestamp("202511280430")
        == "1764304200"
    )
    assert source_date_epoch_from_template_timestamp("197001010000") == "0"


def test_source_date_epoch_timezone_stable():
    # The timestamp is UTC, so a non-UTC local TZ must not shift the epoch
    # (regresses a naive-datetime derivation that would read it as local time).
    # Manage TZ directly, not via monkeypatch: cleanup must restore the
    # ORIGINAL zone and re-run tzset so the C-level tz constants stay
    # consistent for later tests. monkeypatch restores the env but never
    # calls tzset, which would leave the constants stuck on this test's zone.
    old_tz = os.environ.get("TZ")
    os.environ["TZ"] = "America/New_York"
    time.tzset()
    try:
        assert (
            source_date_epoch_from_template_timestamp("202511280430")
            == "1764304200"
        )
    finally:
        if old_tz is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = old_tz
        time.tzset()

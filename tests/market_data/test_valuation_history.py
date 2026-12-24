"""Unit tests for ``bawan/market_data/services/valuation_history.py`` (P2 Task 1).

Pure-function layer: river-band computation over historical PER points and the
position/verdict classification of the current PER. No client, no I/O, no mocks —
synthetic series with hand-computed expectations.
"""

import pytest

from bawan.market_data.services import valuation_history as vh


def _points(values):
    return [(f"20{20 + i // 250:02d}{i % 250 + 1:04d}", v) for i, v in enumerate(values)]


class TestComputeRiverBands:
    def test_quartile_bands_hand_computed(self):
        # 20 samples 1..20; numpy linear interpolation: index=(n-1)*q/100
        # p5=1.95, p25=5.75, p50=10.5, p75=15.25, p95=19.05
        points = _points([float(v) for v in range(1, 21)])
        result = vh.compute_river_bands(points)
        assert result["sample_count"] == 20
        bands = {b["percentile"]: b["value"] for b in result["bands"]}
        assert bands == {5: pytest.approx(1.95), 25: pytest.approx(5.75),
                         50: pytest.approx(10.5), 75: pytest.approx(15.25),
                         95: pytest.approx(19.05)}

    def test_negative_and_none_per_dropped(self):
        values = [float(v) for v in range(1, 31)] + [-5.0, 0.0, None]
        points = [(f"d{i}", v) for i, v in enumerate(values)]
        result = vh.compute_river_bands(points)
        assert result["sample_count"] == 30  # -5.0 and 0.0 and None dropped

    def test_too_few_samples_raises(self):
        points = _points([10.0] * 19)
        with pytest.raises(ValueError, match="samples too few"):
            vh.compute_river_bands(points)

    def test_all_invalid_raises(self):
        points = [("d1", -1.0), ("d2", None), ("d3", 0.0)]
        with pytest.raises(ValueError, match="samples too few"):
            vh.compute_river_bands(points)

    def test_bands_are_sorted_ascending(self):
        values = [12.0, 8.0, 20.0, 5.0, 15.0, 9.0, 11.0, 7.0, 13.0, 6.0,
                  18.0, 4.0, 16.0, 10.0, 3.0, 19.0, 2.0, 17.0, 14.0, 21.0]
        result = vh.compute_river_bands(_points(values))
        vals = [b["value"] for b in result["bands"]]
        assert vals == sorted(vals)


class TestPositionOf:
    @pytest.fixture()
    def bands(self):
        return vh.compute_river_bands(_points([float(v) for v in range(1, 21)]))

    def test_below_p5(self, bands):
        position, verdict = vh.position_of(1.0, bands)
        assert position == "below_p5"
        assert verdict == "偏低"

    def test_boundary_at_p5_goes_to_p5_p25(self, bands):
        position, verdict = vh.position_of(1.95, bands)
        assert position == "p5_p25"
        assert verdict == "偏低"

    def test_boundary_at_p25_goes_to_p25_p50_and_is_fair(self, bands):
        position, verdict = vh.position_of(5.75, bands)
        assert position == "p25_p50"
        assert verdict == "合理"

    def test_mid_band(self, bands):
        position, verdict = vh.position_of(12.0, bands)
        assert position == "p50_p75"
        assert verdict == "合理"

    def test_above_p75_is_high(self, bands):
        position, verdict = vh.position_of(16.0, bands)
        assert position == "p75_p95"
        assert verdict == "偏高"

    def test_above_p95(self, bands):
        position, verdict = vh.position_of(20.0, bands)
        assert position == "above_p95"
        assert verdict == "偏高"

    def test_none_per(self, bands):
        assert vh.position_of(None, bands) == (None, None)

    def test_negative_per(self, bands):
        assert vh.position_of(-3.0, bands) == (None, None)


class TestSampling:
    def test_sample_every_n_takes_every_fifth(self):
        dates = [f"d{i}" for i in range(12)]
        sampled = vh.sample_every_n(dates, 5)
        assert sampled == [dates[0], dates[5], dates[10]]

    def test_sample_every_n_short_list(self):
        dates = ["a", "b", "c"]
        assert vh.sample_every_n(dates, 5) == ["a", "b", "c"]

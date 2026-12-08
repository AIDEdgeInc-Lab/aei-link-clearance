import pytest

from aei_link_clearance import terrain
from aei_link_clearance.explain import explain
from aei_link_clearance.providers import ElevationDataError


class Ground:
    source = "test"

    def __init__(self, block=(), short=0):
        self.block, self.short, self.asked = set(block), short, 0

    def get_elevations(self, points):
        self.asked = len(points)
        return [160.0 if i in self.block else 100.0 for i in range(len(points) - self.short)]


def run(provider, km=10.0, n=None):
    return terrain.analyze_link("t", 44.0, -79.0, 20.0, 44.0 + km / 111.195, -79.0, 20.0, 11.0, n_samples=n, elevation_provider=provider)


@pytest.mark.parametrize("km, n", [(1, 50), (20, 101), (93, 466), (150, 500)])
def test_sample_count_follows_the_path_length(km, n):
    p = Ground()
    run(p, km)
    assert abs(p.asked - n) <= 1


def test_explicit_sample_count_is_kept():
    p = Ground()
    run(p, 93, n=50)
    assert p.asked == 50


@pytest.mark.parametrize("index", [1, -2])
def test_a_near_antenna_obstruction_alone_is_reported_not_decided(index):
    n = terrain.sample_count(10.0)
    r = run(Ground(block=[index % n]))
    assert r.los_status == "clear" and r.near_site_distance_km is not None
    assert explain(r).startswith("Check near-site obstruction")


def test_an_obstruction_further_out_still_decides():
    r = run(Ground(block=[5]))
    assert r.los_status == "obstructed" and r.near_site_distance_km is None


def test_a_partial_profile_gives_no_result():
    with pytest.raises(ElevationDataError):
        run(Ground(short=3))

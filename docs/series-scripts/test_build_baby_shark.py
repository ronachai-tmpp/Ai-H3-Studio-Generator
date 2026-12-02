import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_baby_shark import section_bounds  # noqa: E402


def test_bounds_cover_song():
    b = section_bounds(116.29, 10.32, 105.17, 9)
    assert len(b) == 11
    assert b[0] == (0, 10.32)
    assert b[-1] == (105.17, 116.29)
    for i in range(len(b) - 1):
        assert b[i][1] == b[i + 1][0]
    expected = (105.17 - 10.32) / 9
    for start, end in b[1:-1]:
        assert abs((end - start) - expected) < 1e-6


def test_bounds_reject_bad_order():
    with pytest.raises(ValueError):
        section_bounds(100, 50, 40, 9)

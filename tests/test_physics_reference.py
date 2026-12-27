# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN Spheromak Core — Python floor against the reference values

"""The Python floor meets the values of the published equations.

The table is the one that the native crate reads. It comes from
``tools/make_physics_reference.py``, which evaluates the equations a second
time with sixty decimal digits and imports nothing of the package.
"""

from __future__ import annotations

import math
import runpy
import struct
from collections.abc import Callable
from dataclasses import astuple
from decimal import localcontext
from pathlib import Path

import pytest
from make_physics_reference import CASES, DISTANCES, PI, TABLE, main, table

from scpn_spheromak_core.errors import DeviceConfigurationError
from scpn_spheromak_core.physics import (
    DISPOSITION_HOLLOW,
    DISPOSITION_PEAKED,
    axial_phases,
    field_sample,
    formation_disposition,
    require_axial_divisions,
    require_radial_station,
    require_ratio_tolerance,
    taylor_eigenvalue,
)

ROOT = Path(__file__).resolve().parents[1]
LARGEST_DISTANCE = 16
"""Steps of binary64, the rounding of a series with room to spare."""
Output = float | bool


def _field_sample(*inputs: float) -> tuple[Output, ...]:
    fraction, index, divisions, radius, length, axis = inputs
    cosine, sine = axial_phases(int(divisions))[int(index)]
    eigenvalue = taylor_eigenvalue(radius, length)
    return astuple(
        field_sample(fraction, index / divisions, cosine, sine, eigenvalue, axis)
    )


def _formation(*inputs: float) -> tuple[Output, ...]:
    *values, name = astuple(formation_disposition(*inputs))
    return (*values, name == DISPOSITION_HOLLOW, name == DISPOSITION_PEAKED)


FLOOR: dict[str, Callable[..., tuple[Output, ...]]] = {
    "taylor_eigenvalue": lambda *inputs: astuple(taylor_eigenvalue(*inputs)),
    "field_sample": _field_sample,
    "formation": _formation,
}
LINES = [
    line
    for line in (ROOT / TABLE).read_text(encoding="utf-8").splitlines()
    if not line.startswith("#")
]
STEPS = [line for line in LINES if line.startswith("steps_between ")]


def steps_between(one: float, other: float) -> int:
    """Count the binary64 values from one number to the other; both zeros are one."""

    def place(value: float) -> int:
        bits: int = struct.unpack("<q", struct.pack("<d", value))[0]
        return bits if bits >= 0 else -(bits + 2**63)

    return abs(place(one) - place(other))


@pytest.mark.parametrize("line", STEPS)
def test_the_distance_is_the_number_of_steps(line: str) -> None:
    """The native reader counts the same steps from the same lines."""
    left, steps = line.split(" = ")
    _, one, other = left.split(" ")
    assert steps_between(float(one), float(other)) == int(steps)
    assert steps_between(float(other), float(one)) == int(steps)


@pytest.mark.parametrize("line", [line for line in LINES if line not in STEPS])
def test_the_floor_meets_the_published_equation(line: str) -> None:
    """Every output lies within sixteen steps of binary64 from the table."""
    left, right = line.split(" = ")
    function, *inputs = left.split(" ")
    outputs = FLOOR[function](*(float(one) for one in inputs))
    expected = right.split(" ")
    assert len(outputs) == len(expected)
    for output, word in zip(outputs, expected, strict=True):
        if isinstance(output, bool):
            assert str(output).lower() == word
        else:
            assert steps_between(output, float(word)) <= LARGEST_DISTANCE


def test_every_limit_is_held_to_its_last_value() -> None:
    """The band holds its own ends; the wall is a station and a point behind it not."""
    outside = math.nextafter(1.5, 2.0), math.nextafter(0.5, 0.0)
    names = [
        formation_disposition(ratio, 1.0, 0.5).disposition
        for ratio in (1.5, 0.5, *outside)
    ]
    assert names == ["relaxed", "relaxed", DISPOSITION_HOLLOW, DISPOSITION_PEAKED]
    assert require_ratio_tolerance(0.0) == 0.0
    with pytest.raises(DeviceConfigurationError, match="relaxed_ratio_tolerance"):
        require_ratio_tolerance(1.0)
    assert require_radial_station("station", 1.0) == 1.0
    with pytest.raises(DeviceConfigurationError, match="station"):
        require_radial_station("station", math.nextafter(1.0, 2.0))
    assert require_axial_divisions(4) == 4
    with pytest.raises(DeviceConfigurationError, match="at least 4"):
        require_axial_divisions(0)


def test_a_caller_with_few_digits_gets_the_same_table() -> None:
    """The tool counts with its own sixty digits, from its first line on."""
    with localcontext(prec=9):
        again = runpy.run_path(str(ROOT / "tools/make_physics_reference.py"))
        assert again["table"]() == table()


def test_the_table_is_the_one_of_the_equations(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The tracked table is current; a changed or missing one is refused."""
    assert float(PI) == math.pi
    assert len(LINES) == len(CASES) + len(DISTANCES)
    assert len(STEPS) == len(DISTANCES)
    assert main(["--check", "--root", str(ROOT)]) == 0
    (tmp_path / TABLE).parent.mkdir(parents=True)
    assert main(["--check", "--root", str(tmp_path)]) == 1
    assert "write it again" in capsys.readouterr().err
    assert main(["--root", str(tmp_path)]) == 0
    assert (tmp_path / TABLE).read_text(encoding="utf-8") == table()
    (tmp_path / TABLE).write_text(table().replace("true", "false"), encoding="utf-8")
    assert main(["--check", "--root", str(tmp_path)]) == 1

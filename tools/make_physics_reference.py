# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN Spheromak Core — reference values of the level-0 physics from the equations

"""Write the reference values that the Python floor and the native crate must meet.

Every value comes from the published equation, evaluated here a second time with
sixty decimal digits. Nothing of the package is imported, so an error in a
formula of the package does not reach the table. An input is the exact double
that the kernels receive, so the only difference left between a kernel and the
table is the rounding of the kernel itself.

Usage: ``make_physics_reference.py [--check]``. Without the option the table is
written; with it the command fails when the tracked table differs.
"""

from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Callable
from decimal import Context, Decimal, localcontext
from pathlib import Path
from typing import Final

TABLE: Final = Path("rust/tests/physics_reference.txt")
DIGITS: Final = Context(prec=60)
HEADER: Final = """\
# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN Spheromak Core — reference values of the level-0 physics
#
# Written by tools/make_physics_reference.py from the published equations with
# sixty decimal digits. One line holds: function, inputs, =, outputs.
# The lines of steps_between hold two numbers and how many binary64 values lie
# from one to the other; both readers check their measure of distance on them.
"""

PI: Final = Decimal("3.14159265358979323846264338327950288419716939937510582097494459")
BESSEL_ZERO: Final = Decimal(
    "3.83170597020751231561443588630816076656454527428780192876229899"
)
"""First positive zero of the Bessel function J1."""

type Value = Decimal | bool


def _bessel(order: int, x: Decimal) -> Decimal:
    """Return J0 or J1 from its power series."""
    term = total = x / 2 if order else Decimal(1)
    step = 0
    while abs(term) > Decimal("1e-58"):
        step += 1
        term *= -((x / 2) ** 2) / (step * (step + order))
        total += term
    return total


def _cosine(x: Decimal) -> Decimal:
    """Return the cosine from its power series."""
    term = total = Decimal(1)
    step = 0
    while abs(term) > Decimal("1e-58"):
        step += 2
        term *= -(x**2) / (step * (step - 1))
        total += term
    return total


def taylor_eigenvalue(radius: Decimal, length: Decimal) -> tuple[Value, ...]:
    """Return the wavenumbers of the lowest relaxed state.

    Parameters
    ----------
    radius
        Radius of the conserver in metres.
    length
        Length of the conserver in metres.

    Returns
    -------
    tuple[Value, ...]
        The members of the eigenvalue in the order of their class.
    """
    radial, axial = BESSEL_ZERO / radius, PI / length
    return radius, length, radial, axial, (radial**2 + axial**2).sqrt()


def field_sample(*inputs: Decimal) -> tuple[Value, ...]:
    """Return the relaxed field at one station of the conserver.

    Parameters
    ----------
    *inputs
        In this order:

        1. radius of the station over the radius of the conserver;
        2. number of the station along the axis;
        3. count of the axial divisions;
        4. radius of the conserver in metres;
        5. its length in metres;
        6. field on the axis in the middle of the conserver in tesla.

    Returns
    -------
    tuple[Value, ...]
        The members of the sample in the order of their class.
    """
    fraction, index, divisions, radius, length, axis = inputs
    height = index / divisions * length
    radial, axial = BESSEL_ZERO / radius, PI / length
    eigenvalue = (radial**2 + axial**2).sqrt()
    phase = axial * height
    # B = lambda A with A from the flux function r J1(k r) sin(l z).
    j0, j1 = (_bessel(order, radial * fraction * radius) for order in (0, 1))
    return (
        fraction,
        index / divisions,
        fraction * radius,
        height,
        -axis * axial / radial * j1 * _cosine(phase),
        axis * eigenvalue / radial * j1 * _cosine(phase - PI / 2),
        axis * j0 * _cosine(phase - PI / 2),
    )


def formation(gun: Decimal, eigenvalue: Decimal, band: Decimal) -> tuple[Value, ...]:
    """Return the ratio of the gun to the eigenvalue and where it lies.

    Parameters
    ----------
    gun
        Current over flux of the gun in inverse metres.
    eigenvalue
        Eigenvalue of the conserver in inverse metres.
    band
        Declared half width of the relaxed band.

    Returns
    -------
    tuple[Value, ...]
        The members of the disposition before its name, then whether the
        ratio lies above and whether it lies below the band.
    """
    ratio = gun / eigenvalue
    return gun, eigenvalue, ratio, band, ratio - 1 > band, 1 - ratio > band


CASES: Final[tuple[tuple[Callable[..., tuple[Value, ...]], tuple[float, ...]], ...]] = (
    (taylor_eigenvalue, (0.47, 0.83)),
    (taylor_eigenvalue, (1.3, 0.37)),
    (field_sample, (0.31, 1.0, 12.0, 0.47, 0.83, 0.23)),
    (field_sample, (0.77, 5.0, 8.0, 1.3, 0.37, 1.9)),
    (field_sample, (0.0, 2.0, 4.0, 0.47, 0.83, 0.23)),
    (formation, (13.7, 9.1, 0.11)),
    (formation, (7.9, 9.1, 0.11)),
    (formation, (9.7, 9.1, 0.11)),
)


DISTANCES: Final = (
    (1.0, math.inf, 0),
    (3.5, math.inf, 16),
    (3.5, math.inf, 17),
    (3.5, -math.inf, 16),
    (-3.5, math.inf, 17),
    (2.0, -math.inf, 16),
    (float.fromhex("0x1.7ffffffffffffp+0"), math.inf, 24),
    (1e-323, -math.inf, 5),
)
"""Start, direction and number of steps, also over a power of two and over zero."""


def table() -> str:
    """Return the text of the reference table.

    Returns
    -------
    str
        Header, one line for each case and one for each distance.
    """
    lines = [HEADER]
    with localcontext(DIGITS):
        for function, inputs in CASES:
            outputs = function(*(Decimal(one) for one in inputs))
            row = [function.__name__, *(repr(one) for one in inputs), "="]
            lines.append(" ".join([*row, *(_written(one) for one in outputs)]) + "\n")
    for start, direction, steps in DISTANCES:
        end = math.nextafter(start, direction, steps=steps)
        lines.append(f"steps_between {start!r} {end!r} = {steps}\n")
    return "".join(lines)


def _written(value: Value) -> str:
    """Return one output as the table holds it."""
    if isinstance(value, Decimal):
        return repr(float(value))
    return str(value).lower()


def main(arguments: list[str] | None = None) -> int:
    """Write the table, or compare it with the tracked one.

    Parameters
    ----------
    arguments
        Command line without the program name; the process arguments by default.

    Returns
    -------
    int
        Zero on success, one when the tracked table differs.
    """
    parser = argparse.ArgumentParser(description="reference values of the physics")
    parser.add_argument("--check", action="store_true", help="only compare")
    parser.add_argument("--root", type=Path, default=Path(), help="repository root")
    options = parser.parse_args(arguments)
    path = options.root / TABLE
    text = table()
    if not options.check:
        path.write_text(text, encoding="utf-8")
        sys.stdout.write(f"wrote {TABLE}\n")
        return 0
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        sys.stdout.write(f"{TABLE} is current\n")
        return 0
    sys.stderr.write(f"{TABLE} differs from the equations, write it again\n")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

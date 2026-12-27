# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN Spheromak Core — spheromak parameter model

"""Validated parameter objects of a spheromak configuration.

The derived quantities implement two standard results and nothing more:
the Taylor-state eigenvalue of a cylindrical flux conserver
``lambda_fc = sqrt((j11 / R)^2 + (pi / L)^2)`` with ``j11`` the first
positive zero of the Bessel function ``J1`` (the shared kernel library's
correctly rounded constant, OEIS A115369; the earlier literal ``3.832``
was its rounding), and the formation-source parameter
``lambda_gun = mu0 I_gun / Phi_bias`` (printed as ``λgun=µ0Igun/ψgun`` in
the filed SSPX report, R. D. Wood et al., UCRL-JRNL-214703 (2005), PDF
p. 8). Both are rough consistency instruments
with documented applicability bounds; no claim about any real machine
follows from them.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Final

from scpn_reactor_kernels.numerics import BESSEL_J1_FIRST_ZERO as BESSEL_J1_FIRST_ZERO

from scpn_spheromak_core.errors import DeviceConfigurationError

MU0: Final = 4.0e-7 * math.pi
"""Vacuum permeability in henry per metre, in the exact pre-2019 SI convention.

``4 pi x 10^-7`` is the convention of the pre-2019 formation literature, so
``lambda_gun`` keeps its printed relations unchanged. Since the
2019 SI revision the permeability is measured: CODATA 2018 gives
``1.25663706212(19) x 10^-6``, which differs from this convention by about
``5.4 x 10^-10`` relative. ``lambda_gun`` is proportional to it, so the
convention moves the formation parameter by the same relative amount, far
below the resolution of the advisory formation threshold. Changing the
convention is a versioned decision, not a silent update.
"""


def require_finite(name: str, value: float) -> float:
    """Return ``value`` when finite, otherwise fail closed.

    Parameters
    ----------
    name
        Field name reported in the rejection message.
    value
        Value under validation.

    Returns
    -------
    float
        The validated value.

    Raises
    ------
    DeviceConfigurationError
        If ``value`` is a truth value, NaN or infinite; such input is
        rejected, never converted or clamped.
    """
    if isinstance(value, bool):
        raise DeviceConfigurationError(f"{name}: must be a number, got {value!r}")
    if not math.isfinite(value):
        raise DeviceConfigurationError(f"{name}: must be finite, got {value!r}")
    return value


def require_positive(name: str, value: float) -> float:
    """Return ``value`` when finite and strictly positive.

    Parameters
    ----------
    name
        Field name reported in the rejection message.
    value
        Value under validation.

    Returns
    -------
    float
        The validated value.

    Raises
    ------
    DeviceConfigurationError
        If ``value`` is non-finite or not strictly positive.
    """
    require_finite(name, value)
    if value <= 0.0:
        raise DeviceConfigurationError(
            f"{name}: must be strictly positive, got {value!r}"
        )
    return value


@dataclass(frozen=True, slots=True)
class FluxConserverGeometry:
    """Cylindrical flux-conserver geometry parameters.

    Parameters
    ----------
    radius_m
        Flux-conserver radius ``R`` in metres; strictly positive.
    length_m
        Flux-conserver length ``L`` in metres; strictly positive.

    Raises
    ------
    DeviceConfigurationError
        If any parameter is non-finite or not strictly positive.
    """

    radius_m: float
    length_m: float

    def __post_init__(self) -> None:
        """Validate the flux-conserver invariants.

        Raises
        ------
        DeviceConfigurationError
            If any parameter is non-finite or not strictly positive.
        """
        require_positive("radius_m", self.radius_m)
        require_positive("length_m", self.length_m)

    def taylor_eigenvalue_per_m(self) -> float:
        """Taylor-state eigenvalue of the cylindrical flux conserver.

        Returns
        -------
        float
            ``lambda_fc = sqrt((j11 / R)^2 + (pi / L)^2)`` in inverse
            metres — the force-free eigenvalue of the minimum-energy
            state in a cylindrical conserver (the eigenvalue of
            ``curl B = lambda_fc B`` as defined in the filed E. B. Hooper
            et al. (2003) report, PDF p. 5; the cylindrical form is the
            Chandrasekhar-Kendall separation),
            evaluated as ``sqrt(k_r k_r + k_z k_z)`` with ``k_r = j11 / R``
            and ``k_z = pi / L`` (the level-0 physics reproduces it bit
            for bit).

        Examples
        --------
        >>> conserver = FluxConserverGeometry(0.5, 1.0)
        >>> print(f"{conserver.taylor_eigenvalue_per_m():.3f} 1/m")
        8.282 1/m
        """
        radial = BESSEL_J1_FIRST_ZERO / self.radius_m
        axial = math.pi / self.length_m
        return math.sqrt(radial * radial + axial * axial)


@dataclass(frozen=True, slots=True)
class FormationSource:
    """Coaxial-gun formation-source parameters.

    Parameters
    ----------
    gun_current_ma
        Peak gun current ``I_gun`` in mega-amperes; strictly positive.
    bias_flux_mwb
        Bias (stuffing) poloidal flux ``Phi_bias`` in milliwebers;
        strictly positive.

    Raises
    ------
    DeviceConfigurationError
        If any parameter is non-finite or not strictly positive.
    """

    gun_current_ma: float
    bias_flux_mwb: float

    def __post_init__(self) -> None:
        """Validate the formation-source invariants.

        Raises
        ------
        DeviceConfigurationError
            If any parameter is non-finite or not strictly positive.
        """
        require_positive("gun_current_ma", self.gun_current_ma)
        require_positive("bias_flux_mwb", self.bias_flux_mwb)

    def gun_lambda_per_m(self) -> float:
        """Formation-source parameter of the coaxial gun.

        Returns
        -------
        float
            ``lambda_gun = mu0 I_gun / Phi_bias`` in inverse metres,
            with the current in amperes and the flux in webers
            (Wood et al. 2005, PDF p. 8).

        Examples
        --------
        >>> print(f"{FormationSource(0.1, 15.0).gun_lambda_per_m():.3f} 1/m")
        8.378 1/m
        """
        return MU0 * (self.gun_current_ma * 1.0e6) / (self.bias_flux_mwb * 1.0e-3)

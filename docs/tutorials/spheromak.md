<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN Spheromak Core — tutorial: a spheromak
-->

# Tutorial: a spheromak from declaration to record

This page follows one synthetic design through the package: a validated
configuration, the relaxed state of its flux conserver, the comparison with the gun
that forms it, and the complete level-0 record with its digest. The numbers describe
no real machine. Every example runs in the test suite, so the output shown is the
output of the code.

## Declare the configuration

A configuration names its device class, the flux conserver, the formation source, and
the registry version that the class identifier comes from.

```pycon
>>> from scpn_spheromak_core import (
...     DeviceConfiguration,
...     FluxConserverGeometry,
...     FormationSource,
...     RegistryBinding,
... )
>>> registry = RegistryBinding(
...     version="1.0.0",
...     digest_sha256="786d9542ce76c56dd7748fa948b17efed6c073525e527ce90e6d5e29a2d00090",
... )
>>> configuration = DeviceConfiguration(
...     identifier="spheromak",
...     geometry=FluxConserverGeometry(radius_m=0.5, length_m=1.0),
...     source=FormationSource(gun_current_ma=0.1, bias_flux_mwb=15.0),
...     external_toroidal_field_coils=False,
...     registry=registry,
... )
>>> configuration.consistency_report()
()

```

A spheromak makes its toroidal field itself. A device with external toroidal field
coils is another class and is refused:

```pycon
>>> from dataclasses import replace
>>> replace(configuration, external_toroidal_field_coils=True)
Traceback (most recent call last):
    ...
scpn_spheromak_core.errors.DeviceConfigurationError: external_toroidal_field_coils: must be false — the spheromak toroidal field is self-generated

```

## The relaxed state

A plasma in a flux conserver relaxes towards a field that is parallel to its own
current everywhere. The ratio of the two is one number, and the size of the
conserver alone decides it:

```pycon
>>> from scpn_spheromak_core import conserver_eigenvalue
>>> eigenvalue = conserver_eigenvalue(configuration.geometry)
>>> print(f"{eigenvalue.radial_wavenumber_per_m:.3f} 1/m across the radius")
7.663 1/m across the radius
>>> print(f"{eigenvalue.axial_wavenumber_per_m:.3f} 1/m along the axis")
3.142 1/m along the axis
>>> print(f"{eigenvalue.eigenvalue_per_m:.3f} 1/m together")
8.282 1/m together

```

## Gun and conserver

The gun has such a number too, from its current and its magnetic flux. A published
rule of thumb expects the formation when the gun reaches the value of the conserver:

```pycon
>>> from scpn_spheromak_core import formation_disposition
>>> gun = configuration.source.gun_lambda_per_m()
>>> formation = formation_disposition(gun, eigenvalue.eigenvalue_per_m, tolerance=0.1)
>>> print(f"{gun:.3f} 1/m, ratio {formation.ratio:.3f}: {formation.disposition}")
8.378 1/m, ratio 1.011: relaxed

```

A gun with less current is accepted and reported:

```pycon
>>> weak = replace(
...     configuration, source=FormationSource(gun_current_ma=0.05, bias_flux_mwb=15.0)
... )
>>> for finding in weak.consistency_report():
...     print(f"{finding.field}: {finding.message}")
source.gun_current_ma: formation-source parameter 4.189 1/m is below the flux-conserver Taylor eigenvalue 8.282 1/m; spheromak formation is not expected below the declared threshold

```

## The complete level-0 record

`level0_physics` adds the field on a grid. The field on the axis is a declared input.
In the middle plane the axial field changes its sign between the axis and the wall:

```pycon
>>> from scpn_spheromak_core import ModelInputs, level0_physics
>>> inputs = ModelInputs(
...     axis_field_t=0.2,
...     radial_stations=(0.0, 0.25, 0.5, 0.75, 1.0),
...     axial_divisions=4,
...     relaxed_ratio_tolerance=0.1,
... )
>>> record = level0_physics(configuration, inputs)
>>> for sample in record.field:
...     if sample.axial_fraction == 0.5:
...         print(f"r/a {sample.radial_fraction:.2f}: {sample.axial_field_t:+.3f} T")
r/a 0.00: +0.200 T
r/a 0.25: +0.157 T
r/a 0.50: +0.055 T
r/a 0.75: -0.043 T
r/a 1.00: -0.081 T

```

The record is serialised canonically. Its digest identifies the configuration, the
inputs and every result together, and the statements on what the record does not
claim are part of it.

```pycon
>>> record.digest_sha256()
'7f0591791595e27e4da24be48ce3c817f74ab2d7142fda5d0dd08beb51fe3497'
>>> record.to_record()["non_claims"][1]
'no equation is solved: no equilibrium reconstruction, no stability, confinement, helicity-balance or resistive-decay calculation'

```

## Where to go next

- [Architecture](../ARCHITECTURE.md) places the package among its neighbours.
- [Device 3D model contract](../DEVICE_3D_MODEL_CONTRACT.md) continues from the same
  configuration to a closed 3D model of the device.
- [ADR 0005](../adr/0005-level0-device-physics.md) names the source of each closed
  form.

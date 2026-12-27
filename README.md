<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN Spheromak Core — README
-->

<div align="center">
  <img src="docs/assets/repo_header.png"
       alt="Nested winding field lines occupy a compact spheromak volume.">
</div>

# SCPN Spheromak Core

[![CI](https://github.com/anulum/scpn-spheromak-core/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/anulum/scpn-spheromak-core/actions/workflows/ci.yml)
[![CodeQL](https://github.com/anulum/scpn-spheromak-core/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/anulum/scpn-spheromak-core/actions/workflows/codeql.yml)
[![Pre-commit](https://github.com/anulum/scpn-spheromak-core/actions/workflows/pre-commit.yml/badge.svg?branch=main)](https://github.com/anulum/scpn-spheromak-core/actions/workflows/pre-commit.yml)
[![Security audit](https://github.com/anulum/scpn-spheromak-core/actions/workflows/security-audit.yml/badge.svg?branch=main)](https://github.com/anulum/scpn-spheromak-core/actions/workflows/security-audit.yml)
[![Docs](https://github.com/anulum/scpn-spheromak-core/actions/workflows/docs.yml/badge.svg?branch=main)](https://github.com/anulum/scpn-spheromak-core/actions/workflows/docs.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/anulum/scpn-spheromak-core/badge)](https://scorecard.dev/viewer/?uri=github.com/anulum/scpn-spheromak-core)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24958974.svg)](https://doi.org/10.5281/zenodo.24958974)
[![License: AGPL-3.0-or-later](https://img.shields.io/badge/License-AGPL--3.0--or--later-blue.svg)](LICENSE)
[![Commercial license available](https://img.shields.io/badge/Commercial_license-available-success.svg)](mailto:protoscience@anulum.li?subject=SCPN%20Spheromak%20Core%20Commercial%20License)
[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/anulum)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-anulum-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/anulum)

Governed device-family repository for spheromak fusion systems within the
SCPN Reactor Systems Research Group. This repository is the designated
owner of device-level truth for the `spheromak` configuration of the SCPN
Phase Orchestrator reactor registry (compact toroid).

**Evidence maturity: `computational_prototype`** (per-capability; ADR 0002).
Five capabilities are implemented: the device configuration model —
validated parameter objects with documented consistency estimates,
canonical serialisation, and a data-only SPO registry pin
(evidence: `VALIDATION.md#device-configuration-model`); the
diagnostic and clock semantics model — synthetic channel and clock
declarations aligned fail-closed with the pinned SPO observability
catalogue (ADR 0003, evidence:
`VALIDATION.md#diagnostic-and-clock-semantics`); the level-0 device
physics — the cylindrical Taylor eigenvalue of the flux conserver, the
relaxed-state field on a declared grid and the formation disposition of
the coaxial source evaluated on the validated configuration through the
pinned shared Bessel and unit-circle kernels of `scpn-reactor-kernels`,
with optional native kernels proven bit-exact against the Python floor
(ADR 0005 and ADR 0006, evidence: `VALIDATION.md#level-0-device-physics`);
the device 3D model — the validated device geometry of the gun-driven
assembly tessellated deterministically into closed triangle meshes of five
analytic bodies, exported as binary STL and glTF 2.0 binary and proven
bit-exact against the library's native module; and the device CAD model —
the same five bodies as B-rep solids built by the pinned OpenCASCADE
kernel through the library's `cad` group, checked fail-closed by the
library's evidence kernel against the analytic closed forms, exported as a
normalised deterministic STEP file whose digest the model record carries
with the back-end versions (ADR 0007, evidence:
`VALIDATION.md#device-3d-model` and `VALIDATION.md#device-cad-model`,
consumer contract `docs/DEVICE_3D_MODEL_CONTRACT.md`).
No parameter set or channel describes any real machine or diagnostic; the
claim inventory is empty and verified by the domain validator.

## Scope

This repository owns, for the spheromak device family:

- the analytic device physics models: closed-form and 0-D models from the
  spheromak literature evaluated on the validated configuration (no
  solver code, no FUSION seam); the Bessel and unit-circle kernels they
  use are the shared kernel library's, pinned here, not owned here;
- the device geometry and its 3D models: the gun-driven mechanical
  envelope (flux-conserver wall, coaxial gun electrodes, end wall) and
  the deterministic analytic-surface and B-rep models derived from it,
  with open-format exports (no engineering property carried); the
  tessellation, mesh, export, CAD and evidence kernels themselves are the
  shared kernel library's, pinned here, not owned here;
- the device boundary: plant and experiment truth, shot lifecycle, and
  configuration policy for simply connected compact toroids whose toroidal
  and poloidal fields are both generated by internal plasma currents near a
  Taylor minimum-energy relaxed state, with no central column and no
  toroidal-field circuit linking the plasma;
- formation and sustainment semantics by magnetised coaxial-gun helicity
  injection, including helicity-balance accounting at device level;
- diagnostic semantics, reference frames, and clock identity declarations;
- actuator-response model boundaries and the declared safety envelope
  (including tilt/shift stability boundaries set by the flux conserver);
- the device-owned CONTROL adapter specification;
- the binding to the SCPN Phase Orchestrator reactor registry
  (version `1.0.0`, digest
  `786d9542ce76c56dd7748fa948b17efed6c073525e527ce90e6d5e29a2d00090`);
- the machine-readable domain manifest `reactor-domain.json` and the derived
  Studio portfolio descriptor (integration state `not_federated`).

## Explicit exclusions

- **Reversed-field pinch** (external toroidal-field circuit, toroidal
  vessel): `SCPN-RFP-CORE`.
- **Field-reversed configuration** (negligible toroidal field):
  `SCPN-FRC-CORE`; the pulsed FRC/MIF merge-compression workflow belongs to
  `SCPN-MIF-CORE`.
- **Axisymmetric tokamaks**: `SCPN-TOKAMAK-CORE`.
- **Solver mathematics and validation evidence**: `SCPN-FUSION-CORE` until
  an exact surface passes the reactor family migration gate; no solver code
  exists in, or was copied into, this repository.
- **Typed signal semantics and comparability**: `SCPN-PHASE-ORCHESTRATOR`
  (review-only output; never actuation).
- **Control admission and action formation**: `SCPN-CONTROL` is the sole
  software authority that forms an admitted `ControlAction`.
- **Machine protection**: independent systems retain the final veto.
- **Portfolio presentation, identity, entitlement, and execution gating**:
  `SCPN-STUDIO`.

## Non-claims

This repository is not machine-ready, not safety-certified, and not
reactor-ready. It contains no implemented solver, no controller, no
experimental correlation, no dataset, and no published artefact; the
level-0 relaxed-state closed forms and their timing benchmark are
computational prototypes, not validated equilibrium, formation or
confinement claims, and no parameter set describes or validates any real
machine. Formation-source choices and fuel-cycle choices are
configuration facets, not separate claims. No capability has reached any
evidence-maturity state beyond `computational_prototype`.

## Installation

The package needs Python 3.13 or later. It is installed from this
repository; it is not on PyPI yet.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install "scpn-spheromak-core @ git+https://github.com/anulum/scpn-spheromak-core.git@v0.1.0"
```

The optional CAD back-end (B-rep geometry and STEP export) is the `cad`
extra; it also needs the host's OpenGL utility library (`libglu1-mesa` on
Debian and Ubuntu):

```bash
python -m pip install "scpn-spheromak-core[cad] @ git+https://github.com/anulum/scpn-spheromak-core.git@v0.1.0"
```

For an environment whose every download is checked against a hash, install
from a checkout of the release tag. The build back-end comes from its own
hash-locked set first, and both packages are then built without build
isolation, so pip fetches nothing unhashed:

```bash
git clone --branch v0.1.0 https://github.com/anulum/scpn-spheromak-core.git
cd scpn-spheromak-core
python -m pip install --require-hashes -r requirements-build.txt
python -m pip install --no-build-isolation --require-hashes -r requirements-kernels.txt
python -m pip install --no-build-isolation --no-deps .
```

## Quick start

Validate a synthetic spheromak configuration and compare the level-0
formation parameter of its gun, lambda_gun = mu0 I_gun / Phi_bias, with
the Taylor eigenvalue of its cylindrical flux conserver. The parameter
set describes no real machine; the registry pin is the one this
repository binds to.

```python
from scpn_spheromak_core import configuration_from_record
from scpn_spheromak_core.physics import conserver_eigenvalue

record = {
    "identifier": "spheromak",
    "geometry": {"radius_m": 0.5, "length_m": 1.0},
    "source": {"gun_current_ma": 0.1, "bias_flux_mwb": 15.0},
    "external_toroidal_field_coils": False,
    "registry": {
        "version": "1.0.0",
        "digest_sha256": "786d9542ce76c56dd7748fa948b17efed6c073525e527ce90e6d5e29a2d00090",
    },
}
configuration = configuration_from_record(record)
print(configuration.digest_sha256())
gun = configuration.source.gun_lambda_per_m()
conserver = conserver_eigenvalue(configuration.geometry).eigenvalue_per_m
print(f"lambda_gun / lambda_fc = {gun / conserver:.2f}")
```

It prints the configuration digest and the ratio of the two:

```text
b927c4b1d8513faf8eb7812483f0885125696ea0bcfeac5f710b3a3c0b9bda92
lambda_gun / lambda_fc = 1.01
```

`tests/test_readme_quick_start.py` runs this example and compares its output
with the text above. The tutorial
[`docs/tutorials/spheromak.md`](docs/tutorials/spheromak.md) continues
from here to the complete level-0 record.

## Architecture

The five-surface boundary and the position of this repository in the SCPN
ecosystem are defined in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and
fixed by
[`docs/adr/0001-repository-boundary.md`](docs/adr/0001-repository-boundary.md).
The threat model is in [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md); the
CONTROL adapter contract is in
[`docs/CONTROL_ADAPTER_SPECIFICATION.md`](docs/CONTROL_ADAPTER_SPECIFICATION.md).

## Validation

Every gate currently active in this repository is listed in
[`VALIDATION.md`](VALIDATION.md). The local sequence is:

```bash
make lint        # ruff, pydoclint, bandit, import contracts, declared dependencies
make typecheck   # mypy --strict and basedpyright
make test        # pytest with 100 % statement and branch coverage, then with runtime type checks
make validate    # domain manifest, descriptor, inventory, workflow and public API checks
make links       # strict documentation site and its internal links
make changelog   # change fragments render
make rust        # format, lint and test the optional native kernels
make preflight   # the full fail-closed gate sequence
```

## Security

See [`SECURITY.md`](SECURITY.md) for the supported states and the private
reporting route (<protoscience@anulum.li>).

## Licensing

AGPL-3.0-or-later for the public repository, with a commercial licence
available (see [`NOTICE.md`](NOTICE.md)). Licence texts are under
[`LICENSES/`](LICENSES/); machine-readable licensing metadata follows
REUSE 3.x (`REUSE.toml`).

## Citation

Citation metadata is provided in [`CITATION.cff`](CITATION.cff). Every release
is archived on Zenodo under the concept DOI
[10.5281/zenodo.24958974](https://doi.org/10.5281/zenodo.24958974), which always
resolves to the latest version. The source archive of version 0.1.0 has the
version DOI [10.5281/zenodo.24958975](https://doi.org/10.5281/zenodo.24958975).

<p align="center">
  <a href="https://www.anulum.li">
    <img src="docs/assets/protoscience_logo.png" height="44" alt="PROTOSCIENCE">
  </a>
  <br><br>
  <a href="https://www.anulum.li">
    <img src="docs/assets/anulum_logo.png" height="70" alt="ANULUM">
  </a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://www.anulum.li">
    <img src="docs/assets/fortis_studio_logo.jpg" height="70" alt="Fortis Studio">
  </a>
  <br>
  <em>Developed by <a href="https://www.anulum.li">ANULUM</a> / Fortis Studio under PROTOSCIENCE</em>
</p>

## Text and data mining reservation

The rightsholder, Miroslav Šotek (ANULUM), expressly reserves the use of the
works in this repository for text and data mining, including the collection of
this content for, and its use in, training, fine-tuning or evaluating machine
learning and artificial intelligence models, in accordance with Article 4(3) of
Directive (EU) 2019/790 and the national provisions transposing it.

No permission for such use has been granted beyond what the licence in
`LICENSE` grants. This reservation does not change that licence: uses the
licence permits remain permitted on its terms, including its attribution and
share-alike conditions.

Reservation made on 2026-10-19. Requests for permission: contact the
rightsholder through the contact listed in this repository.

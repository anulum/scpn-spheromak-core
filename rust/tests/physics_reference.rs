// SPDX-License-Identifier: AGPL-3.0-or-later
// Commercial license available
// © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
// © Code 2020–2026 Miroslav Šotek. All rights reserved.
// ORCID: 0009-0009-3560-0851
// Contact: www.anulum.li | protoscience@anulum.li
// SCPN Spheromak Core — native kernels against the reference values

//! Every kernel meets the values that the published equations give with
//! sixty decimal digits, and every threshold decides as it is documented.

use scpn_spheromak_native::eigenvalue::taylor_eigenvalue;
use scpn_spheromak_native::field::{
    axial_phases, field_sample, require_axial_divisions, require_radial_station,
};
use scpn_spheromak_native::formation::{
    formation_disposition, DISPOSITION_HOLLOW, DISPOSITION_PEAKED, DISPOSITION_RELAXED,
};

/// Written by `tools/make_physics_reference.py`.
const TABLE: &str = include_str!("physics_reference.txt");

/// Largest distance in steps of binary64: the rounding of a series with room
/// to spare.
const LARGEST_DISTANCE: u64 = 16;

/// Count the binary64 values from one number to the other; both zeros are one.
fn steps_between(one: f64, other: f64) -> u64 {
    let place = |value: f64| {
        let bits = i64::from_ne_bytes(value.to_ne_bytes());
        if bits >= 0 {
            bits
        } else {
            i64::MIN - bits
        }
    };
    place(one).abs_diff(place(other))
}

/// One output of a kernel in the words of the table.
#[derive(Debug, Clone, Copy)]
enum Output {
    Number(f64),
    Flag(bool),
    Count(u64),
}

impl Output {
    /// Compare with one word of the table.
    fn meets(self, expected: &str) -> bool {
        match self {
            Self::Number(value) => {
                let reference: f64 = expected.parse().expect("a number of the table");
                steps_between(value, reference) <= LARGEST_DISTANCE
            }
            Self::Flag(value) => expected == value.to_string(),
            Self::Count(value) => expected == value.to_string(),
        }
    }
}

/// Evaluate the kernel that a line of the table names.
fn evaluate(function: &str, x: &[f64]) -> Vec<Output> {
    use Output::{Count, Flag, Number};
    match function {
        "steps_between" => vec![Count(steps_between(x[0], x[1]))],
        "taylor_eigenvalue" => {
            let e = taylor_eigenvalue(x[0], x[1]).expect("an eigenvalue");
            vec![
                Number(e.radius_m),
                Number(e.length_m),
                Number(e.radial_wavenumber_per_m),
                Number(e.axial_wavenumber_per_m),
                Number(e.eigenvalue_per_m),
            ]
        }
        "field_sample" => {
            let e = taylor_eigenvalue(x[3], x[4]).expect("an eigenvalue");
            let [cosine, sine] = axial_phases(x[2] as usize).expect("phases")[x[1] as usize];
            let s = field_sample(x[0], x[1] / x[2], cosine, sine, &e, x[5]).expect("a sample");
            vec![
                Number(s.radial_fraction),
                Number(s.axial_fraction),
                Number(s.radius_m),
                Number(s.height_m),
                Number(s.radial_field_t),
                Number(s.azimuthal_field_t),
                Number(s.axial_field_t),
            ]
        }
        "formation" => {
            let f = formation_disposition(x[0], x[1], x[2]).expect("a disposition");
            vec![
                Number(f.gun_lambda_per_m),
                Number(f.eigenvalue_per_m),
                Number(f.ratio),
                Number(f.relaxed_ratio_tolerance),
                Flag(f.disposition == DISPOSITION_HOLLOW),
                Flag(f.disposition == DISPOSITION_PEAKED),
            ]
        }
        other => panic!("the table names an unknown kernel: {other}"),
    }
}

#[test]
fn every_kernel_meets_the_published_equations() {
    let mut lines = 0;
    for line in TABLE.lines().filter(|line| !line.starts_with('#')) {
        let (left, right) = line.split_once(" = ").expect("a line of the table");
        let mut words = left.split(' ');
        let function = words.next().expect("a function");
        let inputs: Vec<f64> = words.map(|word| word.parse().expect("an input")).collect();
        let outputs = evaluate(function, &inputs);
        let expected: Vec<&str> = right.split(' ').collect();
        assert_eq!(outputs.len(), expected.len(), "{line}");
        for (place, (output, word)) in outputs.iter().zip(&expected).enumerate() {
            assert!(output.meets(word), "{line}: output {place} is {output:?}");
        }
        lines += 1;
    }
    assert_eq!(lines, 16);
}

/// The next number above a positive one; `f64::next_up` came with Rust 1.86.
fn above(value: f64) -> f64 {
    f64::from_bits(value.to_bits() + 1)
}

/// The next number below a positive one; `f64::next_down` came with Rust 1.86.
fn below(value: f64) -> f64 {
    f64::from_bits(value.to_bits() - 1)
}

#[test]
fn every_limit_is_held_to_its_last_value() {
    let name = |ratio| {
        formation_disposition(ratio, 1.0, 0.5)
            .expect("a name")
            .disposition
    };
    assert_eq!(name(1.5), DISPOSITION_RELAXED);
    assert_eq!(name(0.5), DISPOSITION_RELAXED);
    assert_eq!(name(above(1.5)), DISPOSITION_HOLLOW);
    assert_eq!(name(below(0.5)), DISPOSITION_PEAKED);
    assert!(formation_disposition(1.0, 1.0, 0.0).is_ok());
    assert!(formation_disposition(1.0, 1.0, 1.0).is_err());
    assert_eq!(require_radial_station("station", 1.0), Ok(1.0));
    assert!(require_radial_station("station", above(1.0)).is_err());
    assert_eq!(require_axial_divisions(4), Ok(4));
    let message = |count| require_axial_divisions(count).unwrap_err().message;
    assert_eq!(message(0), "axial_divisions: must be at least 4, got 0");
    assert_eq!(
        message(6),
        "axial_divisions: must be a multiple of 4, got 6"
    );
}

#[test]
fn an_input_outside_the_model_is_refused_with_its_name() {
    let radius = |value| taylor_eigenvalue(value, 1.0).unwrap_err().message;
    assert_eq!(radius(f64::INFINITY), "radius_m: must be finite, got inf");
    assert_eq!(radius(0.0), "radius_m: must be strictly positive, got 0.0");
    let gun = |value| formation_disposition(value, 1.0, 0.1).unwrap_err().message;
    assert_eq!(gun(f64::NAN), "gun_lambda_per_m: must be finite, got NaN");
    assert_eq!(
        gun(0.0),
        "gun_lambda_per_m: must be strictly positive, got 0.0"
    );
    let e = taylor_eigenvalue(1.0, 1.0).expect("an eigenvalue");
    let axis = |value| {
        field_sample(0.5, 0.5, 0.0, 1.0, &e, value)
            .unwrap_err()
            .message
    };
    assert_eq!(axis(f64::INFINITY), "axis_field_t: must be finite, got inf");
    assert_eq!(
        axis(0.0),
        "axis_field_t: must be strictly positive, got 0.0"
    );
    let station = |value| {
        require_radial_station("station", value)
            .unwrap_err()
            .message
    };
    assert_eq!(station(f64::NAN), "station: must be finite, got NaN");
    assert!(station(-0.25).contains("within [0, 1]"));
}

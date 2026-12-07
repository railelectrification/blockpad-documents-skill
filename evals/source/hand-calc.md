# Shaft sizing — drive shaft S-1 (hand calc)

*Reconstructed fixture for eval 3. The original file referenced by evals.json was
not in the repository.*

## Given
- Transmitted power: P = 15 kW
- Shaft speed: N = 1750 rpm
- Allowable shear stress: τ_allow = 40 MPa
- Service / shock factor: K = 1.5

## Torque
- Angular velocity: ω = N converted to rad/s = 183.26 rad/s
- Torque: T = P / ω = 81.85 N·m
- Design torque: T_d = K · T = 122.78 N·m

## Required diameter (solid circular shaft)
- τ = 16 T / (π d³)  →  d_req = (16 T_d / (π τ_allow))^(1/3) = 25.004 mm
- Round up to the next 5 mm: d = 30 mm

## Check
- Actual shear stress: τ_act = 16 T_d / (π d³) = 23.16 MPa < 40 MPa  → OK

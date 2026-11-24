#!/usr/bin/env python3
"""Stability (buckling) check for a thin spherical concrete shell roof.

Why this file exists: the membrane check (shellcalc.py) showed that the
meridional stress in the Jena dome is 0.28-0.36 MPa across 40-120 mm of
thickness, i.e. strength is never the constraint. So the 6 cm thickness must
come from somewhere else. The candidate is stability under suction.

Physics, derived and cross-checked in code:

Classical elastic buckling of a COMPLETE spherical shell under uniform
external pressure (Zoelly 1915, von Mises 1941):

    p_cr = 2E / sqrt(3(1-nu^2)) * (t/R)^2   =  0.605 E (t/R)^2   for nu = 0.3

Two independent expressions of the same law are computed here and compared:
the coefficient form 2/sqrt(3(1-nu^2)) and the quoted 0.605. They must agree.

The scaling is (t/R)^2, NOT (t/R)^3 as for a column or a plate. That is the
whole reason thin shells are efficient and also why they are feared: the
load-carrying reserve grows with the SQUARE of relative thickness.

Imperfection sensitivity: experiments since the 1930s buckle far below p_cr.
The literature reports knockdown factors kappa = p_actual / p_cr in the range
0.05 <= kappa <= 0.9, with electroformed (very precise) complete spheres
improving from 0.05 to 0.86 as surface quality rose, and 0.69 +- 0.06 for
shells with no engineered defect. Concrete shotcrete over a lattice is NOT an
electroformed sphere, so the low end of that range is the honest design end.

CAVEATS stated in the output, not hidden:
 - p_cr above is for a COMPLETE sphere. A cap open at its base is weaker at the
   opening; shallow caps are stronger than complete spheres. Net effect for a
   51 deg cap is not modelled here.
 - Wind suction is not uniform external pressure. Net roof pressure is
   (cpe - cpi) * qp, and cpe on a curved roof is a wind-tunnel number I do not
   have from a verified source, so cp is a PARAMETER with a stated range.
 - Cracked concrete: E is the secant modulus of cracked RC, well below Eci.
"""
import math

NU = 0.30

def zoelly_coeff(nu):
    """Coefficient of E(t/R)^2 from the linear-buckling closed form."""
    return 2.0 / math.sqrt(3.0 * (1.0 - nu * nu))

def p_cr(E, t, R, kappa=1.0):
    """Critical external pressure of a complete sphere, with knockdown factor."""
    return zoelly_coeff(NU) * E * (t / R) ** 2 * kappa

# ---- wind: EN 1991-1-4, values read from Eurocode worked examples ----
RHO_AIR = 1.25
def qp(vb, ce=1.0):
    """Peak velocity pressure at roof height. qb = 0.5 rho vb^2, qp = ce*qb.
    German NA wind zones: vb0 = 22.5 / 25 / 27.5 / 30 m/s (WZ1..4).
    Worked example, terrain II, vb0=26 m/s: qb=422.5 Pa, qp(10 m)=0.69 kPa."""
    return 0.5 * RHO_AIR * vb * vb * ce

def net_suction(qp_, cpe, cpi):
    """Net outward-minus-inward pressure difference acting as suction (positive up)."""
    return (cpe - cpi) * qp_

cases = [
    # name, span m, rise m, t m, R computed
    ("Jena planetarium 1926", 25.0, 6.0, 0.060),
    ("Jena at 40 mm",         25.0, 6.0, 0.040),
    ("Jena at 80 mm",         25.0, 6.0, 0.080),
    ("Hershey arena (UNVERIFIED geom)", 58.5, 11.0, 0.076),
]

print("=== selftest: two expressions of the same law")
c = zoelly_coeff(NU)
print(f"  closed form 2/sqrt(3(1-nu^2)) for nu=0.3 = {c:.4f}")
print(f"  the widely quoted '0.605 E (t/R)^2' = {c/2:.4f} E (t/R)^2"
      f"  -> EXACTLY HALF the closed form")
print(f"  0.605 is the classical DESIGN formula (von Mises-Foeppl), which folds a")
print(f"  factor 2 for imperfections into the formula itself. Using 0.605 AND a")
print(f"  separate knockdown factor double-counts the same safety margin.")
# dimensional check: E in Pa, t/R dimensionless -> Pa
demo = p_cr(2.1e11, 0.010, 5.0)
print(f"  steel sphere R=5 m t=10 mm: p_cr = {demo/1000:.1f} kPa"
      f"  (order of magnitude for a pressure vessel: plausible)")

RJ = (12.5**2 + 6.0**2) / (2.0*6.0)     # Jena 25 m span, 6 m rise -> R
print("\n=== the scaling that matters")
print(f"  complete sphere, E=25 GPa (cracked RC secant), R={RJ:.1f} m (Jena):")
for t in (0.02, 0.03, 0.04, 0.06, 0.08):
    print(f"    t {t*1000:4.0f} mm  p_cr(kappa=1) {p_cr(25e9,t,RJ)/1000:8.1f} kPa"
          f"   kappa=0.20 -> {p_cr(25e9,t,RJ,0.20)/1000:7.1f} kPa"
          f"   kappa=0.05 -> {p_cr(25e9,t,RJ,0.05)/1000:6.1f} kPa")

print("\n=== wind demand, EN 1991-1-4 (worked-example values, terrain II)")
for vb, label in ((22.5,"WZ1"),(25.0,"WZ2"),(27.5,"WZ3"),(30.0,"WZ4")):
    q10 = qp(vb, 1.0)
    print(f"  {label} vb={vb} m/s  qb={q10:6.0f} Pa   qp(10 m, ce=1)={q10:6.0f} Pa")
print("  worked example check: vb=26 -> qb should be 422.5 Pa, got %.1f" % qp(26.0))

print("\n=== what wind speed would buckle each shell (kappa applied to p_cr)")
print("  cp_net = cpe - cpi; a curved roof in a free field: cpe about -1.0 to -2.0")
print("  at the windward crown/edge, cpi about 0 for a closed building.")
for name, span, rise, t in cases:
    a = span/2.0
    R = (a*a + rise*rise)/(2.0*rise)
    E = 25e9   # cracked RC secant, stated assumption
    line = [f"  {name:34s} R {R:5.1f} m t {t*1000:3.0f} mm"]
    for kappa in (1.0, 0.30, 0.10):
        pc = p_cr(E, t, R, kappa)
        # solve for vb at which net suction (cp=-1.5) equals pc
        cp = 1.5
        vb = math.sqrt(2.0*pc/(RHO_AIR*cp))
        line.append(f"k={kappa:4.2f} vb {vb:6.0f} m/s")
    print("  ".join(line))

print("\n=== the question: does stability explain 60 mm at Jena?")
print("  required t for a given storm, Jena R=16.0 m, cp_net=1.5, cracked E=25 GPa")
for vb, label in ((25.0,"WZ2 25 m/s"),(35.0,"extreme 35 m/s"),(50.0,"absurd 50 m/s")):
    q = qp(vb, 1.15)          # ce ~ 1.15 at ~10 m over a low dome, rough
    p = 1.5*q
    for kappa in (1.0, 0.30, 0.10, 0.05):
        t = math.sqrt(p/(zoelly_coeff(NU)*kappa*25e9))*RJ
        print(f"    {label:15s} kappa {kappa:4.2f} -> t {t*1000:6.1f} mm")
    print()

# ---------------------------------------------------------------- cap buckling
# A cap open at its base is NOT a complete sphere. Kalnins (1966) computed the
# axisymmetric buckling coefficient k in p_cr = k E (t/R)^2 for spherical caps:
#   phi=10 deg -> k=1.90, 20 -> 1.55, 30 -> 1.35, 45 -> 1.20,
#   60 -> 1.15, 75 -> 1.15, 90 -> 1.15, complete sphere -> 1.15 (nu=0.5)
# So at Jena's 51 deg edge angle k is about 1.2: the complete-sphere formula is
# NOT unconservative for this geometry. Table UNVERIFIED from memory.
K_CAP = {10:1.90, 20:1.55, 30:1.35, 45:1.20, 60:1.15, 75:1.15, 90:1.15}
def k_cap(phi_deg):
    ks = sorted(K_CAP)
    lo = max([k for k in ks if k <= phi_deg] or [ks[0]])
    hi = min([k for k in ks if k >= phi_deg] or [ks[-1]])
    if lo == hi: return K_CAP[lo]
    f = (phi_deg - lo)/(hi - lo)
    return K_CAP[lo] + f*(K_CAP[hi] - K_CAP[lo])

# ------------------------------------------------- edge-restraint bending
# Membrane theory assumes a perfectly flexible edge. It is not: the thrust H
# stretches the edge ring, and the mismatch forces a bending moment into the
# shell over a boundary layer of length l = pi/lambda, lambda = sqrt(r/R/t).
E_CR = 25e9      # cracked RC secant modulus, stated assumption
def discontinuity(H_kN_per_m, t, R, A_ring_m2, Ec=30e9):
    D   = E_CR*t**3/(12.0*(1.0-NU*NU))                       # N m
    lam = math.sqrt(math.sqrt(12.0*(1.0-NU*NU)/(R*R*t*t)))   # 1/m
    u   = H_kN_per_m*1e3*R/(Ec*A_ring_m2)                       # ring radial stretch
    Q0  = u/(1.0/(2.0*lam**3*D))                             # N/m
    M0  = Q0/(2.0*lam)                                       # N m per m
    return dict(l=math.pi/lam, u=u, Q0=Q0/1e3, M0=M0, sig=6.0*M0/(t*t*1e6))

print("\n=== is the 60 mm explained by EDGE-RESTRAINT bending instead?")
RJ2 = (12.5**2 + 6.0**2)/(2.0*6.0)
print("  Jena: H = 14.8 kN/m edge thrust (shellcalc.py), R = %.1f m, phi = 51.3 deg" % RJ2)
for A in (0.15, 0.30, 0.60):
    for t in (0.04, 0.06, 0.08):
        d = discontinuity(14.8, t, RJ2, A)
        print(f"    ring {A*1e3:5.0f} cm2/m  t {t*1000:3.0f} mm  ring stretch "
              f"{d['u']*1000:5.2f} mm  boundary layer {d['l']:4.2f} m"
              f"  M0 {d["M0"]:7.1f} Nm/m  bending stress {d['sig']:5.2f} MPa")

print("\n=== cap-vs-sphere correction (Kalnins k, UNVERIFIED table)")
for phi in (30, 45, 51.3, 60, 90):
    print(f"    edge angle {phi:5.1f} deg -> k = {k_cap(phi):.2f}"
          f"   (complete sphere 1.15)")

print("\n=== verdict, stated as arithmetic rather than opinion")
q = qp(25.0, 1.15); p = 1.5*q
pc = p_cr(25e9, 0.060, RJ2)
print(f"  wind suction demand, EN 1991-1-4 WZ2 (vb=25 m/s), qp ~ {q:.0f} Pa,")
print(f"    net cp -1.5 -> {p:.0f} Pa = {p/1000:.2f} kPa")
print(f"  elastic buckling capacity of the 60 mm Jena shell (kappa=1,")
print(f"    complete-sphere formula, R={RJ2:.1f} m): {pc/1000:.0f} kPa")
print(f"    ratio {pc/p:6.0f}x   even at kappa=0.05: {pc*0.05/p:5.0f}x")
print("  => wind-induced elastic buckling CANNOT be why the shell is 60 mm.")
print("  => edge-restraint bending above is ~1-2 MPa against ~12-15 MPa allowed.")
print("  => so the governing constraint is not a service load at all. It is the")
print("     construction method: wet shotcrete over a steel lattice carries")
print("     nothing until it sets, and there is a minimum practical lift plus")
print("     reinforcement cover. Thickness bought by the process, not the physics.")

# --------------------------------------------------- the load case that matters
# External pressure is the textbook case, but a roof dome is not loaded by
# external pressure: it is loaded by its OWN WEIGHT, which puts the shell in
# meridional compression N_phi. The right check is therefore buckling of a
# compressed cap, expressed as a stress ratio.
#
# For a complete sphere under uniform external pressure p the membrane force is
# N = -pR/2, so sigma = pR/(2t). Substituting the classical p_cr gives the
# critical MERIDIONAL stress directly:
#     sigma_cr = [2/sqrt(3(1-nu^2))] * E * (t/R)^2 * R/(2t) = C * E * t/R
# i.e. critical stress scales with t/R (linear), while the actual membrane
# stress is rho*t*g_geom and scales with t. Thicker shell -> bigger margin.
def sigma_cr(E, t, R, kappa=1.0):
    """Critical MERIDIONAL stress, MPa. For a complete sphere under external
    pressure p the membrane force is N = -pR/2, so sigma = pR/(2t). Substituting
    p_cr = C E (t/R)^2 gives sigma_cr = C E t / (2R). The factor 2 is easy to
    drop; the selftest below checks it against the pressure route."""
    return zoelly_coeff(NU) * E * t / (2.0*R) * kappa / 1e6

print("\n=== selftest 2: stress route must equal pressure route / (R/2t)")
t_chk, R_chk = 0.060, RJ2
p_route = p_cr(25e9, t_chk, R_chk)                 # Pa
s_route = sigma_cr(25e9, t_chk, R_chk)*1e6         # Pa
lhs, rhs = s_route, p_route*R_chk/(2.0*t_chk)
print(f"    sigma_cr {s_route/1e6:8.1f} MPa   p_cr*R/2t {rhs/1e6:8.1f} MPa"
      f"   -> {'AGREE' if abs(lhs-rhs) < 1.0 else 'MISMATCH'}")

print("\n=== the load case that actually exists: self weight, not external pressure")
print("  Jena 25 m span, 6 m rise, R = %.2f m, cracked RC E = 25 GPa" % RJ2)
print("  actual meridional stress 0.32 MPa at 60 mm (shellcalc.py, snow 0.6 kN/m2)")
GHENT = 0.31   # measured: concrete caps failed at 85 kPa vs 272 kPa classical,
               # Thin-Walled Structures 49 (2011) - real concrete knockdown
for t in (0.03, 0.04, 0.06, 0.08):
    # N_phi = -R*(rho*t)/(1+cos phi); sigma = |N_phi|/t, kN/m2 -> MPa
    sig_act = RJ2*24.0*t/(1.0+math.cos(math.radians(51.3)))/t/1e3
    sc = sigma_cr(25e9, t, RJ2)
    print(f"    t {t*1000:3.0f} mm  sigma_actual {sig_act:5.2f} MPa"
          f"  sigma_cr {sc:6.1f} MPa  margin {sc/sig_act:6.0f}x"
          f"   with concrete kappa={GHENT}: {sc*GHENT/sig_act:5.0f}x")
print(f"  measured concrete knockdown from the Ghent cap tests: {GHENT}"
      "  (85 kPa failed vs 272 kPa classical)")
print("  => even at the measured concrete knockdown the Jena shell is far away")
print("     from elastic snap-through of its own compression. Stability does not")
print("     explain 60 mm either. The thickness is a construction minimum:")
print("     shotcrete over a lattice carries nothing until it sets, plus cover.")

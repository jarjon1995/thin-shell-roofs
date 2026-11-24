#!/usr/bin/env python3
"""First-order membrane check for a spherical concrete shell roof.

Membrane theory (no bending): axisymmetric spherical cap, half-angle phi from
the crown, radius R. Self weight g = rho*t per unit SHELL surface area; snow s
per unit PLAN area. Derived here rather than quoted:

  vertical equilibrium of the cap above phi:
     N_phi = -R * ( g/(1+cos phi) + s/2 )
  radial equilibrium (R_phi = R_theta = R):
     N_theta = R * ( g*(1/(1+cos phi) - cos phi) + s*(1/2 - cos^2 phi) )
  horizontal thrust per metre of edge:
     H = |N_phi| * sin(phi)   ->  = R*(g + s/(1+cos phi)) * tan(phi/2) ... see code

Signs: compression negative (convention of the classical dome literature).
The famous limit: with snow = 0, N_theta changes sign at cos phi = 0.618,
phi = 51.83 deg. Below that angle the shell wants to open up and needs a
tension ring - membrane theory alone no longer describes the real structure.
"""
import math

RHO = 24.0          # kN/m3, reinforced concrete
FYD = 435_000.0     # kPa design stress B500 (500/1.15)
CO2_PER_M3 = (150.0, 320.0)   # kg CO2e per m3 RC: slag-blended .. CEM I

def cap(span, rise, t, snow=0.0, rho=RHO):
    a = span / 2.0
    R = (a*a + rise*rise) / (2.0*rise)
    phi = math.asin(min(1.0, a/R))
    c = math.cos(phi)
    g = rho * t
    Nphi  = -R * (g/(1.0+c) + snow/2.0)
    Nth   =  R * (g*(1.0/(1.0+c) - c) + snow*(0.5 - c*c))
    H     = -Nphi * math.sin(phi)          # kN per metre of edge, outward
    ring  = H * a                          # kN total tension in edge ring
    As    = ring/FYD*1e6              # mm2 steel in the edge ring (FYD in kPa = kN/m2)
    area  = 2.0*math.pi*R*rise             # shell surface area
    vol   = area * t
    return dict(span=span, rise=rise, t=t, R=R, phi=math.degrees(phi),
                g=g, Nphi=Nphi, Nth=Nth, H=H, ring=ring, As=As,
                vol=vol, sigma_c=-Nphi/t/1e3, sigma_crown=-(-R*(g/2.0))/t/1e3,
                hoop_tension=math.degrees(phi) > 51.83,
                co2=(vol*CO2_PER_M3[0]/1000.0, vol*CO2_PER_M3[1]/1000.0))

def slab(span, snow=0.0, t=None):
    """Equivalent SOLID flat slab over the same circular footprint.
    Only a fair comparison for spans a solid slab could actually span
    (deflection rule t = L/25 breaks down past ~12 m; beyond that a real
    building uses ribs, voids or a space frame, which this does not model).
    Callers must check slab['plausible']."""
    L = span
    t = t if t else L/25.0
    wu = 1.35*RHO*t + 1.5*snow
    M  = wu*L*L/8.0                       # kNm per metre width
    d  = t - 0.04
    As = M*1e6/(0.9*d*FYD)                # mm2/m  (M in kNm, FYD kPa)
    vol = math.pi*(L/2.0)**2 * t
    return dict(t=t, wu=wu, M=M, As=As, vol=vol, plausible=(t <= 0.50),
                co2=(vol*CO2_PER_M3[0]/1000.0, vol*CO2_PER_M3[1]/1000.0))

def show(name, s, sl, src, cap_valid=True):
    print(f"\n=== {name}   [{src}]")
    if not cap_valid:
        print("  WARNING: this roof is NOT an axisymmetric spherical cap, so the numbers")
        print("  below are INDICATIVE ONLY - the membrane formulas above assume a circular")
        print("  edge and a surface of revolution. Kresge is one-eighth of a sphere on three")
        print("  point supports; Hershey is a barrel vault stiffened by arch ribs at 39 ft.""")
    print(f"  span {s['span']:.1f} m  rise {s['rise']:.1f} m  t {s['t']*1000:.0f} mm"
          f"  R {s['R']:.1f} m  edge angle {s['phi']:.1f} deg"
          f"  span/t {s['span']/s['t']:.0f}")
    print(f"  self weight g {s['g']:.2f} kN/m2 of shell surface")
    print(f"  N_phi  edge {s['Nphi']:+7.1f} kN/m   (compression)")
    print(f"  N_th   edge {s['Nth']:+7.1f} kN/m   "
          f"{'TENSION -> needs a ring, membrane theory no longer enough' if s['hoop_tension'] else 'compression'}")
    print(f"  meridional stress at edge {s['sigma_c']:.2f} MPa (allow ~12-15 MPa working)")
    print(f"  outward thrust {s['H']:.1f} kN/m of edge -> ring tension {s['ring']:.0f} kN"
          f" -> {s['As']:.0f} mm2 steel ({math.sqrt(4*s['As']/math.pi):.0f} mm bar equiv)")
    print(f"  concrete {s['vol']:.1f} m3   embodied CO2 {s['co2'][0]:.0f}-{s['co2'][1]:.0f} t CO2e")
    if sl['plausible']:
        print(f"  solid flat slab same footprint: t {sl['t']*1000:.0f} mm, {sl['vol']:.1f} m3,"
              f" {sl['As']:.0f} mm2/m steel, CO2 {sl['co2'][0]:.1f}-{sl['co2'][1]:.1f} t"
              f"  -> shell {100*(1-s['vol']/sl['vol']):.0f}% less concrete")
    else:
        print(f"  solid flat slab NOT A FAIR COMPARISON here (would need t {sl['t']*1000:.0f} mm,"
              f" {sl['vol']:.0f} m3 - no such slab is built at this span)")
    print(f"  shell intensity: {s['vol']/(math.pi*s['span']**2/4):.4f} m3 concrete per m2 of roof"
          f" = {s['vol']*2400/(math.pi*s['span']**2/4):.0f} kg/m2")

cases = [
    ("Jena planetarium 1926 (Bauersfeld)", 25.0, 6.0, 0.06, 0.6,
     "sourced: 25 m span, 6 cm shell, opened 18 Jul 1926", True),
    ("First Christian Church Oklahoma City 'egg' 1956", 33.5, 8.0, 0.05, 0.6,
     "span ~110 ft sourced (NRHP); rise+t ASSUMED", True),
    ("Kresge Auditorium MIT 1954 (Saarinen / Ammann & Whitney)", 48.8, 15.0, 0.090, 1.2,
     "VERIFIED: 160 ft (48.8 m) span, 15 m rise, 9 cm shell, edge beams to 45 cm "
     "(digitalstructures.mit.edu Plunkett-Mueller; IASS18 Saarinen-Kresge)", False),
    ("Hershey Sports Arena 1936 (Tedesko, Roberts & Schaefer)", 67.7, 24.7, 0.089, 1.2,
     "VERIFIED: 222 ft (68 m) arch span, 81 ft (25 m) rise, 3.5 in (9 cm) shell, "
     "ribs at 39 ft (Saliklis & Billington, ASCE JSE 2004 table; hersheyarchives.org)", False),
]
print("Membrane check, spherical caps. Compression negative.")
for name, span, rise, t, snow, src, ok in cases:
    s = cap(span, rise, t, snow)
    sl = slab(span, snow)
    show(name, s, sl, src, ok)

print("\n=== thickness sweep: what the geometry actually demands")
print("Jena 25 m span, snow 0.6 kN/m2 - stress and steel vs shell thickness")
for t in (0.04, 0.05, 0.06, 0.08, 0.12):
    s = cap(25.0, 6.0, t, 0.6)
    print(f"  t {t*1000:4.0f} mm  sigma_edge {s['sigma_c']:5.2f} MPa"
          f"  ring steel {s['As']:6.0f} mm2  concrete {s['vol']:6.1f} m3"
          f"  CO2 {s['co2'][0]:5.0f}-{s['co2'][1]:5.0f} t")

print("\n=== the 51.83 degree cliff, with and without snow")
for snow in (0.0, 0.6, 1.2, 2.4):
    lo = hi = None
    for deg in range(20, 90):
        p = math.radians(deg)
        c = math.cos(p)
        nth = 1.0*(1.0/(1.0+c) - c) + snow*(0.5 - c*c)   # per unit g*R, g=1,R=1
        if nth > 0 and lo is None:
            lo = deg
    print(f"  snow {snow:4.1f} kN/m2 -> hoop turns tensile beyond ~{lo} deg edge angle")

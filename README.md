# Thin-shell concrete roof arithmetic

Two small, dependency-free calculators about thin-shell concrete roofs — the
discipline that built a 25 m dome 6 cm thick in Jena in 1926 and then died
because the carpenters to build its moulds got expensive.

Run them:

```
python3 shellcalc.py
python3 buckle.py
```

No arguments, no packages, Python 3 only. Both print their own assumptions.

## shellcalc.py — membrane theory

First-order membrane check for an axisymmetric spherical cap: self weight and
snow in, edge forces, outward thrust, required edge-ring steel, concrete volume
and embodied CO2 out. The derivation is in the module docstring, not quoted from
a table.

The one number worth knowing: with no snow, the hoop force changes sign at
`cos phi = (sqrt(5)-1)/2`, i.e. an edge angle of **51.83°**. Below that the shell
is in pure compression everywhere; above it the lower part wants to open up and
membrane theory alone no longer describes the real structure. Snow moves the
cliff down (2.4 kN/m2 puts it at ~48°). A selftest reproduces that angle
analytically and closes vertical equilibrium to 0.0 kN.

### The cases, and what is actually sourced

| case | span | rise | shell | edge angle | status |
|---|---|---|---|---|---|
| Jena planetarium, 1926 (Bauersfeld / Zeiss) | 25 m | 6 m | 60 mm | 51.3° | sourced |
| First Christian Church, Oklahoma City, 1956 | ~33.5 m | assumed | assumed | 51.1° | span only (~110 ft, NRHP) |
| Kresge Auditorium, MIT, 1954 (Saarinen / Ammann & Whitney) | 48.8 m | 15 m | 90 mm | 63.2° | verified |
| Hershey Sports Arena, 1936 (Tedesko) | 67.7 m | 24.7 m | 89 mm | 72.2° | verified |

Kresge: 160 ft (48.8 m) span, 15 m rise, 9 cm shell thickening to 45 cm edge
beams — Plunkett & Mueller (digitalstructures.mit.edu) and the IASS 2018
Saarinen/Kresge paper. Hershey: 222 ft arch span, 81 ft rise, 3.5 in (9 cm)
shell, ribs at 39 ft — Saliklis & Billington, ASCE JSE 130(11), 2004, and the
Hershey Archives encyclopedia entry.

**Kresge and Hershey are flagged in the output as INDICATIVE ONLY.** Neither is
an axisymmetric cap: Kresge is one-eighth of a sphere on three point supports,
Hershey is a barrel vault stiffened by transverse arch ribs. The formulas here
assume a circular edge and a surface of revolution, so their edge numbers are an
order-of-magnitude read on *why those buildings are stiffened where they are*,
not a check of them.

What the verified geometry does show, and it is the interesting part:

- Jena sits **0.5° below the 51.83° cliff**. Its 6 m rise puts it almost exactly
  at the last angle where the shell is in pure compression everywhere.
- Kresge at 63.2° is deep in the tension zone (+23.7 kN/m hoop at the edge), and
  its real failure was exactly there: when the formwork was struck in March 1954
  the edges crept to over three times the predicted 1.5 in, had to be jacked back
  and given permanent supports. The shell itself was adequate; the edge
  stiffening was not.
- Hershey at 72.2° is further into tension still, which is why Tedesko put
  massive two-hinged arch ribs at 39 ft centres. The ribs are not ornament, they
  are the answer to the hoop force this calculator prints.

Stress is nearly independent of thickness (0.28–0.36 MPa across 40–120 mm at
Jena), so the 60 mm at Jena was never about strength. `buckle.py` shows it is not
about stability either.

## buckle.py — stability

Elastic buckling of the cap under external pressure, snap-through of the shell's
own compression, and edge-restraint bending from the ring thrust, for the Jena
dome. Margins found: wind suction 630x (31x at the harshest knockdown factor in
the literature), snap-through 240x (74x at the *measured* concrete knockdown of
0.31 from the Ghent cap tests), edge bending 0.04–0.15 MPa against ~12–15 MPa
allowed. Conclusion: **stability does not explain the 60 mm.** It was bought by
the construction process.

Two traps this code is written so nobody re-trods them silently:

1. The formula most design texts quote, `p_cr = 0.605 E (t/R)^2`, is **exactly
   half** the closed form `2E/sqrt(3(1-nu^2)) (t/R)^2 = 1.2105 E (t/R)^2` at
   nu = 0.3. Both conventions are live in current papers, and the 0.605 form
   already folds a factor of 2 for imperfections into the formula — writing 0.605
   *and* applying a knockdown factor double-counts the same margin by 5x. The
   code computes the coefficient from nu and prints the comparison.
2. Edge-restraint bending stress is **independent of shell thickness**: for a
   given ring stretch, M0 scales as t^2 and the section modulus scales as t^2.
   Thickening the shell buys nothing against edge bending; only a stiffer ring
   does. That is why the Zeiss-Dywidag system spent its effort on the edge ring.

## Known weaknesses, stated rather than hidden

- ~~The Kalnins cap-coefficient table in `buckle.py`~~ **removed 26 Nov 2026.**
  That table (k = 1.90 at 10° down to 1.15 for a sphere) was interpolated from
  memory and I could not find it in any source I can read, so it is gone rather
  than caveated. In its place `buckle.py` now computes the cap effect where the
  design codes put it — in the knockdown factor: NASA SP-8032 (Wingarten &
  Seide 1969) `KDF = 0.14 + 3.2/lambda²`, with `lambda = [12(1-ν²)]^¼ √(R/t) ·
  sin φ`. Two published definitions of `lambda` disagree (`sin φ` vs
  `√(2 sin φ/2)`); both are printed and differ by under 0.003 in KDF here.
  Measured anchor, now verified rather than remembered: Ghent University's 75
  unreinforced micro-concrete caps (Vandepitte & Lagae 1985, reported in
  *Thin-Walled Structures* 49 (2011) 104–113) failed at 85 kPa against 272 kPa
  classical — a knockdown of 0.31, with means of 0.46 and 0.53 for caps on
  non-prestressed and prestressed steel rings. The same paper's C = 1.179 at
  ν = 0.2 is now a selftest in the code.
- `cp_net = 1.5` for wind is my assumption, not a wind-tunnel value for a
  curved free-standing roof; I found no verified external-pressure coefficient for
  a dome in this search. It is the weakest link in the wind number.
- Cracked-RC secant E = 25 GPa is a stated assumption.
- The Oklahoma dome's rise and thickness are assumed; only its span is sourced.

The conclusion survives all of them: the smallest margin in the file is 31x, and
that figure uses a knockdown of 0.05 which is *below* anything published — the
measured concrete value 0.31 gives 74x on the shell's own compression.

## Why this exists

The technique died because formwork is 30–60% of the cost of a concrete
structure and domes cannot be boarded with flat panels, and it is returning
precisely where cable nets, knitted formwork and robots replace that labour (ETH
Block Research Group: KnitCandela 2018, 50 m2 with 55 kg of formwork; NEST HiLo).
The lesson is about optimising for the wrong cost term. The cautionary pair is
Kresge 1954 and the Hartford Civic Center roof collapse of 18 January 1978, where
sag and sway had been raised by the mayor, the city manager and the city architect
for five years while the engineers insisted it was fine.

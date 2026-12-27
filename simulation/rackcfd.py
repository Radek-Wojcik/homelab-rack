#!/usr/bin/env python3
"""OpenFOAM case generator (buoyantBoussinesqSimpleFoam) from a layout made of boxes.

  python3 rackcfd.py <layout> <variant> <dir> case  [h_mm] [iterations] [cores]   # dictionaries + blockMeshDict
  python3 rackcfd.py <layout> <variant> <dir> fluid                               # after blockMesh
  python3 rackcfd.py <layout> <variant> <dir> zones                               # after subsetMesh
"""
import importlib
import json
import os
import sys

import numpy as np

RHO, CP, NU, BETA, TAMB = 1.18, 1006.0, 1.55e-5, 3.3e-3, 295.15
# computational domain [mm]: uniform core + stretched surroundings; z = -20 is the desk top (20 mm feet)
CORE = ((-10, 500), (-10, 420), (-20, 590))
MARGIN = ((300, 300), (300, 600), (0, 500))


def make_axes(h, core=CORE):
    result = []
    for (a, b), (before, after) in zip(core, MARGIN):
        inner = np.linspace(a, b, int(round((b - a) / h)) + 1)

        def tail(length):
            if not length:
                return np.array([])
            steps, k = [], h
            while sum(steps) < length:
                k *= 1.35
                steps.append(k)
            return np.cumsum(steps) * length / sum(steps)

        result.append(np.concatenate((a - tail(before)[::-1], inner, b + tail(after))))
    return result


class Mesh:
    def __init__(self, h, core=CORE):
        self.x = make_axes(h, core)
        self.n = tuple(len(a) - 1 for a in self.x)
        c = [(a[1:] + a[:-1]) / 2 for a in self.x]
        # blockMesh cell order: i runs fastest
        Z, Y, X = np.meshgrid(c[2], c[1], c[0], indexing="ij")
        self.c = (X.ravel(), Y.ravel(), Z.ravel())
        self.centers = c

    def in_box(self, b):
        m = np.ones(len(self.c[0]), bool)
        for i in range(3):
            m &= (self.c[i] >= b[2 * i]) & (self.c[i] < b[2 * i + 1])
        return m


def masks(u, s):
    """(fluid, {porous}, {heat}, {fans}) as masks on the full mesh."""
    fluid = np.ones(len(s.c[0]), bool)
    for op, b in u["ops"]:
        fluid[s.in_box(b)] = op == "void"
    fans = {}
    for w in u["fans"]:
        others = [i for i in range(3) if i != w["axis"]]
        r = np.hypot(s.c[others[0]] - w["center"][0], s.c[others[1]] - w["center"][1])
        m = s.in_box(w["b"]) & (r <= w["d"] / 2) & (r >= w["hub"] / 2)
        assert m.any(), "empty fan " + w["name"]
        fluid |= m
        fans[w["name"]] = m
    # porous zones are disjoint: the later one wins
    owner = np.full(len(fluid), -1)
    for k, (_, b, _, _) in enumerate(u["porous"]):
        owner[s.in_box(b) & fluid] = k
    porous = {}
    for k, (name, _, _, _) in enumerate(u["porous"]):
        m = owner == k
        for fan_mask in fans.values():
            m &= ~fan_mask
        if m.any():
            porous[name] = m
    heat = {}
    for name, b, q in u["heat"]:
        m = s.in_box(b) & fluid
        assert m.any(), "empty heat zone " + name
        heat[name] = (m, q)
    return fluid, porous, heat, fans


def header(cls, obj, loc=None):
    loc = '    location "%s";\n' % loc if loc else ""
    return "FoamFile\n{\n    version 2.0;\n    format ascii;\n    class %s;\n%s    object %s;\n}\n" % (cls, loc, obj)


def write_file(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="\n") as f:
        f.write(text)


def foam_dict(case, rel, text, cls="dictionary"):
    write_file(os.path.join(case, rel), header(cls, os.path.basename(rel)) + text)


def foam_list(ids):
    return "%d\n(\n%s\n)" % (len(ids), "\n".join(map(str, ids)))


def write_case(u, s, case, h, iterations, cores):
    nx, ny, nz = s.n
    v = [(0, 0, 0), (nx, 0, 0), (nx, ny, 0), (0, ny, 0), (0, 0, nz), (nx, 0, nz), (nx, ny, nz), (0, ny, nz)]
    foam_dict(case, "system/blockMeshDict", """
scale 1;
vertices (%s);
blocks (hex (0 1 2 3 4 5 6 7) (%d %d %d) simpleGrading (1 1 1));
boundary
(
    floor { type wall; faces ((0 3 2 1)); }
    open  { type patch; faces ((4 5 6 7) (0 4 7 3) (1 2 6 5) (0 1 5 4) (3 7 6 2)); }
    walls { type wall; faces (); }
);
""" % (" ".join("(%d %d %d)" % p for p in v), nx, ny, nz))

    points = {}
    fluid = masks(u, s)[0]
    for name, b in u["monitors"].items():
        m = s.in_box(b) & fluid
        assert m.any(), "empty monitor " + name
        mid = [(b[2 * i] + b[2 * i + 1]) / 2 for i in range(3)]
        d = sum((s.c[i] - mid[i]) ** 2 for i in range(3))
        d[~m] = np.inf
        j = int(np.argmin(d))
        points[name] = [s.c[i][j] / 1000 for i in range(3)]

    avg_start = max(iterations - 1000, iterations // 2)
    foam_dict(case, "system/controlDict", """
application buoyantBoussinesqSimpleFoam;
libs (rackFan);
startFrom latestTime; startTime 0; stopAt endTime; endTime %d; deltaT 1;
writeControl timeStep; writeInterval %d; purgeWrite 1;
writeFormat ascii; writePrecision 7; writeCompression off; timeFormat general; runTimeModifiable true;
functions
{
    averages
    {
        type fieldAverage; libs (fieldFunctionObjects); timeStart %d; writeControl writeTime;
        fields (U { mean on; prime2Mean off; base iteration; } T { mean on; prime2Mean off; base iteration; });
    }
    outletHeat
    {
        type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name open;
        operation weightedSum; weightField phi; fields (T); writeFields false;
        executeControl timeStep; executeInterval 10; writeControl timeStep; writeInterval 10;
    }
    outletMass
    {
        type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name open;
        operation sum; fields (phi); writeFields false;
        executeControl timeStep; executeInterval 10; writeControl timeStep; writeInterval 10;
    }
    probes
    {
        type probes; libs (sampling); fields (T);
        executeControl timeStep; executeInterval 10; writeControl timeStep; writeInterval 10;
        probeLocations (%s);
    }
}
""" % (iterations, iterations, avg_start, " ".join("(%g %g %g)" % tuple(p) for p in points.values())))

    foam_dict(case, "system/fvSchemes", """
ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; limited cellLimited Gauss linear 1; }
divSchemes
{
    default none;
    div(phi,U) bounded Gauss linearUpwind limited;
    div(phi,T) bounded Gauss linearUpwind limited;
    div(phi,k) bounded Gauss upwind;
    div(phi,epsilon) bounded Gauss upwind;
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear limited 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited 0.5; }
wallDist { method meshWave; }
""")
    foam_dict(case, "system/fvSolution", """
solvers
{
    p_rgh { solver GAMG; smoother DICGaussSeidel; tolerance 1e-8; relTol 0.02; }
    "(U|T|k|epsilon)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.1; }
}
SIMPLE { nNonOrthogonalCorrectors 0; pRefCell 0; pRefValue 0; }
relaxationFactors
{
    fields { p_rgh 0.3; }
    equations { U 0.5; T 0.8; "(k|epsilon)" 0.5; }
}
""")
    foam_dict(case, "system/decomposeParDict", "numberOfSubdomains %d;\nmethod scotch;\n" % cores)
    foam_dict(case, "constant/g", "dimensions [0 1 -2 0 0 0 0];\nvalue (0 0 -9.81);\n", "uniformDimensionedVectorField")
    foam_dict(case, "constant/transportProperties", """
transportModel Newtonian;
nu %g; beta %g; TRef %g; Pr 0.71; Prt 0.85; Cp0 %g;
""" % (NU, BETA, TAMB, CP))
    foam_dict(case, "constant/turbulenceProperties",
              "simulationType RAS;\nRAS { RASModel kEpsilon; turbulence on; printCoeffs off; }\n")


def write_fluid(u, s, case):
    """After blockMesh: real point coordinates and the 'fluid' cellSet."""
    p = os.path.join(case, "constant/polyMesh/points")
    t = open(p).read()
    start = t.index("\n(\n") + 3
    end = t.rindex("\n)")
    pts = np.array(t[start:end].replace("(", " ").replace(")", " ").split(), float).reshape(-1, 3)
    idx = np.rint(pts).astype(int)
    new = np.column_stack([s.x[i][idx[:, i]] / 1000 for i in range(3)])
    write_file(p, t[:start] + "\n".join("(%.7g %.7g %.7g)" % tuple(r) for r in new) + t[end:])
    fluid = masks(u, s)[0]
    write_file(os.path.join(case, "constant/polyMesh/sets/fluid"),
               header("cellSet", "fluid", "constant/polyMesh/sets") + foam_list(np.flatnonzero(fluid)) + "\n")


def field(case, name, dims, internal, floor, open_bc, walls, cls="volScalarField"):
    foam_dict(case, "0/" + name, """
dimensions %s;
internalField uniform %s;
boundaryField
{
    floor { %s }
    walls { %s }
    open  { %s }
}
""" % (dims, internal, floor, walls, open_bc), cls)


def write_zones(u, s, case):
    """After subsetMesh (cell order preserved): cellZones, cellSets, fvOptions, 0/ fields."""
    fluid, porous, heat, fans = masks(u, s)
    new_id = np.cumsum(fluid) - 1
    sets = os.path.join(case, "constant/polyMesh/sets")

    zones = []
    for name, m in porous.items():
        zones.append("%s\n{\n type cellZone;\n cellLabels List<label> %s;\n}" % (name, foam_list(new_id[m])))
    write_file(os.path.join(case, "constant/polyMesh/cellZones"),
               header("regIOobject", "cellZones", "constant/polyMesh") +
               "%d\n(\n%s\n)\n" % (len(zones), "\n".join(zones)))

    options = []
    for name, _, d, f in u["porous"]:
        if name not in porous:
            continue
        options.append("""
por_%s
{
    type explicitPorositySource;
    explicitPorositySourceCoeffs
    {
        selectionMode cellZone; cellZone %s;
        type DarcyForchheimer;
        d (%g %g %g); f (%g %g %g);
        coordinateSystem { origin (0 0 0); e1 (1 0 0); e2 (0 1 0); }
    }
}""" % ((name, name) + tuple(d) + tuple(f)))

    def cell_set(name, m):
        write_file(os.path.join(sets, name), header("cellSet", name, "constant/polyMesh/sets") + foam_list(new_id[m]) + "\n")

    for name, (m, q) in heat.items():
        cell_set("q_" + name, m)
        options.append("""
q_%s
{
    type scalarSemiImplicitSource;
    selectionMode cellSet; cellSet q_%s;
    volumeMode absolute;
    sources { T (%g 0); }
}""" % (name, name, q / (RHO * CP)))

    for w in u["fans"]:
        m = fans[w["name"]]
        cell_set("w_" + w["name"], m)
        a = w["axis"]
        i = np.unravel_index(np.flatnonzero(m), (s.n[2], s.n[1], s.n[0]))[2 - a]
        thickness = (s.x[a][i.max() + 1] - s.x[a][i.min()]) / 1000
        d = [0, 0, 0]
        d[a] = w["sign"]
        options.append("""
w_%s
{
    type rackFan;
    selectionMode cellSet; cellSet w_%s;
    dir (%g %g %g); qMax %g; dpMax %g; thick %g; rho %g;
}""" % ((w["name"], w["name"]) + tuple(d) + (w["q"], w["dp"], thickness, RHO)))
    foam_dict(case, "constant/fvOptions", "\n".join(options) + "\n")

    zg, t = "type zeroGradient;", TAMB
    field(case, "U", "[0 1 -1 0 0 0 0]", "(0 0 0)", "type noSlip;",
          "type pressureInletOutletVelocity; value uniform (0 0 0);", "type noSlip;", "volVectorField")
    field(case, "T", "[0 0 0 1 0 0 0]", t, zg,
          "type inletOutlet; inletValue uniform %g; value uniform %g;" % (t, t), zg)
    ff = "type fixedFluxPressure; rho rhok; value uniform 0;"
    field(case, "p_rgh", "[0 2 -2 0 0 0 0]", 0, ff, "type totalPressure; p0 uniform 0; value uniform 0;", ff)
    calc = "type calculated; value uniform 0;"
    field(case, "p", "[0 2 -2 0 0 0 0]", 0, calc, calc, calc)
    for name, dims, val, wall_function in (("k", "[0 2 -2 0 0 0 0]", 1e-3, "kqRWallFunction"),
                                           ("epsilon", "[0 2 -3 0 0 0 0]", 1e-3, "epsilonWallFunction")):
        w = "type %s; value uniform %g;" % (wall_function, val)
        field(case, name, dims, val, w, "type inletOutlet; inletValue uniform %g; value uniform %g;" % (val, val), w)
    w = "type nutkWallFunction; value uniform 0;"
    field(case, "nut", "[0 2 -1 0 0 0 0]", 0, w, calc, w)
    w = "type alphatJayatillekeWallFunction; Prt 0.85; value uniform 0;"
    field(case, "alphat", "[0 2 -1 0 0 0 0]", 0, w, calc, w)


def main():
    module, variant, case, stage = sys.argv[1:5]
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    mod = importlib.import_module(module)
    description, options = mod.VARIANTS[variant]
    u = mod.layout(options)
    if stage == "case":
        h = float(sys.argv[5]) if len(sys.argv) > 5 else 10.0
        iterations = int(sys.argv[6]) if len(sys.argv) > 6 else 3000
        cores = int(sys.argv[7]) if len(sys.argv) > 7 else 5
        os.makedirs(case, exist_ok=True)
        json.dump(dict(layout=module, variant=variant, description=description, h=h, iterations=iterations,
                       power=sum(q for _, _, q in u["heat"]), monitors=list(u["monitors"])),
                  open(os.path.join(case, "info.json"), "w"))
        write_case(u, Mesh(h, u.get("core", CORE)), case, h, iterations, cores)
    else:
        h = json.load(open(os.path.join(case, "info.json")))["h"]
        {"fluid": write_fluid, "zones": write_zones}[stage](u, Mesh(h, u.get("core", CORE)), case)


if __name__ == "__main__":
    main()

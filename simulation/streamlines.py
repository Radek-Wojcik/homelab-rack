"""3D picture: streamlines coloured by temperature + solids (headless ParaView).

  pvbatch --force-offscreen-rendering streamlines.py <case_dir> <file.png>
"""
import os
import sys

from paraview.simple import (ColorBy, CreateRenderView, ExtractSurface, GetColorTransferFunction, GetScalarBar,
                             OpenFOAMReader, SaveScreenshot, Show, StreamTracerWithCustomSource, Calculator,
                             MergeBlocks, CellDatatoPointData, ProgrammableSource, Render, Tube)

case_dir, out_file = sys.argv[1], sys.argv[2]
foam = os.path.join(case_dir, "case.foam")
open(foam, "a").close()

time = max((float(d) for d in os.listdir(case_dir) if d.isdigit()))

interior = OpenFOAMReader(FileName=foam)
interior.MeshRegions = ["internalMesh"]
interior.CellArrays = ["UMean", "TMean"]
interior.UpdatePipeline(time)
points = CellDatatoPointData(Input=MergeBlocks(Input=interior))
tc = Calculator(Input=points, ResultArrayName="T_C", Function="TMean-273.15")

walls = OpenFOAMReader(FileName=foam)
walls.MeshRegions = ["patch/walls"]
walls.CellArrays = []
walls.UpdatePipeline(time)

# streamline seeds: a grid of points inside the rack
seeds = ProgrammableSource()
seeds.OutputDataSetType = "vtkPolyData"
seeds.Script = """
import vtk
pts, cells = vtk.vtkPoints(), vtk.vtkCellArray()
for x in (0.06, 0.13, 0.20, 0.27, 0.34):
    for y in (0.05, 0.20, 0.30, 0.34, 0.46):
        for z in (0.06, 0.11, 0.18, 0.30, 0.44):
            i = pts.InsertNextPoint(x, y, z)
            cells.InsertNextCell(1)
            cells.InsertCellPoint(i)
out = self.GetPolyDataOutput()
out.SetPoints(pts)
out.SetVerts(cells)
"""
lines = StreamTracerWithCustomSource(Input=tc, SeedSource=seeds)
lines.Vectors = ["POINTS", "UMean"]
lines.MaximumStreamlineLength = 1.6
lines.IntegrationDirection = "BOTH"
tubes = Tube(Input=lines, Radius=0.0022)

view = CreateRenderView()
view.ViewSize = [1500, 1100]
view.UseColorPaletteForBackground = 0
view.Background = [1, 1, 1]

s = Show(ExtractSurface(Input=MergeBlocks(Input=walls)), view)
s.DiffuseColor = [0.6, 0.6, 0.6]
s.Opacity = 0.10
r = Show(tubes, view)
ColorBy(r, ("POINTS", "T_C"))
lut = GetColorTransferFunction("T_C")
lut.ApplyPreset("Turbo", True)
lut.RescaleTransferFunction(22.0, 60.0)
bar = GetScalarBar(lut, view)
bar.Title = "T [C]"
bar.ComponentTitle = ""
bar.TitleColor = [0, 0, 0]
bar.LabelColor = [0, 0, 0]
r.SetScalarBarVisibility(view, True)

# view from the rear right: radiator, GPU and outlet (camera set after the first render)
Render(view)
view.OrientationAxesVisibility = 1
view.CameraPosition = [1.25, 1.35, 0.80]
view.CameraFocalPoint = [0.22, 0.24, 0.25]
view.CameraViewUp = [0, 0, 1]
view.CameraViewAngle = 30
SaveScreenshot(out_file, view)
print("saved", out_file)

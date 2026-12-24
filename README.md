# Woodworking plans

| Project | Size (L x D x H) | Lumber | Sheets |
|---|---|---|---|
| [Garage workbench with miter saw station](workbench-miter-station/plan.pdf) | 144 x 24 x 36 in, 38 in deep at the saw | 16 2x4x8, two 1x2x6 pine, one 1x2x8 furring | 2 pine ply 23/32", 1 OSB 23/32", 1 OSB 7/16" |
| [Rolling scrap wood rack](scrap-lumber-rack/plan.pdf) | 48 x 23 3/4 x 47 7/16 in | 1 2x4x8 | 2 birch ply 3/4" |
| [Farmhouse nightstands in red oak, painted black, a pair](farmhouse-nightstands/plan.pdf) | 22 x 18 x 26 in each | eleven 3/4" red oak boards, 5 1/2" wide x 8 ft | one 2 x 2 ft ply 1/4" |
| [Tall farmhouse dresser in red oak, painted black, five drawers](farmhouse-dresser/plan.pdf) | 34 x 20 x 50 in | twelve 3/4" red oak boards, 5 1/2" wide x 8 ft | 4 x 4 ft ply 3/4", 4 x 8 ft birch ply 1/2", 4 x 8 ft ply 1/4" |
| [Farmhouse king bed in red oak, painted black, for a 76 x 80 in mattress](farmhouse-king-bed/plan.pdf) | 84 x 88 x 53 1/4 in | nineteen 3/4" red oak boards, 5 1/2" wide x 8 ft; 16 2x4x8 | 4 x 8 ft ply 1/2" |

Hardware is listed near the front of each plan. Buy a spare 2x4 or two, since the cut diagrams leave no room for a bad board.

**Strap each nightstand to a wall stud** before you use it. Step 13 of its plan shows how.

**Anchor the dresser to two wall studs** before you load it. A dresser can tip over and kill a child. Step 12 of its plan shows how.

**Measure your mattress** before you cut the bed. It fits a standard king, not a California king, and takes no box spring.

See the [garage shop layout](garage-shop-layout.pdf) for where the bench and rack go with one car parked. The bench is on the back wall.

## Measure these first

1. **Saw table height.** Set the saw on a flat floor and measure up to the top of its table. The plan guesses 3 1/2".
2. **Saw fence to wall.** Slide the saw fully back, measure from its rearmost point to its fence, and add 1". The plan guesses 16".
3. **Left wall to fridge.** The bench needs 12 ft 2 in.
4. **Breaker panel.** Note which wall it is on, and how far from the corner.
5. **Car length and garage depth.** The layout needs a car of 16 ft or less and 21 ft inside.

To redraw the bench for your saw, for example 4" and 15":

```
cd source
pip install -r requirements.txt
python bench.py 4 15
```

This needs Windows with Microsoft Edge, which prints the PDF.

## Files in each project folder

- `plan.pdf`: cut list, cut diagrams, dimensions and assembly steps. Prints on letter paper.
- `3d-viewer.html`: open in any browser, no internet needed. Rotate, explode, step through the build, click a part for its size.
- `.step`: for Fusion, FreeCAD, SolidWorks and most other CAD programs.
- `.dae`: for SketchUp desktop (File > Import). Every part is separate and named.
- `.excalidraw`: an editable sketch with the main dimensions. Open it at excalidraw.com. Changes there do not update the plan.
- `.stl`: one mesh, in inches. STL files carry no units, so choose inches when you import.

These plans follow the earlier 3D Builds designs. The replaced 8 ft bench, the first rack, the painted poplar nightstands and the wide six-drawer dresser are in [archive](archive/).

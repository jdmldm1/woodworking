# Woodworking plans

| Project | Size (L x D x H) | 2x4x8 | 3/4" plywood |
|---|---|---|---|
| [Workbench with miter saw station](workbench-miter-station/plan.pdf) | 96 x 30 x 36 in | 12 | 2 sheets |
| [Rolling scrap lumber rack](scrap-lumber-rack/plan.pdf) | 48 x 24 x 43 1/4 in | 2 | 2 sheets |
| **Buy for both** | | **14** | **4 sheets** |

Hardware for each project is listed on page 2 of its plan. Buy one or two spare 2x4s, since the cut diagrams leave no room for a bad board.

See the [garage shop layout](garage-shop-layout.pdf) for where both go with one car parked.

Also here: [painted poplar nightstands](farmhouse-nightstands-poplar/plan.pdf) and a [wide six-drawer farmhouse dresser](farmhouse-dresser-wide/plan.pdf), 60 x 20 x 34 in. `source/dresser_wide.py` in the main folder rebuilds the wide dresser.

## Files in each project folder

- `plan.pdf`: cut list, cut diagrams, dimensions and assembly steps. Prints on letter paper.
- `3d-viewer.html`: open in any browser, no internet needed. Rotate, explode, step through the build, click a part for its size.
- `.step`: for Fusion, FreeCAD, SolidWorks and most other CAD programs.
- `.dae`: for SketchUp desktop (File > Import). Every part is separate and named.
- `.stl`: one mesh, in inches. STL files carry no units, so choose inches when you import.

## Fit the bench to your saw

The bench is drawn for a miter saw whose table is 4" above its feet. A different height only moves the two cleats (J). To redraw everything for your saw, for example at 3 1/2":

```
cd source
pip install -r requirements.txt
python bench.py 3.5
```

The build needs Windows with Microsoft Edge, which prints the PDF.

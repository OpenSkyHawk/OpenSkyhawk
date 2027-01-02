# Control stick prototype sources

Snapshot of the 3D Builds design "A-4 stick and base, rough layout", version `1798838938-005a`, saved 2027-01-01.
**Read [the design page](../../docs/_source/control-stick-design.md) first.** Nothing here has been printed or
load tested.

| Path | What it is |
|---|---|
| `project/` | 3D Builds sources. `main.asm.txt` is the stick, `load_test.asm.txt` the load test piece, `bench.asm.txt` the grip shape print, `fallback.asm.txt` the metal plates |
| `parts.csv` | Every part with its count, generated from the sources |
| `dxf/` | Metal fallback plates, for price quotes only |

- Generated meshes are left out. 3D Builds makes them again from the sources.
- Parts marked `space only` in `parts.csv` reserve room for switches and boards. Don't print them.
- In `parts.csv`, `pieces` counts parts in the design. Nuts, washers and spacers are named in the bolt's `size_or_type`.
- Later changes to the design are not copied here automatically.
- The cockpit model pictures used for the grip are kept outside this repo. Don't add them.

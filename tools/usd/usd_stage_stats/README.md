# USD Stage Stats
 
A small Python script for **Houdini Solaris** that prints a quick summary of the USD stage on the selected LOP node: prim counts by type, point instancer statistics, and reference usage.
 
Useful as a fast sanity check on a scene before publishing, rendering, or sending it to the farm.
 
---
 
## What it reports
 
**Prims**
- Total number of prims on the stage
- Count per prim type (`Mesh`, `Xform`, `Material`, `PointInstancer`, ...)
**Point instancers**
- Number of `PointInstancer` prims
- Total number of instanced points (sum of all instancers)
- Top 10 instancers by point count, with their prim path
**References**
- Number of prims that have at least one authored reference
- Total number of reference arcs
- Number of unique referenced files
- Top 10 most referenced files, with how many times each is referenced
---
 
## Requirements
 
- Houdini with Solaris (LOPs). Developed for Houdini 21, should work on any version shipping the `pxr` USD Python bindings.
- No external dependency (`hou`, `pxr` and `collections` are all available in Houdini).
---
 
## Usage
 
The script is meant to be used as a **Houdini shelf tool**.
 
### Install
 
1. Right-click an empty area of a shelf tab and choose **New Tool...**.
2. Set a name (for example `usd_stage_stats`) and a label (for example `Stage Stats`), then click **Accept**.
3. In the **Script** tab, make sure the language is **Python** and paste the content of the script.
4. Click **Accept**.
### Run
 
1. Open a LOP network (for example `/stage`).
2. Select the LOP node whose stage you want to inspect.
3. Click the shelf button.
4. Read the report in the **Houdini console** (see below).
The report is written with `print()`, so it appears in the Houdini console or terminal window, not in a popup and not in the Python Shell panel. On Windows, open it from the Houdini menu (**Windows > Shell/Console**) or launch Houdini from a terminal.
 
The script reads the stage at the **current frame**, which matters for animated instancers.
 
If nothing is selected, or the selected node is not a LOP node or has no stage (for example because of a cook error), a warning popup appears and the script stops.
 
---
 
## Example output
 
```
Node: /stage/merge_final  (frame 1001)
Total prims: 18432
  Mesh: 9120
  Xform: 6204
  Scope: 1810
  Material: 920
  PointInstancer: 12
  ...
 
--- Point instancers ---
Point instancers: 12
Total instanced points: 254300
  120000  /world/env/trees_instancer
  54000  /world/env/rocks_instancer
  ...
 
--- References ---
Prims with references: 340
Total reference arcs: 352
Unique referenced files: 41
  48x  /assets/tree_a/tree_a.usd
  30x  /assets/rock_b/rock_b.usd
  ...
```
 
---
 
## How it works
 
1. Gets the first selected node, checks that it is a LOP node, and gets its composed stage with `node.stage()`. If not, it shows a warning popup and exits.
2. Traverses every prim with `stage.Traverse()` and counts them by type name.
3. For each `PointInstancer`, reads the `protoIndices` attribute at the current time. Its length is the number of instanced points.
4. For each prim with authored references (`HasAuthoredReferences()`), uses `Usd.PrimCompositionQuery.GetDirectReferences()` to list the reference arcs and counts the target layer identifiers.
---
 
## Limitations
 
- **A LOP node must be selected.** Otherwise a warning popup is shown and nothing is analyzed.
- **Only the first selected node** is analyzed.
- **Not meant for a Python Script LOP.** Inside that node the selection and `node.stage()` do not behave the same way (the stage is not available while the node is cooking). Use the shelf tool, or adapt the script with `hou.pwd().editableStage()`.
- **The report goes to the console only.**
- `stage.Traverse()` skips inactive, abstract and undefined prims, and does not go inside instance proxies (native USD instancing). Counts only cover what is actually traversed.
- **Instanced point count** is the length of `protoIndices`. It does not take `invisibleIds` or instancer masks into account, so it can be higher than the number of visible instances.
- **Internal references** (a reference to a prim in the same layer, with no file path) are counted under the identifier of the current layer, not under a real external file.
- The result depends on the **current frame** (instancers can change over time).
---
 
## Possible improvements
 
- Export the report to JSON or CSV
- Subtract `invisibleIds` from the instance counts
- Also report payloads, sublayers and textures maps
---
 
## Author
 
Arthur Cauchois, Pipeline TD
 

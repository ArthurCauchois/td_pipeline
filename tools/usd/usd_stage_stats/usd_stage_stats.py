import hou
from collections import Counter
from pxr import Usd, UsdGeom

selected = hou.selectedNodes()
if not selected:
    hou.ui.displayMessage("Select a LOP node first.", severity=hou.severityType.Warning)
    raise SystemExit

node = selected[0]
stage = node.stage() if isinstance(node, hou.LopNode) else None
if stage is None:
    hou.ui.displayMessage(
        f"No USD stage on {node.path()}.\nSelect a LOP node that cooks without errors.",
        severity=hou.severityType.Warning,
    )
    raise SystemExit

time = Usd.TimeCode(hou.frame())

type_count = Counter()
total = 0

ref_prims = 0
ref_arcs = 0
ref_files = Counter()

instancer_count = 0
instance_total = 0
instancer_points = {}

for prim in stage.Traverse():
    total += 1
    type_count[prim.GetTypeName()] += 1

    # Point instancer: count the points it scatters
    if prim.IsA(UsdGeom.PointInstancer):
        indices = UsdGeom.PointInstancer(prim).GetProtoIndicesAttr().Get(time)
        count = len(indices) if indices is not None else 0
        instancer_count += 1
        instance_total += count
        instancer_points[str(prim.GetPath())] = count

    # Does this prim have references authored on it?
    if prim.HasAuthoredReferences():
        ref_prims += 1

        # Ask USD for the actual list of reference arcs on this prim
        query = Usd.PrimCompositionQuery.GetDirectReferences(prim)
        for arc in query.GetCompositionArcs():
            ref_arcs += 1
            layer = arc.GetTargetLayer()
            ref_files[layer.identifier] += 1

print(f"Node: {node.path()}  (frame {hou.frame()})")
print(f"Total prims: {total}")
for type_name, count in type_count.most_common():
    print(f"  {type_name or '(untyped)'}: {count}")

print("\n--- Point instancers ---")
print(f"Point instancers: {instancer_count}")
print(f"Total instanced points: {instance_total}")
for path, count in sorted(instancer_points.items(), key=lambda x: x[1], reverse=True)[:10]:
    print(f"  {count}  {path}")

print("\n--- References ---")
print(f"Prims with references: {ref_prims}")
print(f"Total reference arcs: {ref_arcs}")
print(f"Unique referenced files: {len(ref_files)}")
for path, count in ref_files.most_common(10):
    print(f"  {count}x  {path}")
print("\n")
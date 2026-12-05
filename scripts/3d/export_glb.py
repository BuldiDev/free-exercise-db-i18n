# Export the white base body as GLB with soft per-vertex muscle weights.
# Usage: BASE_MODEL=... python3 -I scripts/3d/export_glb.py out.glb
import os, sys, json, bpy
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"zones.py")).read().replace('if __name__=="__main__":','if False:')
exec(src)
out=sys.argv[-1]
ob=load(); me=ob.data
lab=[zone(v.co) for v in me.vertices]
N=len(GROUPS)
W=[[1.0 if lab[i]==g else 0.0 for g in GROUPS] for i in range(len(lab))]
adj=[[] for _ in me.vertices]
for e in me.edges:
    p,q=e.vertices; adj[p].append(q); adj[q].append(p)
for _ in range(3):
    W=[[(W[i][k]+sum(W[j][k] for j in adj[i]))/(1+len(adj[i])) for k in range(N)] for i in range(len(W))]
for ca in list(me.color_attributes): me.color_attributes.remove(ca)
for uv in list(me.uv_layers): me.uv_layers.remove(uv)
for c in range(5):
    a=me.attributes.new(f"_MUSCLE{c}","FLOAT_COLOR","POINT")
    for i in range(len(W)):
        v=[W[i][k] if k<N else 0.0 for k in range(c*4,c*4+4)]
        a.data[i].color=tuple(v)
me.materials.clear()
m=bpy.data.materials.new("body"); m.use_nodes=True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.96,0.96,0.98,1)
m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=0.6
me.materials.append(m)
bpy.ops.object.select_all(action='DESELECT')
ob.select_set(True); bpy.data.objects['Armature'].select_set(True)
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',use_selection=True,export_attributes=True,export_apply=False)
json.dump({"groups":GROUPS,"attributes":[f"_MUSCLE{c}" for c in range(5)],"note":"weight of group k is channel k%4 of attribute k//4"},open(out.replace(".glb",".json"),"w"),indent=1)
print("DONE",len(W))

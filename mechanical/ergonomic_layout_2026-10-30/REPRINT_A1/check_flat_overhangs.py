"""Official DfAM facts plus local horizontal-ledge span candidates.

Rectangle widths are screening dimensions, not a measured bridge span or proof
of two-sided anchoring. Physical trial remains necessary for bridge quality.
"""
from pathlib import Path
import json,sys,subprocess
import numpy as np
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union
HERE=Path(__file__).resolve().parent
TOOL=Path('C:/Users/admin/.codex/plugins/cache/openai-curated-remote/text-to-cad/0.7.10/skills/dfam-check/scripts/dfam_tool.py')

def main():
    dest=HERE/'FLAT_BEDS/review/dfam';dest.mkdir(parents=True,exist_ok=True);rows=[]
    for p in json.loads((HERE/'manifest.json').read_text())['files']:
        target=dest/(p['id']+'.json')
        result=subprocess.run([sys.executable,str(TOOL),'measure',str(HERE/p['file']),'--angle-limit','45','--samples','2000'],capture_output=True,text=True)
        assert result.returncode==0,(p['id'],result.stderr,result.stdout[-500:])
        facts=json.loads(result.stdout);target.write_text(json.dumps(facts,indent=2)+'\n')
        m=trimesh.load_mesh(HERE/p['file'],process=True);groups={}
        for tri,n in zip(m.triangles,m.face_normals):
            if n[2]<-.999 and np.ptp(tri[:,2])<1e-5 and tri[0,2]>.015:
                groups.setdefault(round(float(tri[0,2]),3),[]).append(Polygon(tri[:,:2]))
        ledges=[]
        for z,polys in groups.items():
            union=unary_union(polys);pieces=list(union.geoms) if hasattr(union,'geoms') else [union]
            for poly in pieces:
                if poly.area<.05:continue
                q=np.asarray(poly.minimum_rotated_rectangle.exterior.coords);lengths=np.linalg.norm(np.diff(q,axis=0),axis=1)
                ledges.append({'z_mm':z,'area_mm2':poly.area,'short_rectangle_dimension_mm':float(lengths.min()),'bounds_xy_mm':list(poly.bounds)})
        rows.append({'id':p['id'],'file':p['file'],'dfam_facts_file':target.relative_to(HERE).as_posix(),'horizontal_downfacing_patches':ledges,'supported_trial':p['id'].startswith('P')})
        print(p['id'],'measured; horizontal ledges',len(ledges),flush=True)
    (dest.parent/'overhang-review.json').write_text(json.dumps({'parts':rows,'angle_limit_deg':45,'scope':'DfAM facts on exact marked STLs; rectangle dimensions screen local ledges only. Actual anchoring and unsupported bridge span are not proven by this metric. Sliced paths and first print need visual review.'},indent=2)+'\n')

if __name__=='__main__':main()

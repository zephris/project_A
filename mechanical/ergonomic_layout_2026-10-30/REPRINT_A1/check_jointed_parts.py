"""Mesh/native-report checks for all jointed panel pieces and fit coupons."""
from pathlib import Path
import json,hashlib
import numpy as np
import trimesh
from shapely.geometry import Polygon
HERE=Path(__file__).resolve().parent

def main():
    manifest=json.loads((HERE/'manifest.json').read_text());rows=[];failures=[]
    assert manifest['part_count']==26
    for p in manifest['files']:
        file=HERE/p['file'];assert hashlib.sha256(file.read_bytes()).hexdigest()==p['sha256']
        m=trimesh.load_mesh(file,process=True)
        size_error=float(np.abs(m.extents-np.array(p['size_mm'])).max())
        volume_error=abs(abs(m.volume)-p['native_volume_mm3'])/p['native_volume_mm3']
        r={'name':p['name'],'watertight':bool(m.is_watertight),'winding_consistent':bool(m.is_winding_consistent),
           'body_count':int(m.body_count),'size_error_mm':size_error,'volume_fraction_error':float(volume_error)}
        rows.append(r)
        if not (m.is_watertight and m.is_winding_consistent and m.body_count==1 and size_error<.02 and volume_error<.005):failures.append(r)
    joints=json.loads((HERE/'review/panel-joints.json').read_text());count=0
    for f in joints['families']:
        assert f['all_quarters_connected'] and f['maximum_pair_overlap_mm3']<1e-5 and f['outside_original_mm3']<1e-4
        for j in f['joints']:
            male=Polygon(j['male_profile_xy_mm']);female=Polygon(j['female_profile_xy_mm'])
            clearance=male.boundary.distance(female.boundary)
            assert female.contains(male) and clearance>=.1999,(j['id'],clearance)
            count+=1
    coupon=json.loads((HERE/'review/joint-coupon.json').read_text())
    for p in coupon['parts']:
        mesh=trimesh.load_mesh(HERE/p['file'],process=True)
        assert mesh.is_watertight and mesh.body_count==1,p['name']
    result={'files':rows,'count':len(rows),'failures':failures,'panel_families':len(joints['families']),
            'dovetail_pairs':count,'minimum_nominal_female_clearance_mm':.20,'coupon_pieces':len(coupon['parts'])}
    (HERE/'review/mesh-check.json').write_text(json.dumps(result,indent=2)+'\n')
    assert not failures,failures
    print(json.dumps({k:v for k,v in result.items() if k!='files'},indent=2))

if __name__=='__main__':main()

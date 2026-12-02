"""Three separate male/female PLA fit pairs for the panel dovetails."""
from pathlib import Path
import sys,json,hashlib
from cadgen import step,build123d as bd,srgb
from shapely.geometry import Polygon
from panel_joints import region,key_points,SEAM_GAP
from part_marks import mark
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from prepare_stack import export

@step(out='../STEP/joint_coupon.step')
def joint_coupon():
    from OCP.BRepTools import BRepTools
    folder=HERE/'coupons/STL';folder.mkdir(parents=True,exist_ok=True)
    pieces=[];items=[];report=[]
    profile=key_points('x',10,7)
    tongue=region(profile,0,2)
    for row,c in enumerate((.15,.20,.25)):
        male=bd.Pos((10-SEAM_GAP/2)/2,7,0)*bd.Box(10-SEAM_GAP/2,14,2,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
        male+=tongue
        female=bd.Pos((10+SEAM_GAP/2+20)/2,7,0)*bd.Box(10-SEAM_GAP/2,14,2,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
        expanded=list(Polygon(profile).buffer(c,join_style=2).exterior.coords)[:-1]
        female-=region(expanded,-1,4)
        overlap=(male&female).volume;assert overlap<1e-6
        for col,(role,raw) in enumerate((('male',male),('female',female))):
            b=raw.bounding_box();s=raw.moved(bd.Location((-b.min.X,-b.min.Y,-b.min.Z)))
            name=f'joint_{int(round(c*100)):02d}_{role}'
            s,mark_info=mark(s,('T' if role=='male' else 'F')+str(int(round(c*100))))
            s.label=name;s.color=srgb(('#5E9EC4','#69AC84','#D9AC65')[row])
            target=folder/f'{name}.stl';BRepTools.Clean_s(s.wrapped);bd.export_stl(s,str(target),tolerance=.01,angular_tolerance=.12)
            pieces.append(s.moved(bd.Location((col*18,row*20,0))))
            items.append({'name':name,'source':target.relative_to(HERE).as_posix(),'x':14+col*18,'y':14+row*20,'z':0})
            report.append({'name':name,'mark':mark_info,'female_clearance_per_face_mm':c,'file':target.relative_to(HERE).as_posix(),'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
    export(items,'coupons/joint_fit.3mf')
    (HERE/'review/joint-coupon.json').write_text(json.dumps({'parts':report,'default_clearance_mm':.20,'thickness_mm':2,'scope':'XY fit trial only; not joint strength or spacer-height qualification.'},indent=2)+'\n')
    return bd.Compound(children=pieces,label='joint_fit_clearances_015_020_025_mm_per_face')

if __name__=='__main__':joint_coupon()

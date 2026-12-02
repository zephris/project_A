"""Exact replacement mock geometry; separate parts, no changes to old print jobs."""
from pathlib import Path
import json,sys,math,hashlib
from cadgen import step,build123d as bd,srgb
HERE=Path(__file__).resolve().parents[1]
CASE=HERE.parent
sys.path.insert(0,str(CASE/'src'))
from common import *
from option_common import retainer_shape
from button_blank_common import installed_blank,invert_for_print
from panel_joints import split_quarters,DEPTH,NECK,HEAD,ROOT,CLEARANCE,SEAM_GAP,LAND,ROUNDING,ROOT_WIDTH
from part_marks import mark
# common exports its own HERE; this generator owns a separate print workspace.
HERE=Path(__file__).resolve().parents[1]

def quarters(s):
    b=s.bounding_box();cx=(b.min.X+b.max.X)/2;cy=(b.min.Y+b.max.Y)/2
    for n,(xa,xb,ya,yb) in enumerate(((b.min.X,cx,b.min.Y,cy),(cx,b.max.X,b.min.Y,cy),(b.min.X,cx,cy,b.max.Y),(cx,b.max.X,cy,b.max.Y)),1):
        tool=bd.Pos((xa+xb)/2,(ya+yb)/2,b.min.Z-1)*bd.Box(xb-xa,yb-ya,b.size.Z+2,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
        yield n,s&tool

def normalized(s):
    b=s.bounding_box();return s.moved(bd.Location((-b.min.X,-b.min.Y,-b.min.Z)))

def build():
    from OCP.BRepTools import BRepTools
    for folder in ('STL','STEP','review'):(HERE/folder).mkdir(exist_ok=True,parents=True)
    old=CASE.parent/'sandwich_17mm_2026-10-08'
    old_manifest=json.loads((old/'MOCK_ONLY/manifest.json').read_text())
    items=[];joint_reports=[]
    for family,factory in (
        ('top_acrylic_SURROGATE',lambda:acrylic_shape(True)),
        ('bottom_acrylic_SURROGATE',lambda:acrylic_shape(False)),
        ('switch_plate',lambda:solid(plate_profile(),PLATE_BOTTOM,PLATE_THICKNESS,'plate','#8899AA')),
        ('bottom_spacer',bottom_spacer_shape),('top_spacer',top_spacer_shape)):
        print('Building jointed family',family,flush=True)
        split,report=split_quarters(factory(),family);joint_reports.append(report)
        for n,part in split:items.append((f'{family}_QUARTER_{n}',part,'PLA dovetail-jointed replacement mock'))
    items.append(('option_retainer',retainer_shape(),'PLA replacement mock'))
    foam=solid(foam_profile(),FOAM_BOTTOM,FOAM_TOP-FOAM_BOTTOM,'foam','#888888')
    for n in (1,7):
        name=f'pad_1_{n}_INSTALLED_HEIGHT_GAUGE'
        previous=next(e for e in old_manifest['files'] if Path(e['file']).stem==name)
        lo,hi=previous['raw_bounds_mm'];cx=(lo[0]+hi[0])/2;cy=(lo[1]+hi[1])/2
        def distance(s):
            b=s.bounding_box();return math.hypot((b.min.X+b.max.X)/2-cx,(b.min.Y+b.max.Y)/2-cy)
        part=min(foam.solids(),key=distance);assert distance(part)<2
        items.append((name,part,'Rigid PLA foam-height gauge only'))
    for n in range(1,4):items.append((f'button_blank_PLA_trial_{n}',invert_for_print(installed_blank()),'PLA clip fit trial; not PETG fatigue qualification'))
    assert len(items)==26
    rows=[];catalog=[];x=y=rowh=0
    prefixes={'top_acrylic_SURROGATE':'T','bottom_acrylic_SURROGATE':'B','switch_plate':'S','bottom_spacer':'L','top_spacer':'U'}
    for name,raw,role in items:
        code=next((v+name.rsplit('_',1)[1] for k,v in prefixes.items() if name.startswith(k)),None)
        if code is None:code='R1' if name=='option_retainer' else ('G'+name.split('_')[2] if name.startswith('pad_') else 'P'+name.rsplit('_',1)[1])
        s=normalized(raw)
        # Print upper frames roof-first. This puts the USB-C roof on the bed.
        flipped=name.startswith('top_spacer')
        if flipped:s=normalized(bd.Rot(180,0,0)*s)
        s,mark_info=mark(s,code,bottom=name.startswith('button_blank'))
        b=s.bounding_box()
        assert s.is_valid and s.volume>0
        assert b.size.X<=220 and b.size.Y<=220
        s.label=name;s.color=srgb('#7195B5')
        target=HERE/'STL'/f'{name}.stl'
        # Booleans can retain obsolete triangulations on modified faces.
        # Always remesh the final B-rep, never reuse those cached triangles.
        BRepTools.Clean_s(s.wrapped)
        bd.export_stl(s,str(target),tolerance=.01,angular_tolerance=.12)
        rows.append({'name':name,'id':code,'mark':mark_info,'print_flip_x_deg':180 if flipped else 0,'file':f'STL/{name}.stl','size_mm':list(b.size),'solid_count':len(s.solids()),
                     'native_volume_mm3':s.volume,'raw_bounds_mm':[list(raw.bounding_box().min),list(raw.bounding_box().max)],
                     'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'purpose':role})
        if x+b.size.X>620:x=0;y+=rowh+10;rowh=0
        catalog.append(s.moved(bd.Location((x,y,0))));x+=b.size.X+10;rowh=max(rowh,b.size.Y)
    inputs=[CASE/'layout.json',CASE/'constraints.json',CASE/'button-blank-spec.json',CASE/'src/common.py',CASE/'src/option_common.py',CASE/'src/button_blank_common.py',Path(__file__),Path(__file__).with_name('part_marks.py'),Path(__file__).with_name('panel_joints.py')]
    result={'units':'mm','revision':'marked-flat-beds-2026-11-02','part_count':26,'PLA_replacement_and_gauge_parts':23,'PLA_blanking_plug_trials':3,
            'native_verified_reusable_parts':[],'files':rows,
            'source_sha256':{str(p.relative_to(CASE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
            'warning':'Unpowered mock. Rigid foam gauges are not damping foam. PLA plugs require a first fit trial. Earlier full PCB/assembly routing and tolerance limits remain.'}
    (HERE/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    (HERE/'review/panel-joints.json').write_text(json.dumps({'profile':'rounded triangular arrowhead with captured shoulders and flared root','depth_design_envelope_mm':DEPTH,'neck_design_mm':NECK,'head_design_envelope_mm':HEAD,'root_depth_mm':ROOT,'root_design_width_mm':ROOT_WIDTH,'rounding_operation_mm':ROUNDING,'female_clearance_per_face_mm':CLEARANCE,'straight_seam_gap_mm':SEAM_GAP,'minimum_probe_ligament_mm':LAND,'strength_scope':'Nominal wider root/neck than the previous design; no physical load or fatigue qualification.','families':joint_reports},indent=2)+'\n')
    return bd.Compound(children=catalog,label='replacement_parts_inventory_not_a_print_plate')

@step(out='../STEP/reprint_parts.step')
def reprint_parts():return build()

if __name__=='__main__':reprint_parts()

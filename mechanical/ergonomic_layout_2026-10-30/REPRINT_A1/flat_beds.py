"""Deterministic irregular-footprint A1 nesting, exact spacing checks, PLA-only inputs.

Heuristic search, not a proof of the global optimum. Hollow frame regions are
available for nesting; no parts overlap in XY or occupy elevated Z levels.
"""
from pathlib import Path
import sys,json,math,hashlib,random,zipfile,xml.etree.ElementTree as ET
import numpy as np
import trimesh
from scipy.signal import fftconvolve
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.affinity import rotate,translate
from shapely import contains_xy
from prepare_stack import mesh,tag
HERE=Path(__file__).resolve().parent
OUT=HERE/'FLAT_BEDS'
EDGE=6.;GAP=3.;GRID=1.;SIDE=244

def projection(path):
    m=trimesh.load_mesh(path,process=False);v=m.triangles[:,:,:2]
    cross=(v[:,1,0]-v[:,0,0])*(v[:,2,1]-v[:,0,1])-(v[:,1,1]-v[:,0,1])*(v[:,2,0]-v[:,0,0])
    p=unary_union([Polygon(t) for t in v[np.abs(cross)>1e-7]])
    assert p.is_valid
    return p.simplify(.015,preserve_topology=True).buffer(.02)

def variants(p):
    result=[]
    for deg in (0,90,180,270):
        r=rotate(p,deg,origin=(0,0));b=r.buffer(GAP/2+.02)
        x0,y0,x1,y1=b.bounds;w=math.ceil(x1-x0);h=math.ceil(y1-y0)
        b=translate(b,xoff=-x0,yoff=-y0)
        xx,yy=np.meshgrid(np.arange(w)+.5,np.arange(h)+.5)
        mask=contains_xy(b,xx,yy).astype(np.float32)
        result.append((deg,r,b,mask,x0,y0))
    return result

def pack(order,cache,phase=0):
    beds=[]
    for entry in order:
        selected=None
        for bi,bed in enumerate(beds+[None]):
            occ=np.zeros((SIDE,SIDE),dtype=np.float32) if bed is None else bed['occupied']
            best=None
            for ri in range(4):
                deg,p,b,mask,x0,y0=cache[entry['name']][(ri+phase)%4];h,w=mask.shape
                if h>SIDE or w>SIDE:continue
                collisions=fftconvolve(occ,mask[::-1,::-1],mode='valid')
                yy,xx=np.where(collisions<.25)
                if not len(xx):continue
                # Compact bottom-left preference; examine enough candidates to
                # reject raster aliases using exact buffered native footprints.
                oldw=0 if bed is None else bed['width'];oldh=0 if bed is None else bed['height']
                score=np.maximum(oldw,xx+w)*np.maximum(oldh,yy+h)+.01*yy+.00001*xx
                for ix in np.argsort(score)[:160]:
                    x,y=int(xx[ix]),int(yy[ix]);exact=translate(b,xoff=x,yoff=y)
                    if bed is not None and any(exact.intersection(q).area>1e-6 for q in bed['buffers']):continue
                    key=(score[ix],y,x,ri)
                    if best is None or key<best[0]:best=(key,deg,p,mask,x0,y0,x,y,exact)
                    break
            if best is None:continue
            if bed is None:
                bed={'occupied':occ,'parts':[],'buffers':[],'width':0,'height':0};beds.append(bed)
            _,deg,p,mask,x0,y0,x,y,exact=best;h,w=mask.shape
            bed['occupied'][y:y+h,x:x+w]+=mask
            bed['width']=max(bed['width'],x+w);bed['height']=max(bed['height'],y+h)
            bed['buffers'].append(exact)
            bed['parts'].append(dict(entry,rotation_deg=deg,x=EDGE+x-x0,y=EDGE+y-y0,z=0.))
            selected=bi;break
        assert selected is not None,entry['name']
    return beds

def export_bed(parts,target,title):
    root=ET.Element(tag('model'),unit='millimeter',attrib={'xml:lang':'en-US'})
    ET.SubElement(root,tag('metadata'),name='Title').text=title
    res=ET.SubElement(root,tag('resources'))
    for i,p in enumerate(parts,1):
        vs,ts=mesh(HERE/p['file']);v=np.array(vs);a=math.radians(p['rotation_deg'])
        v[:,:2]=v[:,:2]@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
        v+=np.array([p['x'],p['y'],p['z']]);p['bed_bounds_mm']=[v.min(0).tolist(),v.max(0).tolist()]
        obj=ET.SubElement(res,tag('object'),id=str(i),type='model',name=p['id']+'_'+p['name'])
        m=ET.SubElement(obj,tag('mesh'));ve=ET.SubElement(m,tag('vertices'));tr=ET.SubElement(m,tag('triangles'))
        for pt in v:ET.SubElement(ve,tag('vertex'),**{k:f'{pt[j]:.7f}' for j,k in enumerate('xyz')})
        for a,b,c in ts:ET.SubElement(tr,tag('triangle'),v1=str(a),v2=str(b),v3=str(c))
    obj=ET.SubElement(res,tag('object'),id='1000',type='model',name=title);cs=ET.SubElement(obj,tag('components'))
    for i in range(1,len(parts)+1):ET.SubElement(cs,tag('component'),objectid=str(i))
    build=ET.SubElement(root,tag('build'));ET.SubElement(build,tag('item'),objectid='1000')
    target.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',ET.tostring(root,encoding='utf-8',xml_declaration=True))

def presets():
    folder=OUT/'presets';folder.mkdir(parents=True,exist_ok=True)
    for name in ('printer.json','PLA.json','PETG_interface.json'):(folder/name).write_bytes((HERE/'presets'/name).read_bytes())
    proc=json.loads((HERE/'presets/process.json').read_text())
    proc.update(name='PHBox A1 flat PLA marked quarters 0.10mm',enable_support='0',enable_prime_tower='0',brim_type='no_brim',brim_width='0',support_filament='0',support_interface_filament='0',support_top_z_distance='0.2',support_bottom_z_distance='0.2',bridge_speed=['25'],print_sequence='by layer',flush_into_objects='0',flush_into_infill='0',flush_into_support='0')
    (folder/'flat.json').write_text(json.dumps(proc,indent=2)+'\n')
    # Retain the user's PETG-release preference for the supported plug bed.
    # Stock validated interface temperatures/flow and conservative flushing are
    # inherited from the prior job; the other beds have no second filament.
    proc=json.loads((HERE/'presets/process.json').read_text())
    proc.update(name='PHBox A1 PLA trial plugs PETG release 0.10mm',enable_support='1',enable_prime_tower='1',support_on_build_plate_only='0',support_filament='1',support_interface_filament='2',support_type='normal(auto)',support_style='snug',support_threshold_angle='35',brim_type='outer_only',brim_width='3',print_sequence='by layer')
    (folder/'plugs.json').write_text(json.dumps(proc,indent=2)+'\n')

def add_coupon_job(layout):
    parts=[]
    for i,p in enumerate(json.loads((HERE/'review/joint-coupon.json').read_text())['parts']):
        m=trimesh.load_mesh(HERE/p['file'],process=False)
        parts.append(dict(p,id=p['mark']['id'],size_mm=m.extents.tolist(),x=16.+(i%2)*20,y=16.+(i//2)*20,z=0.,rotation_deg=0))
    name='bed_00_coupon';export_bed(parts,OUT/'work'/name/'source.3mf','Marked triangular fit coupons')
    layout['jobs']=[{'name':name,'profile':'flat.json','support':False,'quarter_count':0,'optional':True,'parts':parts}]+[j for j in layout['jobs'] if j['name']!=name]
    return layout

def main():
    entries=json.loads((HERE/'manifest.json').read_text())['files']
    flat=[p for p in entries if not p['name'].startswith('button_blank')]
    plugs=[p for p in entries if p['name'].startswith('button_blank')]
    polys={p['name']:projection(HERE/p['file']) for p in flat}
    cache={name:variants(p) for name,p in polys.items()}
    ordered=sorted(flat,key=lambda p:polys[p['name']].area,reverse=True)
    rng=random.Random(20261102);best=None;trials=[]
    for trial in range(24):
        if trial<4:order=ordered
        elif trial<8:order=sorted(flat,key=lambda p:p['size_mm'][0]*p['size_mm'][1],reverse=True)
        elif trial<12:order=sorted(flat,key=lambda p:polys[p['name']].area/(p['size_mm'][0]*p['size_mm'][1]))
        else:order=sorted(flat,key=lambda p:polys[p['name']].area*rng.uniform(.4,1.8),reverse=True)
        beds=pack(order,cache,trial%4)
        # Prefer fewer beds, then concentrate quarters into the fuller beds.
        counts=sorted([sum('QUARTER' in p['name'] for p in b['parts']) for b in beds],reverse=True)
        score=(len(beds),tuple(-n for n in counts),sum(b['width']*b['height'] for b in beds))
        trials.append({'trial':trial,'beds':len(beds),'quarters_per_bed':counts})
        if best is None or score<best[0]:best=(score,beds,trial)
        print('Nesting',trial,'beds',len(beds),'quarters',counts,flush=True)
    _,beds,chosen=best;jobs=[]
    beds.sort(key=lambda b:sum('QUARTER' in p['name'] for p in b['parts']),reverse=True)
    for i,b in enumerate(beds,1):
        name=f'bed_{i:02d}_flat';parts=b['parts'];exact=[translate(rotate(polys[p['name']],p['rotation_deg'],origin=(0,0)),xoff=p['x'],yoff=p['y']) for p in parts]
        minimum=min((p.distance(q) for j,p in enumerate(exact) for q in exact[:j]),default=999)
        assert minimum>=GAP-1e-5,minimum
        for p in exact:assert min(p.bounds[:2])>=EDGE and max(p.bounds[2:])<=256-EDGE
        export_bed(parts,OUT/'work'/name/'source.3mf',name)
        jobs.append({'name':name,'profile':'flat.json','support':False,'quarter_count':sum('QUARTER' in p['name'] for p in parts),'minimum_projected_spacing_mm':minimum,'parts':parts})
    for i,p in enumerate(plugs):p.update(x=18.+i*34,y=18.,z=0.,rotation_deg=0)
    export_bed(plugs,OUT/'work/bed_plugs/source.3mf','P1 P2 P3 supported PLA trials')
    jobs.append({'name':'bed_plugs','profile':'plugs.json','support':True,'quarter_count':0,'parts':plugs})
    presets()
    layout=add_coupon_job({'printer':'Bambu Lab A1','nozzle_mm':.4,'edge_allowance_mm':EDGE,'required_path_margin_mm':5,'minimum_part_spacing_mm':GAP,'source_manifest_sha256':hashlib.sha256((HERE/'manifest.json').read_bytes()).hexdigest(),'search':'24 deterministic irregular-footprint greedy trials at 1 mm grid, exact buffered-polygon acceptance; heuristic, not globally optimal','selected_trial':chosen,'trials':trials,'jobs':jobs})
    (OUT/'layout.json').write_text(json.dumps(layout,indent=2)+'\n')
    print(json.dumps({'jobs':len(jobs),'flat_beds':len(beds),'parts':len(entries),'selected_trial':chosen}))

if __name__=='__main__':
    if '--coupon-only' in sys.argv:
        target=OUT/'layout.json';target.write_text(json.dumps(add_coupon_job(json.loads(target.read_text())),indent=2)+'\n')
    elif '--presets-only' in sys.argv:presets()
    else:main()

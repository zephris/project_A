"""Compare actual Bambu slices for the same jointed meshes and quality settings."""
from pathlib import Path
import json,hashlib,sys,zipfile,xml.etree.ElementTree as ET
import numpy as np
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parents[1]/'sandwich_17mm_2026-10-08/MOCK_ONLY/STACK_A1'))
from audit_bounds import audit
from verify_stack import saved_mesh_bounds

def hm(seconds):
    minutes=int(seconds/60+.5);return f'{minutes//60} h {minutes%60:02d} min'
def load(name):return json.loads((HERE/name).read_text(encoding='utf-8-sig'))
def filament(row,id):return sum(float(f['total_used_g']) for f in row['filaments'] if int(f['id'])==id)
def totals(rows):return {'seconds':sum(r['seconds'] for r in rows),'PLA_g':sum(filament(r,1) for r in rows),'PETG_g':sum(filament(r,2) for r in rows),'jobs':len(rows)}

def main():
    manifest=load('manifest.json');rows=load('review/individual-slices.json')
    assert len(rows)==26 and len({r['name'] for r in rows})==26
    assert {r['name'] for r in rows}=={r['name'] for r in manifest['files']}
    small=load('review/small-batch-slice.json');small=small[0] if isinstance(small,list) else small
    checks=[]
    sources={p['name']:p for p in manifest['files']}
    stack_parts=load('stack-manifest.json')['parts']
    for r in [*rows,small]:
        file=HERE/r['file'];a=audit(file,5);assert not a['failures'],(r['name'],a['failures'])
        with zipfile.ZipFile(file) as z:
            assert z.testzip() is None
            contents={n:z.read(n) for n in z.namelist()}
            cfg=json.loads(contents['Metadata/project_settings.config'])
            assert cfg['printer_model']=='Bambu Lab A1' and cfg['nozzle_diameter']==['0.4']
            assert cfg['layer_height']=='0.1' and cfg['initial_layer_print_height']=='0.1'
        native=ET.fromstring(contents['Metadata/model_settings.config']).findall('object/part')
        if r['name']=='small_parts':expected=[p for p in stack_parts if p['column']=='bed pocket']
        else:expected=[dict(sources[r['name']],x=14,y=14,z=0)]
        assert len(native)==len(expected),(r['name'],len(native),len(expected))
        actual=saved_mesh_bounds(contents);max_error=0
        for el,p in zip(native,expected):
            lo=np.array([p['x'],p['y'],p['z']]);hi=lo+np.array(p['size_mm'])
            error=float(np.abs(actual[el.get('id')]-np.array([lo,hi])).max());max_error=max(error,max_error)
            assert error<.02,(r['name'],p['name'],error)
        r['sha256']=hashlib.sha256(file.read_bytes()).hexdigest()
        checks.append({'name':r['name'],'sha256':r['sha256'],'native_size_placement_error_mm':max_error,'bounds_failures':[]})
    stack=load('review/material-breakdown.json')
    panel_rows=[r for r in rows if '_QUARTER_' in r['name']]
    options={'stacked':{'seconds':stack['estimated_hours']*3600,**stack['totals_g'],'jobs':1},'all_separate':totals(rows),'flat_panels_small_batch':totals([*panel_rows,small])}
    # Normalize the material field names for all options.
    options['stacked']['PLA_g']=options['stacked'].pop('PLA');options['stacked']['PETG_g']=options['stacked'].pop('PETG')
    result={'date':'2026-11-02','revision':manifest['revision'],'same_quality':'0.10 mm, 2 walls, 10% infill, PLA/PETG support as needed','options':options,'parts':rows,'small_parts_batch':small,'bounds_checks':checks,'limits':'Slicer estimates include reported purge/tower use. Manual bed clearing, cooling and attendance delays are additional. Coupon print excluded.'}
    (HERE/'INDIVIDUAL/estimates.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    labels=[('top_acrylic_SURROGATE','Top cover'),('bottom_acrylic_SURROGATE','Bottom cover'),('switch_plate','Switch plate'),('bottom_spacer','Lower spacer'),('top_spacer','Upper spacer')]
    md='# Flat printing versus the stacked job\n\nActual Bambu Studio estimates for the current **rounded triangular dovetail** revision. Same 0.10 mm layers, two walls and 10% infill. Models are PLA; PETG support is used where needed. These are separate flat jobs, not a full bed printed sequentially by object.\n\n'
    md+='| Plan | Jobs | Slicer time | PLA including waste | PETG including waste |\n|---|---:|---:|---:|---:|\n'
    for k,label in [('stacked','One vertical stack'),('all_separate','Every piece separately'),('flat_panels_small_batch','20 panel quarters separately + six small pieces together')]:
        t=options[k];md+=f"| {label} | {t['jobs']} | {hm(t['seconds'])} | {t['PLA_g']:.1f} g | {t['PETG_g']:.1f} g |\n"
    md+='\nThe 21-job plan avoids repeating the small parts’ material changes on three separate plug jobs. Each panel is printed flat on the bed. Add bed clearing/cooling/changeover time between jobs. Totals use unrounded seconds; displayed times are rounded to minutes. The fit coupon is excluded.\n\n'
    md+='## Panel quarters\n\n| Assembly | Q1 | Q2 | Q3 | Q4 | Assembly total |\n|---|---:|---:|---:|---:|---:|\n'
    for prefix,label in labels:
        group=[next(r for r in rows if r['name']==f'{prefix}_QUARTER_{i}') for i in range(1,5)]
        links=[f"[{hm(r['seconds'])}]({Path(r['file']).name})" for r in group]
        md+=f"| {label} | "+' | '.join(links)+f" | {hm(sum(r['seconds'] for r in group))} |\n"
    md+='\n## Small pieces\n\n| File | Time | PLA | PETG |\n|---|---:|---:|---:|\n'
    for r in [r for r in rows if '_QUARTER_' not in r['name']]+[small]:
        md+=f"| [{r['name']}.gcode.3mf]({Path(r['file']).name}) | {hm(r['seconds'])} | {filament(r,1):.1f} g | {filament(r,2):.1f} g |\n"
    md+='\n## Setup and assembly\n\nA1, 0.4 mm standard stainless nozzle, Textured PEI. Check filament mapping for each job; jobs that need no PETG may use PLA only. Every file was checked for generated travel/arc bounds with 5 mm minimum edge clearance. No printer was contacted.\n\nPrint all four matching quarters of each panel family. Lower the joints vertically on a flat jig; they register in XY and need temporary tape to hold Z. Old plain-edge quarters are not interchangeable. The [main guide](../PRINT_THIS.md) identifies what can be reused.\n'
    (HERE/'INDIVIDUAL/README.md').write_text(md,encoding='utf-8')
    print(json.dumps({'options':options,'validated_flat_jobs':len(checks)},indent=2))

if __name__=='__main__':main()

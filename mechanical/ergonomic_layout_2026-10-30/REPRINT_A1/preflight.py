"""Read-only reprint checks. Writes reports, never models or print archives."""
from pathlib import Path
import sys,json,hashlib,zipfile,xml.etree.ElementTree as ET
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
OLD=HERE.parents[1]/'sandwich_17mm_2026-10-08/MOCK_ONLY/STACK_A1'
sys.path.insert(0,str(OLD))
import numpy as np
from verify_stack import saved_mesh_bounds
from audit_bounds import audit

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    files=[HERE/'reprint_stack.gcode.3mf',HERE/'reprint_stack_project.3mf']
    before={p.name:sha(p) for p in files}
    parts=json.loads((HERE/'stack-manifest.json').read_text())['parts']
    assert len(parts)==26 and sum('button_blank' in p['name'] for p in parts)==3
    for p in parts:assert sha(HERE/p['source'])==p['sha256'],p['name']
    checked=json.loads((HERE/'review/verification.json').read_text())
    assert not checked['failures'] and checked['Gcode_sha256']==before[files[0].name]
    inspection=json.loads((HERE/'review/file-inspection.json').read_text())
    assert inspection['artifact']['sha256']==before[files[0].name]
    assert inspection['inspection']['model']=='a1'
    assert inspection['inspection']['nozzleDiameters']==[0.4]
    assert inspection['inspection']['materials']==['PLA','PETG']
    max_error=0
    for file in files:
        with zipfile.ZipFile(file) as z:
            assert z.testzip() is None
            contents={n:z.read(n) for n in z.namelist()}
        cfg=ET.fromstring(contents['Metadata/model_settings.config'])
        native=cfg.findall('object/part');assert len(native)==26
        bounds=saved_mesh_bounds(contents)
        for el,p in zip(native,parts):
            if file.name.endswith('_project.3mf'):
                assert el.find("metadata[@key='name']").get('value')==p['name']
            a=np.array([p['x'],p['y'],p['z']]);b=a+np.array(p['size_mm'])
            error=float(np.abs(bounds[el.get('id')]-np.array([a,b])).max())
            assert error<.02,(file.name,p['name'],error)
            max_error=max(max_error,error)
        settings=json.loads(contents['Metadata/project_settings.config'])
        for k,v in checked['verified_settings'].items():assert settings[k]==v,k
    bounds=audit(files[0],5)
    assert not bounds['failures'],bounds['failures']
    assert all(sha(p)==before[p.name] for p in files),'Print file changed during preflight'
    material=json.loads((HERE/'review/material-breakdown.json').read_text())
    report={'prepared_date':'2026-11-02','part_count':26,'source_hashes_match':True,
            'archives_unchanged':before,'maximum_native_placement_error_mm':max_error,
            'current_configuration':'A1 / 0.4 mm standard stainless / Textured PEI / PLA models / PETG interfaces',
            'full_arc_bounds_passed':True,'required_generated_path_edge_margin_mm':5,
            'printing_time_hours':material['estimated_hours'],'PLA_g':material['totals_g']['PLA'],'PETG_g':material['totals_g']['PETG'],
            'material_includes':'Models, support, release interfaces, tower and purge',
            'scope':'Wider-layout replacement fitment mock. File-only check; no printer contacted.','failures':[]}
    (HERE/'review/bounds-audit.json').write_text(json.dumps(bounds,indent=2)+'\n',encoding='utf-8')
    (HERE/'review/preflight.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()

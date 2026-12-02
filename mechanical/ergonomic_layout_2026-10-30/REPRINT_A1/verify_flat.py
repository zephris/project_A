"""Check saved Bambu jobs, exact mesh placement, source hashes and full arc envelopes."""
from pathlib import Path
import json,sys,hashlib,zipfile,xml.etree.ElementTree as ET
import numpy as np
HERE=Path(__file__).resolve().parent;OUT=HERE/'FLAT_BEDS'
OLD=HERE.parents[1]/'sandwich_17mm_2026-10-08/MOCK_ONLY/STACK_A1'
sys.path.insert(0,str(OLD))
from audit_bounds import audit
from verify_stack import saved_mesh_bounds,deposited_paths

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    layout=json.loads((OUT/'layout.json').read_text());rows=[]
    assert layout['source_manifest_sha256']==sha(HERE/'manifest.json')
    receipts={p['name']:p['result'] for p in json.loads((OUT/'slice-results.json').read_text(encoding='utf-8-sig'))}
    baseline=json.loads((OUT/'presets/printer.json').read_text())
    for job in layout['jobs']:
        file=OUT/(job['name']+'.gcode.3mf');before=sha(file)
        with zipfile.ZipFile(file) as z:
            assert z.testzip() is None
            contents={n:z.read(n) for n in z.namelist()}
        cfg=ET.fromstring(contents['Metadata/model_settings.config']);parts=cfg.findall('object/part')
        assert len(parts)==len(job['parts']),(job['name'],len(parts))
        actual=saved_mesh_bounds(contents);error=0
        for el,p in zip(parts,job['parts']):
            assert sha(HERE/p['file'])==p['sha256']
            err=float(np.abs(actual[el.get('id')]-np.array(p['bed_bounds_mm'])).max());error=max(error,err)
            assert err<.02,(job['name'],p['id'],err)
            el.find("metadata[@key='name']").set('value',p['id']+'_'+p['name'])
        s=json.loads(contents['Metadata/project_settings.config'])
        expected={'printer_model':'Bambu Lab A1','nozzle_diameter':['0.4'],'printable_area':['0x0','256x0','256x256','0x256'],'printable_height':'256','print_sequence':'by layer','layer_height':'0.1','initial_layer_print_height':'0.1','filament_type':['PLA'],'enable_prime_tower':'0','enable_support':'1' if job['support'] else '0'}
        if job['support']:expected.update(filament_type=['PLA','PETG'],enable_prime_tower='1',support_filament='1',support_interface_filament='2',support_top_z_distance='0',support_bottom_z_distance='0',support_interface_top_layers='2',support_interface_bottom_layers='2')
        for k,v in expected.items():assert s.get(k)==v,(job['name'],k,s.get(k),v)
        for k in ('machine_start_gcode','machine_end_gcode','change_filament_gcode','time_lapse_gcode','layer_change_gcode'):assert s[k]==baseline[k],k
        info=ET.fromstring(contents['Metadata/slice_info.config'])
        assert info.find("plate/metadata[@key='outside']").get('value')=='false'
        bounds=audit(file,5);assert not bounds['failures'],(job['name'],bounds['failures'])
        totals,layers,_=deposited_paths(file)
        bridge_chord=max((float(np.hypot(x1-x0,y1-y0)) for segs in layers.values() for feature,tool,x0,y0,x1,y1 in segs if feature=='Bridge'),default=0.)
        supports={mat:sum(v for (feature,tool),v in totals.items() if feature.startswith('Support') and tool==i)*density/1000 for i,(mat,density) in enumerate((('PLA',1.26),('PETG',1.27)))}
        tower={mat:sum(v for (feature,tool),v in totals.items() if feature=='Prime tower' and tool==i)*density/1000 for i,(mat,density) in enumerate((('PLA',1.26),('PETG',1.27)))}
        if not job['support']:assert sum(supports.values())<1e-6 and sum(tower.values())<1e-6,(job['name'],supports,tower)
        else:
            assert supports['PLA']>0 and supports['PETG']>0 and sum(tower.values())>0
            top_interface_heights=sorted(z for z,segs in layers.items() if 2.35<=z<=2.55 and any(f=='Support interface' and t==1 for f,t,*_ in segs))
            assert top_interface_heights==[2.4,2.5],top_interface_heights
            assert any(f=='Support transition' and t==0 for f,t,*_ in layers[2.3]),'Missing PLA between PETG contacts'
            for p in job['parts']:
                lo,hi=p['bed_bounds_mm']
                contact=sum(1 for height,segs in layers.items() if 2.15<=height<=2.55 for feature,tool,x0,y0,x1,y1 in segs if feature=='Support interface' and tool==1 and max(x0,x1)>=lo[0] and min(x0,x1)<=hi[0] and max(y0,y1)>=lo[1] and min(y0,y1)<=hi[1])
                assert contact>0,(p['id'],'no PETG interface below clips')
        receipt=receipts[job['name']]['sliced_plates'][0]
        if not job['support']:assert receipt['filament_change_times']==0
        by_mat={mat:next((f for f in receipt['filaments'] if f['id']==i+1),{'main_used_g':0.,'total_used_g':0.}) for i,mat in enumerate(('PLA','PETG'))}
        categories={mat:{'models_and_brim_g':f['main_used_g']-supports[mat],'support_g':supports[mat],'tower_g':tower[mat],'purge_g_inferred':f['total_used_g']-f['main_used_g']-tower[mat],'total_g':f['total_used_g']} for mat,f in by_mat.items()}
        for mat,c in categories.items():assert abs(sum(c[k] for k in ('models_and_brim_g','support_g','tower_g','purge_g_inferred'))-c['total_g'])<.001
        # Keep immutable toolpaths; editable project gets human-readable names.
        for plate in cfg.findall('plate'):
            for el in list(plate):
                if el.get('key')=='gcode_file':plate.remove(el)
        contents['Metadata/model_settings.config']=ET.tostring(cfg,encoding='utf-8',xml_declaration=True)
        relpath='Metadata/_rels/model_settings.config.rels'
        if relpath in contents:
            rel=ET.fromstring(contents[relpath])
            for el in list(rel):
                if '.gcode' in el.get('Target',''):rel.remove(el)
            contents[relpath]=ET.tostring(rel,encoding='utf-8',xml_declaration=True)
        with zipfile.ZipFile(OUT/(job['name']+'_project.3mf'),'w',zipfile.ZIP_DEFLATED) as z:
            for n,data in contents.items():
                if not n.endswith(('.gcode','.gcode.md5')) and n not in ('Metadata/slice_info.config','Metadata/filament_sequence.json'):z.writestr(n,data)
        preview=OUT/'review';preview.mkdir(exist_ok=True)
        for n in ('plate_1.png','top_1.png'):
            if 'Metadata/'+n in contents:(preview/(job['name']+'_'+n)).write_bytes(contents['Metadata/'+n])
        (preview/(job['name']+'_bounds.json')).write_text(json.dumps(bounds,indent=2)+'\n')
        assert sha(file)==before
        rows.append({'name':job['name'],'optional':job.get('optional',False),'ids':[p['id'] for p in job['parts']],'quarters':job['quarter_count'],'seconds':receipt['total_predication'],'PLA_total_g':by_mat['PLA']['total_used_g'],'PETG_total_g':by_mat['PETG']['total_used_g'],'material_breakdown':categories,'AMS_changes':receipt['filament_change_times'],'native_placement_max_error_mm':error,'longest_bridge_extrusion_chord_mm':bridge_chord,'sha256':before,'support_enabled':job['support'],'plug_interface_evidence':{'PLA_support_transition_z_mm':2.3,'top_PETG_contact_layer_z_mm':top_interface_heights,'layer_thickness_mm':.1,'interface_total_thickness_mm':.2} if job['support'] else None,'failures':[]})
    report={'jobs':rows,'total_seconds':sum(r['seconds'] for r in rows),'total_PLA_g':sum(r['PLA_total_g'] for r in rows),'total_PETG_g':sum(r['PETG_total_g'] for r in rows),'material_breakdown':{mat:{k:sum(r['material_breakdown'][mat][k] for r in rows) for k in ('models_and_brim_g','support_g','tower_g','purge_g_inferred','total_g')} for mat in ('PLA','PETG')},'AMS_changes':sum(r['AMS_changes'] for r in rows),'printer':'A1 / stock 0.4 mm stainless / Textured PEI','profile':'Bambu PLA, 0.10 mm layers, 2 walls, 10% infill; PETG-release interfaces only on supported plug bed','checks':'Unchanged stock A1 service templates; saved mesh bounds and source hashes; CRC; exact 256 mm machine limits; full XY arc and extrusion-width envelopes with 5 mm margin; no generated supports on flat beds; PETG interface paths below each plug clip. No printer contacted.','limits':'Physical bridge quality, adhesion, clip strength and printed fit require a trial; negative marking strokes are approximately 0.68 mm wide and 0.1 mm deep. Slicer purge is total minus main minus tower (inferred); printer calibration/startup extrusion may be additional.','failures':[]}
    (OUT/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()

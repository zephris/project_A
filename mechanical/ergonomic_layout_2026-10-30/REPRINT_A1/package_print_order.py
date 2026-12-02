"""Package byte-identical verified slices under filenames sorted in print order."""
from pathlib import Path
import hashlib,json,math,shutil,zipfile

HERE=Path(__file__).resolve().parent
SOURCE=HERE/'FLAT_BEDS'
DEST=HERE/'PRINT_IN_ORDER'
ORDER=[
    ('bed_00_coupon','01_joint_fit_coupons_OPTIONAL'),
    ('bed_plugs','02_trial_plugs_P1_P2_P3_PLA_PETG'),
    ('bed_01_flat','03_spacers_U1_U2_U3_U4_L3_S4_R1_G1_G7'),
    ('bed_02_flat','04_quarters_S3_L4_T3_S2'),
    ('bed_03_flat','05_quarters_S1_T4_B3'),
    ('bed_04_flat','06_quarters_L2_T2_B4'),
    ('bed_05_flat','07_quarters_L1_T1'),
    ('bed_06_flat','08_quarters_B1_B2'),
]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def duration(seconds):
    minutes=math.ceil(seconds/60)
    return f'{minutes//60} h {minutes%60:02d} min' if minutes>=60 else f'{minutes} min'

def main():
    report=json.loads((SOURCE/'verification.json').read_text())
    assert not report['failures']
    verified={p['name']:p for p in report['jobs']}
    inspections={p['name']:p for p in json.loads((SOURCE/'review/file-inspections.json').read_text())}
    DEST.mkdir(exist_ok=True);rows=[];table=[]
    for index,(original,renamed) in enumerate(ORDER,1):
        p=verified[original];source=SOURCE/(original+'.gcode.3mf');name=renamed+'.gcode.3mf';target=DEST/name
        digest=sha(source)
        assert digest==p['sha256']==inspections[original]['artifact']['sha256']
        with zipfile.ZipFile(source) as z:assert z.testzip() is None
        shutil.copyfile(source,target)
        assert sha(target)==digest
        rows.append({'order':index,'file':name,'original_file':source.relative_to(HERE).as_posix(),'sha256':digest,'part_ids':p['ids'],'optional':p['optional'],'seconds':p['seconds'],'PLA_g':p['PLA_total_g'],'PETG_g':p['PETG_total_g']})
        table.append(f"| {index:02d} | [{name}]({name}) | {', '.join(p['ids'])} | {duration(p['seconds'])} | {p['PLA_total_g']:.2f} | {p['PETG_total_g']:.2f} |")
    guide='''# Print in filename order — Bambu A1 mock kit

Open the numbered `.gcode.3mf` files in **Bambu Studio** and print one job at a time,
starting at 01. These are prepared slices for **A1 / 0.4 mm standard stainless nozzle /
Textured PEI / AMS Lite**. The outer filenames are numbered; embedded original bed
names may still appear in the app. The verified contents have not been altered.

1. Print **01** to test the triangular joints. It is optional if this exact fit has
   already been tested. Use the T20/F20 pair for the panels' 0.20 mm face clearance.
2. Print **02** for the three one-piece PLA plug trials. Map **PLA to model/support
   stands and PETG to release interfaces**. There are two 0.10 mm PETG contact layers,
   zero interface Z gaps and four AMS changes. Check fit and remove support carefully.
3. Print **03**, then inspect the upper spacer bridges before continuing.
4. Print **04–08** in order. These and 03 require PLA only and have no generated
   supports. Clear the bed and allow cooling between jobs.

Keep each multipart bed intact. Do not auto-arrange, scale or use sequential printing.
Confirm the actual machine/nozzle/materials and inspect the first layer when starting.

| Order | File to print | Part IDs | Estimated time* | PLA (g) | PETG (g) |
|---|---|---|---:|---:|---:|
'''+ '\n'.join(table)+f'''

*Individual estimates are rounded up to the next minute. Complete set including
coupons: about **18 h 29 min, 282.0 g PLA + 2.25 g PETG**, including the slicer's
support, tower and material-change purge estimates. Startup/calibration waste and
manual changeover time may be additional. Have approximately 325 g PLA and 15 g PETG
available. Only file 02 needs PETG; all model parts are PLA.

T = top cover, B = bottom cover, S = switch plate, U = upper spacer,
L = lower spacer, R1 = option retainer, G1/G7 = rigid foam-height gauges,
P1/P2/P3 = blanking plugs. Quarters 3/4 are at the USB/screen edge, 1/2 at the palm edge.
Replace all four quarters of each panel family together and reuse the unchanged mounts.

This is an unpowered fitment mock. Spacer bridge quality, thin details and plug fatigue
still require physical trials; the plastic heatsink and rigid gauges are mock substitutes.

The accompanying manifest maps each renamed file to its verified original and SHA-256.
No printer was contacted and no print was started. The full assembly guide remains
in the project at `REPRINT_A1/FLAT_BEDS/README.md`.
'''
    (DEST/'00_README_PRINT_ORDER.md').write_text(guide,encoding='utf-8')
    (DEST/'print-order-manifest.json').write_text(json.dumps({'prepared_date':'2026-11-02','operation':'Outer filenames only; byte-identical verified slices','files':rows},indent=2)+'\n')
    files=[DEST/r['file'] for r in rows]+[DEST/'00_README_PRINT_ORDER.md',DEST/'print-order-manifest.json']
    checksum=DEST/'checksums.sha256';checksum.write_text(''.join(f'{sha(p)}  {p.name}\n' for p in files));files.append(checksum)
    pending=HERE/'PHBox_A1_PRINT_IN_ORDER.pending.zip'
    with zipfile.ZipFile(pending,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files:z.write(p,p.name)
    with zipfile.ZipFile(pending) as z:
        assert z.testzip() is None
        for p in files:assert z.read(p.name)==p.read_bytes()
    target=HERE/'PHBox_A1_PRINT_IN_ORDER.zip';pending.replace(target)
    print(json.dumps({'package':str(target),'print_files':len(rows),'package_files':len(files),'MiB':round(target.stat().st_size/2**20,2),'sha256':sha(target)},indent=2))

if __name__=='__main__':main()

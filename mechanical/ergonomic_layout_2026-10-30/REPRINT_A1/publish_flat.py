"""Publish the current marked flat-bed mock set; never changes sliced archives."""
from pathlib import Path
import json,hashlib,zipfile,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Patch
from shapely.affinity import rotate,translate
from flat_beds import projection
HERE=Path(__file__).resolve().parent;OUT=HERE/'FLAT_BEDS'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def duration(seconds):
    minutes=round(seconds/60);return f'{minutes//60} h {minutes%60:02d} min'

def diagrams(layout):
    fig,axes=plt.subplots(2,4,figsize=(17,9),layout='constrained')
    for ax,job in zip(axes.flat,layout['jobs']):
        ax.set(xlim=(0,256),ylim=(0,256),aspect='equal',title=job['name']+(' — supports' if job['support'] else ' — no supports'))
        ax.add_patch(plt.Rectangle((6,6),244,244,fill=False,color='#aaa',linestyle='--',linewidth=.7))
        for i,p in enumerate(job['parts']):
            poly=translate(rotate(projection(HERE/p['file']),p['rotation_deg'],origin=(0,0)),xoff=p['x'],yoff=p['y'])
            pieces=list(poly.geoms) if hasattr(poly,'geoms') else [poly]
            for piece in pieces:
                ax.add_patch(Patch(list(piece.exterior.coords),facecolor=plt.cm.Set3(i%12),edgecolor='#334155',linewidth=.55))
                for hole in piece.interiors:ax.add_patch(Patch(list(hole.coords),facecolor='white',edgecolor='#64748b',linewidth=.3))
            pt=poly.representative_point()
            if p['id'] in ('G1','G7'):
                ax.annotate(p['id'],xy=(pt.x,pt.y),xytext=(230 if p['id']=='G1' else 195,35),ha='center',fontsize=8,fontweight='bold',arrowprops=dict(arrowstyle='-',color='#334155',linewidth=.6),bbox=dict(facecolor='white',edgecolor='none',alpha=.9,pad=.8))
            else:ax.text(pt.x,pt.y,p['id'],ha='center',va='center',fontsize=8,fontweight='bold',bbox=dict(facecolor='white',edgecolor='none',alpha=.85,pad=.8))
        ax.tick_params(labelsize=7)
    fig.suptitle('PHBox • A1 256 × 256 mm • individually named parts • no vertical stacking',fontsize=15)
    fig.savefig(OUT/'review/bed-layouts.png',dpi=150);plt.close(fig)
    fig,axes=plt.subplots(1,5,figsize=(15,4),layout='constrained')
    for ax,prefix,title in zip(axes,('T','B','S','U','L'),('Top cover','Bottom cover','Switch plate','Upper spacer','Lower spacer')):
        # CAD Y=-KiCad Y: the USB/screen edge is maximum Y. Quarters
        # 3/4 therefore go at the top of the installed view, 1/2 at the palm.
        for i,(x,y) in enumerate(((0,0),(1,0),(0,1),(1,1)),1):
            ax.add_patch(plt.Rectangle((x,y),.97,.97,facecolor='#dbeafe',edgecolor='#334155'))
            ax.text(x+.48,y+.48,f'{prefix}{i}',ha='center',va='center',fontsize=20)
        ax.set(xlim=(-.05,2.05),ylim=(-.1,2.5),aspect='equal',title=title);ax.axis('off');ax.text(1,2.18,'USB / screen edge',ha='center',fontsize=9)
    fig.suptitle('Installed view from above • use the same quadrant numbers in every family',fontsize=14)
    fig.savefig(OUT/'review/assembly-ids.png',dpi=150);plt.close(fig)

def main():
    layout=json.loads((OUT/'layout.json').read_text());verified=json.loads((OUT/'verification.json').read_text());manifest=json.loads((HERE/'manifest.json').read_text())
    assert not verified['failures']
    receipts={p['name']:p for p in json.loads((OUT/'review/file-inspections.json').read_text())}
    for row in verified['jobs']:
        assert row['sha256']==sha(OUT/(row['name']+'.gcode.3mf'))==receipts[row['name']]['artifact']['sha256']
        assert receipts[row['name']]['inspection']['materials']==(['PLA','PETG'] if row['support_enabled'] else ['PLA'])
    diagrams(layout)
    required=[r for r in verified['jobs'] if not r['optional']];seconds=sum(r['seconds'] for r in required);mass=sum(r['PLA_total_g'] for r in required);petg=sum(r['PETG_total_g'] for r in required)
    table=[]
    for row in verified['jobs']:
        n=row['name'];table.append(f"| {', '.join(row['ids'])} | [{n}.gcode.3mf]({n}.gcode.3mf) · [editable]({n}_project.3mf) | {duration(row['seconds'])} | {row['PLA_total_g']:.1f} | {row['PETG_total_g']:.2f} | {'PLA stands / PETG contact' if row['support_enabled'] else 'None'} |")
    material_table=[]
    for key,label in (('models_and_brim_g','Models and brim'),('support_g','Supports / release interfaces'),('tower_g','Prime tower'),('purge_g_inferred','Purge inferred from slicer totals'),('total_g','Total')):
        material_table.append(f"| {label} | {verified['material_breakdown']['PLA'][key]:.3f} | {verified['material_breakdown']['PETG'][key]:.3f} |")
    files_table=['| ID | Individual mesh |','|---|---|']+[f"| {p['id']} | [{Path(p['file']).name}](../{p['file']}) |" for p in manifest['files']]
    old=HERE.parents[1]/'sandwich_17mm_2026-10-08/MOCK_ONLY';old_m=json.loads((old/'manifest.json').read_text())
    skip=('top_acrylic_SURROGATE','bottom_acrylic_SURROGATE','top_spacer','bottom_spacer','switch_plate','option_retainer','PCB_SELECTED_ENVELOPES_SURROGATE')
    reused=[p for p in old_m['files'] if not Path(p['file']).stem.startswith(skip) and Path(p['file']).stem not in ('pad_1_1_INSTALLED_HEIGHT_GAUGE','pad_1_7_INSTALLED_HEIGHT_GAUGE')]
    reuse=['# Existing-item ID chart','', 'These are **bag/pen IDs for already printed reused pieces**, not additional print jobs. Apply the IDs by hand to avoid reprinting unchanged mounts. Tiny fasteners can stay in labelled bags. The older PCB envelope is excluded because its button locations precede this candidate.','', '| ID | Existing file |','|---|---|']
    for i,p in enumerate(reused,1):reuse.append(f"| X{i:02d} | [{Path(p['file']).name}](../../../sandwich_17mm_2026-10-08/MOCK_ONLY/{p['file']}) |")
    (OUT/'reuse-id-map.md').write_text('\n'.join(reuse)+'\n',encoding='utf-8')
    text=f'''# Marked flat-bed A1 replacement mock — 2 November 2026

**Current print set: six flat beds, plus one supported plug bed.** The 20 quarters,
option retainer and two rigid foam-height gauges print without generated supports.
The three **one-piece PLA plug trials keep their clip geometry, with PLA support
stands and thin PETG contact layers**.
There is no two-piece plug or bonding step. All 26 replacement pieces have engraved IDs.
Six separately marked joint coupons are optional and should be trialled first.

Use **Bambu Studio, A1, 0.4 mm standard stainless nozzle, Textured PEI and Bambu PLA**.
The files use 0.10 mm layers, two walls and 10% infill, by-layer printing, 220 °C nozzle
and 65 °C bed. Upper spacers are inverted so the USB-C roof starts on the bed.
Bridge speed is 25 mm/s. The flat beds have no brim; clean PEI and inspect adhesion.
The plug bed has a 3 mm brim, snug PLA support stands and **two 0.10 mm PETG contact
layers** between support and print. Both interface Z gaps are zero; PETG is a release
material, not an air gap. The inherited conservative PETG profile uses 245 °C and
8 mm³/s maximum flow. Keep the PLA/PETG assignments and map them to the loaded AMS
Lite slots. The other beds require PLA only. Remove supports carefully after cooling.

The nesting search tried 24 deterministic layouts using the projected body shapes,
including open frame regions. The selected six-bed layout carries **6 / 4 / 3 / 3 / 2 / 2
quarters**, with the small flat parts in spare space. This is the best result of that
search, not a proof that no denser arrangement exists. Parts have at least 3 mm projected
spacing, stock 256 mm machine limits and a checked 5 mm generated-path edge margin.
Keep each multipart bed intact: do not auto-arrange, scale or use sequential printing.
Each physical piece remains a separate named component in the editable projects.

![Actual bed footprints and IDs](review/bed-layouts.png)

## Print order and files

Print the coupon and plug trials first, then beds 01–06. Bed 01 exercises the upper
spacer pockets and roof details; check those bridges before continuing the full kit.
The plate numbers are separate jobs, not elevated layers in a single job.

| Parts | Sliced file / editable project | Estimate | PLA (g) | PETG (g) | Supports |
|---|---|---:|---:|---:|---|
{chr(10).join(table)}

**Required set: {duration(seconds)}, {mass:.1f} g PLA + {petg:.2f} g PETG.** With optional coupons:
**{duration(verified['total_seconds'])}, {verified['total_PLA_g']:.1f} g PLA + {verified['total_PETG_g']:.2f} g PETG**, across eight
jobs. Allow cooling, bed clearing and printer calibration time in addition. Keep at
least 325 g PLA and 15 g PETG available for the complete set and trial allowance.

Only the plug bed generates supports, a prime tower and material-change purge.
It has **{verified['AMS_changes']} AMS changes**; the quarter beds have none.
The breakdown includes the optional coupons. Purge is inferred as total minus main
minus tower; printer startup/purge-line and calibration extrusion may be additional.
These are file estimates, not measured consumption.

| Category | PLA (g) | PETG (g) |
|---|---:|---:|
{chr(10).join(material_table)}

## Part IDs and assembly

T1–T4 = top cover, B1–B4 = bottom cover, S1–S4 = switch plate,
U1–U4 = upper spacer, L1–L4 = lower spacer, R1 = option retainer,
G1/G7 = rigid replacement foam-height gauges, P1/P2/P3 = plug trials.
The IDs are 0.10 mm recesses with approximately 0.68 mm strokes, so they add no height.
Quarters 3/4 sit toward the USB/screen edge; quarters 1/2 sit toward the palm edge.
Use the [existing-item ID chart](reuse-id-map.md) to label the reused mounts by hand.

![Installed quadrant positions](review/assembly-ids.png)

1. Test **T20/F20** coupon fit first: T = tongue, F = female recess, 20 = 0.20 mm
   clearance per face. The 15/25 pairs offer tighter/looser references. These six
   coupons test XY fit only, not strength or tall spacer registration.
2. For each family, lower quarters 1, 2, 3, then 4 into their matching triangular
   notches on a flat jig. Temporarily tape the back. These joints register XY;
   they do not lock Z. Replace all four quarters of every family together.
3. Assemble bottom cover B, lower spacer L and foam/gauges, then the PCB or current
   unpowered board mock. G1/G7 are rigid height gauges; actual foam provides damping.
4. Reuse the unchanged heatsink mock, insulating mount parts, screen frame/mounts,
   case posts and washers. Fit the switch plate S and option retainer R1, then upper
   spacer U and top cover T. Return U pieces to their installed orientation; their
   printing orientation is upside-down. Match every quadrant as shown above.
5. Fit the three P plugs only in unused 24 mm main-button openings. Orient their
   clips as in the [plug fit guide](../../button-blanks.md), especially near SW16.
   Check for stem contact, free travel and easy removal using the side grooves.
   PLA is a first-fit trial; repeated clip flexing is not qualified.

{chr(10).join(files_table)}

## Checks and limits

All 26 source meshes and six coupons are watertight single bodies. Their sizes and
volumes match native geometry; the 31 dovetail pairs retain the 0.20 mm face clearance
and original outline. Engraving removes material only; functional model envelopes
are unchanged. Saved Bambu component bounds match the source placements within 0.02 mm.
CRC, source hashes, A1 machine/nozzle/material declarations, original machine service
templates and full arc/deposition envelopes were checked. Flat beds contain zero
support extrusion; each plug has support below its clip arms. See the
[verification](verification.json), [file inspections](review/file-inspections.json)
and [mesh checks](../review/mesh-check.json).

Support-free here describes the **trial slices**, not a physical bridge qualification.
Spacer capture-pocket roofs and the retainer nut pockets still bridge. The DfAM tool
flags down-facing surfaces; its [measured facts](review/dfam/) and
[local ledge screen](review/overhang-review.json) do not prove anchoring or bridge sag.
R1 has sampled p05 wall thickness 1.000 mm and U3 1.145 mm, below the skill's conservative
1.2 mm supported-wall default. Their existing clearances are retained for the fit trial;
these thin details are not mechanically qualified. Small chamfer/tip samples are also
thinner than broad walls. Inspect the first prints before loading or tightening them.
Long slicer bridge-extrusion chords can cross supported infill and are not unsupported
gap measurements. No physical fit, adhesion, fatigue or powered thermal test was run.

This is a PLA **fitment mock**, with a plastic heatsink and rigid foam substitutes.
Use the specified final materials for the functional assembly. The wider PCB candidate
still requires its separate electrical-routing/DRC work before fabrication.

The [marked-part STEP](../STEP/reprint_parts.step) and [coupon STEP](../STEP/joint_coupon.step)
are inspection inventories, not installed assemblies. Native snapshots were visually
reviewed. CAD Viewer startup did not complete; the saved STEP files can be opened in OCP.
The former vertical-stack and individual files are pre-marking historical alternatives;
their embedded meshes differ from this set. Use the files linked above for this revision.

Regenerate from the project root using the existing CAD Python environment:
`src/reprint_parts.py`, `src/joint_coupon.py`, `check_jointed_parts.py`, `flat_beds.py`,
`slice_flat.ps1`, `verify_flat.py`, `check_flat_overhangs.py`, then `publish_flat.py`.
The CAD environment and parent case sources remain required. No printer was contacted.
'''
    (OUT/'README.md').write_text(text,encoding='utf-8')
    (HERE/'README.md').write_text('# Current A1 mock reprints\n\nUse the **[marked flat-bed guide](FLAT_BEDS/README.md)**: six support-free quarter beds and one supported PLA plug bed. All 26 replacement pieces have engraved IDs. Optional fit coupons are supplied.\n\n[Download the current package](PHBox_A1_marked_flat.zip). The earlier vertical-stack and INDIVIDUAL files are historical pre-marking alternatives, not the current labelled meshes.\n',encoding='utf-8')
    (HERE/'PRINT_THIS.md').write_text('# Current replacement print files\n\nUse **[FLAT_BEDS/README.md](FLAT_BEDS/README.md)** for the print order, each filename/link, estimates, engraved IDs and assembly map.\n\n[Download PHBox_A1_marked_flat.zip](PHBox_A1_marked_flat.zip). Six flat beds contain the quarters and small rigid parts without generated supports. The three one-piece PLA plug trials use PLA support stands with two thin PETG contact layers on their separate bed.\n',encoding='utf-8')
    files=[HERE/'README.md',HERE/'PRINT_THIS.md',HERE/'manifest.json']
    files+=list((HERE/'STL').glob('*.stl'))+list((HERE/'STEP').glob('*.step'))+list((HERE/'coupons/STL').glob('*.stl'))
    files+=[HERE/'review'/n for n in ('mesh-check.json','panel-joints.json','joint-coupon.json','marked-parts-top.png','marked-parts-bottom.png','marked-coupons.png')]
    files+=[p for p in OUT.rglob('*') if p.is_file() and 'work' not in p.relative_to(OUT).parts and p.suffix not in ('.log',)]
    files+=list((HERE/'src').glob('*.py'))+[HERE/n for n in ('flat_beds.py','slice_flat.ps1','verify_flat.py','check_flat_overhangs.py','check_jointed_parts.py','publish_flat.py','prepare_stack.py')]
    files=sorted(set(files));checksum=OUT/'checksums.sha256';files=[p for p in files if p!=checksum]
    checksum.write_text(''.join(f'{sha(p)}  {p.relative_to(HERE).as_posix()}\n' for p in files));files.append(checksum)
    (HERE/'checksums.sha256').write_bytes(checksum.read_bytes())
    pending=HERE/'PHBox_A1_marked_flat.pending.zip'
    with zipfile.ZipFile(pending,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files:z.write(p,p.relative_to(HERE).as_posix())
    with zipfile.ZipFile(pending) as z:
        assert z.testzip() is None
        for p in files:assert z.read(p.relative_to(HERE).as_posix())==p.read_bytes()
    target=HERE/'PHBox_A1_marked_flat.zip';pending.replace(target)
    print(json.dumps({'package':str(target),'files':len(files),'bytes':target.stat().st_size,'required_seconds':seconds,'required_PLA_g':mass,'with_coupon_seconds':verified['total_seconds'],'with_coupon_PLA_g':verified['total_PLA_g']}))

if __name__=='__main__':main()

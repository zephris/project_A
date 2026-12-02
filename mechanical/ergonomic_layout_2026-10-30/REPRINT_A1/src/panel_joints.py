"""Through-thickness puzzle dovetails for printed mock panels only, in mm."""
from cadgen import build123d as bd
from shapely.geometry import Polygon

DEPTH=3.4
NECK=4.8
HEAD=6.6
ROOT=1.8
SHOULDER=.8
ROOT_WIDTH=6.6
ROUNDING=.20
CLEARANCE=.20  # female offset per face; test the separate fit coupon first
SEAM_GAP=.20
LAND=1.2
SPLIT_OFFSET_X=8.0
SPLIT_OFFSET_Y=12.0

def region(points,z,h):
    if not Polygon(points).exterior.is_ccw:points=list(reversed(points))
    return bd.Pos(0,0,z)*bd.extrude(bd.Polygon(*points,align=None),h)

def key_points(axis,seam,t):
    # Keys extend from the lower-numbered quadrant into its neighbour.
    # Triangular arrowhead, captured shoulders, and a flared load-spreading root.
    uv=[(-ROOT,-ROOT_WIDTH/2),(0,-NECK/2),(SHOULDER,-HEAD/2),
        (DEPTH,0),(SHOULDER,HEAD/2),(0,NECK/2),(-ROOT,ROOT_WIDTH/2)]
    # Round convex tips and re-entrant neck corners; no fragile needle point.
    poly=Polygon(uv).buffer(-ROUNDING,quad_segs=4).buffer(ROUNDING,quad_segs=4)
    poly=poly.buffer(ROUNDING,quad_segs=4).buffer(-ROUNDING,quad_segs=4)
    assert poly.is_valid and poly.area>0
    uv=list(poly.exterior.coords)[:-1]
    return [(seam+u,t+v) if axis=='x' else (t+v,seam+u) for u,v in uv]

def split_quarters(body,family):
    b=body.bounding_box();cx=(b.min.X+b.max.X)/2+SPLIT_OFFSET_X;cy=(b.min.Y+b.max.Y)/2+SPLIT_OFFSET_Y
    gap=SEAM_GAP/2
    areas=[(b.min.X,cx-gap,b.min.Y,cy-gap),(cx+gap,b.max.X,b.min.Y,cy-gap),
           (b.min.X,cx-gap,cy+gap,b.max.Y),(cx+gap,b.max.X,cy+gap,b.max.Y)]
    parts=[]
    for xa,xb,ya,yb in areas:
        box=bd.Pos((xa+xb)/2,(ya+yb)/2,b.min.Z-1)*bd.Box(xb-xa,yb-ya,b.size.Z+2,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
        parts.append(body&box)
    joints=[];seams=[]
    # Each seam is considered separately so no tongue crosses the central cross.
    for axis,seam,lo,hi,a,c in [('x',cx,b.min.Y,cy,0,1),('x',cx,cy,b.max.Y,2,3),
                               ('y',cy,b.min.X,cx,0,2),('y',cy,cx,b.max.X,1,3)]:
        span=hi-lo;probe_n=DEPTH+LAND;probe_t=HEAD/2+LAND
        candidates=[lo+span*f for f in (.23,.77,.4,.6,.08,.92)]
        candidates += [lo+probe_t+d for d in (.25,.75,1.25)]
        candidates += [hi-probe_t-d for d in (.25,.75,1.25)]
        candidates += [lo+probe_t+.25+i*2.5 for i in range(int(span/2.5))]
        selected=[]
        for t in candidates:
            if len(selected)==2:break
            if t-probe_t<lo+.2 or t+probe_t>hi-.2 or any(abs(t-v)<18 for v in selected):continue
            x,y=(seam,t) if axis=='x' else (t,seam)
            wx,wy=(2*probe_n,2*probe_t) if axis=='x' else (2*probe_t,2*probe_n)
            # Keep keys out of the port roofs/collars and their surrounding wall.
            if not (x+wx/2<140 or x-wx/2>218 or y+wy/2<-56 or y-wy/2>-23):continue
            h=min(1.0,b.size.Z*.7)
            probe=bd.Pos(x,y,b.min.Z+.05)*bd.Box(wx,wy,h,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
            expected=wx*wy*h
            if abs((body&probe).volume-expected)>expected*1e-5:continue
            points=key_points(axis,seam,t)
            male=region(points,b.min.Z-1,b.size.Z+2)&body
            expanded=list(Polygon(points).buffer(CLEARANCE,join_style=2).exterior.coords)[:-1]
            female=region(expanded,b.min.Z-1,b.size.Z+2)
            parts[a]=parts[a]+male;parts[c]=parts[c]-female
            selected.append(t)
            joints.append({'id':f'{family}_Q{a+1}_Q{c+1}_{len(selected)}','axis':axis,
                           'male_quarter':a+1,'female_quarter':c+1,'centre_xy_mm':[x,y],
                           'male_profile_xy_mm':points,'female_profile_xy_mm':expanded})
        seams.append({'quarters':[a+1,c+1],'joint_count':len(selected)})
    connected={1}
    for _ in range(4):
        for j in joints:
            if j['male_quarter'] in connected or j['female_quarter'] in connected:
                connected.update((j['male_quarter'],j['female_quarter']))
    assert connected=={1,2,3,4},(family,'Joint graph disconnected',seams)
    for i,p in enumerate(parts):
        assert p.is_valid and len(p.solids())==1,(family,i+1,'Invalid/disconnected quarter',len(p.solids()))
    overlaps=[]
    for i in range(4):
        for j in range(i):
            overlap=(parts[i]&parts[j]).volume
            assert overlap<1e-5,(family,i,j,overlap)
            overlaps.append(overlap)
    # Every tongue is clipped from original material: holes and outer outline stay put.
    outside=sum((p-body).volume for p in parts)
    assert outside<1e-4,(family,'Added material outside original panel',outside)
    report={'family':family,'split_origin_xy_mm':[cx,cy],'joint_count':len(joints),'seams':seams,'joints':joints,
            'all_quarters_connected':True,'part_solid_counts':[len(p.solids()) for p in parts],
            'maximum_pair_overlap_mm3':max(overlaps),'outside_original_mm3':outside,
            'original_volume_mm3':body.volume,'removed_fit_clearance_volume_mm3':body.volume-sum(p.volume for p in parts)}
    return list(enumerate(parts,1)),report

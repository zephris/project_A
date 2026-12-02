"""Shallow block-letter IDs; remove material without altering mating envelopes."""
from cadgen import build123d as bd

FONT={
 'T':['111','010','010','010','010'], 'B':['110','101','110','101','110'],
 'S':['111','100','111','001','111'], 'U':['101','101','101','101','111'],
 'L':['100','100','100','100','111'], 'R':['110','101','110','101','101'],
 'G':['111','100','101','101','111'], 'P':['110','101','110','100','100'],
 'M':['101','111','111','101','101'], 'F':['111','100','110','100','100'],
 '0':['111','101','101','101','111'], '1':['010','110','010','010','111'],
 '2':['111','001','111','100','111'], '3':['111','001','111','001','111'],
 '4':['101','101','111','001','001'], '5':['111','100','111','001','111'],
 '6':['111','100','111','101','111'], '7':['111','001','010','010','010']}
DEPTH=.10

def mark(body,code,bottom=False):
    """Find a solid horizontal patch, engrave ID .1 mm deep, return location."""
    pixel=.6;w=(len(code)*4-1)*pixel;h=5*pixel;land=.25
    faces=[]
    for f in body.faces():
        try:
            normal=f.normal_at()
            if normal.Z*(-1 if bottom else 1)>.999:faces.append(f)
        except Exception:pass
    for f in sorted(faces,key=lambda f:f.area,reverse=True):
        b=f.bounding_box();z=(b.min.Z+b.max.Z)/2
        for angle in (0,90):
            a,c=(w,h) if angle==0 else (h,w)
            if b.size.X<a+2*land or b.size.Y<c+2*land:continue
            xs=[(b.min.X+b.max.X)/2,b.min.X+a/2+land,b.max.X-a/2-land]
            ys=[(b.min.Y+b.max.Y)/2,b.min.Y+c/2+land,b.max.Y-c/2-land]
            xs += [b.min.X+b.size.X*q for q in (.25,.75)]
            ys += [b.min.Y+b.size.Y*q for q in (.25,.75)]
            for y in ys:
                for x in xs:
                    zlo=z if bottom else z-DEPTH
                    probe=bd.Pos(x,y,zlo)*bd.Box(a+2*land,c+2*land,DEPTH,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
                    intersection=body&probe
                    if intersection is None or abs(intersection.volume-probe.volume)>1e-5:continue
                    # Rectangles join into a single planar sketch before extrusion.
                    sketch=None
                    for i,ch in enumerate(code):
                        for row,line in enumerate(FONT[ch]):
                            for col,on in enumerate(line):
                                if on!='1':continue
                                # Overlap adjacent/diagonal cells instead of
                                # creating point-only contacts in the cutter.
                                r=bd.Pos((i*4+col+.5)*pixel-w/2,(4-row+.5)*pixel-h/2)*bd.Rectangle(pixel+.08,pixel+.08)
                                sketch=r if sketch is None else sketch+r
                    # Reading direction is reversed in Y on the opposite face.
                    if bottom:sketch=bd.Rot(180,0,0)*sketch
                    tool=bd.Pos(x,y,zlo-.001)*bd.Rot(0,0,angle)*bd.extrude(sketch,amount=DEPTH+.002,dir=(0,0,1))
                    out=body-tool
                    assert out.is_valid and len(out.solids())==1,(code,'mark splits body')
                    assert body.volume-out.volume>.1,(code,'mark removed no material')
                    return out,{'id':code,'depth_mm':DEPTH,'pixel_mm':pixel,'xy_mm':[x,y],'z_mm':z,'rotation_deg':angle,'face':'bottom' if bottom else 'top'}
    raise ValueError('No safe label patch for '+code)

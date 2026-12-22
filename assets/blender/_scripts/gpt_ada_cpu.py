"""GPT-Ada の回の絵（Blender / Cycles）。使い方: python scenes.py 場面番号 出力先 [still|anim]
背景は透明。1000x668。anim は 15fps で組み上がる動き。"""
import bpy, math, sys, os
from mathutils import Vector
FPS=15; NF=36
FONT="/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
CY=(.10,.46,.70); MG=(.72,.20,.36); YE=(.88,.54,.14); GR=(.12,.52,.28); RD=(.72,.12,.12); DK=(.16,.20,.32); WH=(.85,.88,.94); PU=(.30,.28,.66)
_m={}
def mat(c,emit=0,metal=0,rough=.35,alpha=1):
    emit=min(emit*.16,.8); rough=min(rough,.22) if not metal else max(.16,rough*.7)
    k=(c,emit,metal,rough,alpha)
    if k in _m: return _m[k]
    m=bpy.data.materials.new("m"); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*c,1); b.inputs["Metallic"].default_value=metal; b.inputs["Roughness"].default_value=rough
    b.inputs["Alpha"].default_value=1
    if alpha<1: b.inputs["Transmission Weight"].default_value=1; b.inputs["Roughness"].default_value=.02; b.inputs["IOR"].default_value=1.12
    elif metal<.9: b.inputs["Coat Weight"].default_value=1; b.inputs["Coat Roughness"].default_value=.04; b.inputs["Specular IOR Level"].default_value=.6
    if emit: b.inputs["Emission Color"].default_value=(*c,1); b.inputs["Emission Strength"].default_value=emit
    _m[k]=m; return m
def fin(o,m,par=None):
    o.data.materials.clear(); o.data.materials.append(m)
    if par: o.parent=par
    return o
def box(p,s,m,bev=.04,par=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p,rotation=rot); o=bpy.context.object; o.scale=s
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev:
        b=o.modifiers.new("b","BEVEL"); b.width=min(bev,min(s)*.45); b.segments=5; b.harden_normals=True; bpy.ops.object.shade_smooth()
    return fin(o,m,par)
def cyl(p,r,h,m,par=None,rot=(0,0,0),v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=p,rotation=rot,vertices=v); o=bpy.context.object
    b=o.modifiers.new("b","BEVEL"); b.width=min(.03,h*.3); b.segments=3; b.harden_normals=True; bpy.ops.object.shade_smooth()
    return fin(o,m,par)
def sph(p,r,m,par=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=p,segments=48,ring_count=24); o=bpy.context.object
    bpy.ops.object.shade_smooth(); return fin(o,m,par)
def tor(p,R,r,m,par=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=p,rotation=rot,major_segments=72); o=bpy.context.object
    bpy.ops.object.shade_smooth(); return fin(o,m,par)
_f=None
def txt(s,p,size,m,par=None,rot=(math.pi/2,0,0),ext=.008):
    global _f
    _f=_f or bpy.data.fonts.load(FONT)
    c=bpy.data.curves.new("t","FONT"); c.body=s; c.font=_f; c.size=size*1.45; c.align_x="CENTER"; c.align_y="CENTER"; c.extrude=ext
    o=bpy.data.objects.new("t",c); bpy.context.collection.objects.link(o); o.location=p; o.rotation_euler=rot
    return fin(o,m,par)
def emp(p=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new("e",None); bpy.context.collection.objects.link(o); o.location=p; o.rotation_euler=rot; return o
def line(a,b,r,m):
    a,b=Vector(a),Vector(b); d=b-a
    o=cyl((a+b)/2,r,d.length,m,v=12); o.rotation_euler=d.to_track_quat("Z","Y").to_euler(); return o
def pop(o,f,n=7):
    for fr,k in ((f,.001),(f+n*.65,1.15),(f+n,1)):
        o.scale=(k,k,k); o.keyframe_insert("scale",frame=fr)
def move(o,f0,f1,dv):
    e=o.location.copy(); o.location=e+Vector(dv); o.keyframe_insert("location",frame=f0); o.location=e; o.keyframe_insert("location",frame=f1)
def light(p,e,c,size):
    l=bpy.data.lights.new("l","AREA"); l.energy=e; l.color=c; l.size=size
    o=bpy.data.objects.new("l",l); bpy.context.collection.objects.link(o); o.location=p
    o.rotation_euler=(Vector((0,0,.5))-Vector(p)).to_track_quat("-Z","Y").to_euler()
def setup(cam,look,lens=50,orbit=0):
    s=bpy.context.scene; s.render.engine="CYCLES"; s.render.resolution_x=1000; s.render.resolution_y=668
    s.render.film_transparent=True; s.cycles.samples=12; s.cycles.use_denoising=True; s.cycles.denoiser="OPENIMAGEDENOISE"
    s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=8; s.cycles.film_transparent_glass=True; s.render.use_persistent_data=True; s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - High Contrast"; s.view_settings.exposure=-.25
    s.render.image_settings.file_format="PNG"; s.render.image_settings.color_mode="RGBA"
    w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes["Background"]; bg.inputs[1].default_value=.75
    import glob; h=sorted(glob.glob(os.path.join(os.path.dirname(bpy.__file__),"**","studiolights","world","studio.exr"),recursive=True)+glob.glob(os.path.join(bpy.utils.resource_path("LOCAL"),"datafiles","studiolights","world","studio.exr")))
    if h: e=nt.nodes.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(h[0]); nt.links.new(e.outputs[0],bg.inputs[0])
    else: print("NOHDRI"); bg.inputs[0].default_value=(.6,.65,.75,1)
    piv=emp(look); c=bpy.data.cameras.new("c"); c.lens=lens; o=bpy.data.objects.new("c",c); bpy.context.collection.objects.link(o)
    o.parent=piv; o.location=Vector(cam)-Vector(look); o.rotation_euler=(-o.location).to_track_quat("-Z","Y").to_euler(); s.camera=o
    if orbit:
        piv.rotation_euler=(0,0,math.radians(orbit)); piv.keyframe_insert("rotation_euler",frame=0); piv.rotation_euler=(0,0,0); piv.keyframe_insert("rotation_euler",frame=NF)
    light((0,-9,2.5),160,(1,1,1),5); light((-5,-5,8),520,(.95,.97,1),4); light((6,-3,5),300,(1,.93,.9),3); light((0,6,5),300,(.85,.93,1),4)
GOLD=((1,.74,.36),.9,.7,.3)
def chip(p,s,par=None,core=CY,t=None,glow=5):
    """CPU 1個。s=一辺"""
    r=emp(p); 
    if par: r.parent=par
    box((0,0,0),(s,s,s*.1),mat((.05,.24,.19),0,.1,.3),.03,r)
    n=7
    for i in range(n):
        q=(i-(n-1)/2)*s*.125
        for x,y,a,b in ((q,s*.53,.05,.12),(q,-s*.53,.05,.12),(s*.53,q,.12,.05),(-s*.53,q,.12,.05)):
            box((x,y,-s*.02),(s*a,s*b,s*.04),mat(*GOLD),0,r)
    for x,y in ((-.4,-.4),(-.28,-.42),(.4,.4),(.28,.42),(-.4,.4),(.4,-.4),(.28,-.42),(-.28,.42)):
        box((s*x,s*y,s*.065),(s*.05,s*.03,s*.03),mat((.55,.42,.30)),0,r)
        for q in (-1,1): box((s*(x+q*.027),s*y,s*.065),(s*.014,s*.034,s*.033),mat((.8,.8,.82),0,1,.3),0,r)
    box((0,0,s*.08),(s*.62,s*.62,s*.08),mat((.78,.80,.84),0,1,.3),.03,r)
    box((0,0,s*.125),(s*.4,s*.4,s*.03),mat(core,glow),.02,r)
    if t: txt(t,(0,-s*.0,s*.15),s*.16,mat(DK),r,(0,0,0),.004)
    return r
def s0():  # 心臓部がゼロから組み上がる
    setup((0,-7.6,6.6),(0,.1,.35),43,-22)
    box((0,0,-.12),(5.2,5.2,.22),mat((.05,.24,.19),0,.1,.3),.08)
    for i in range(9):
        q=(i-4)*.52
        for x,y,a,b in ((q,2.75,.24,.5),(q,-2.75,.24,.5),(2.75,q,.5,.24),(-2.75,q,.5,.24)): box((x,y,-.12),(a,b,.1),mat(*GOLD),0)
    box((0,0,.06),(3.9,3.9,.14),mat((.62,.65,.72),0,1,.35),.05)
    for i in range(22):
        q=(i-10.5)*.21
        for x,y,a,b in ((q,2.27,.03,.6),(q,-2.27,.03,.6),(2.27,q,.6,.03),(-2.27,q,.6,.03)): box((x,y,.0),(a,b,.02),mat(*GOLD),0)
    for sx in (-1,1):
        for sy in (-1,1):
            for t in (0,.3): 
                for X,Y in ((sx*(2.35-t),sy*2.35),):
                    cyl((X,Y,.12),.1,.26,mat((.75,.77,.82),0,1,.25))
    k=0
    for i in range(5):
        for j in range(5):
            if 1<=i<=3 and 1<=j<=3: continue
            c=[CY,MG,PU][(i*2+j)%3]; h=.18+.16*((i*3+j*5)%4)
            o=box(((i-2)*.72,(j-2)*.72,.13+h/2),(.6,.6,h),mat(tuple(v**1.5 for v in c),0,1,.3),.04)
            box((0,0,h/2+.01),(.36,.36,.03),mat(c,4),0,o); move(o,2+k*.9,10+k*.9,(0,0,5.5)); k+=1
    h=emp((0,0,.2)); box((0,0,.3),(1.95,1.95,.62),mat((.62,.16,.30),0,1,.3),.1,h); box((0,0,.63),(1.6,1.6,.05),mat(MG,1.3),.02,h)
    txt("CPU",(0,0,.67),.5,mat((.10,.02,.05),0,0,.9),h,(0,0,0),.03); pop(h,20,10)
    for a in range(4):
        d=[(1,0),(-1,0),(0,1),(0,-1)][a]; line((d[0]*1.9,d[1]*1.9,.16),(d[0]*2.5,d[1]*2.5,.02),.035,mat(YE,5))
def label(s,p,size=.42,c=WH,e=1.2,par=None): return txt(s,p,size,mat(c,e),par)
def s1():  # 限られた相手だけが使えるAI
    setup((0,-9.6,3.4),(0,0,1.45),39,-14)
    cyl((0,0,-.05),1.55,.3,mat((.62,.65,.72),0,1,.3)); tor((0,0,.12),1.45,.04,mat(CY,6)); cyl((0,0,.2),1.1,.25,mat((.62,.65,.72),0,1,.3))
    g=emp((0,0,1.65)); sph((0,0,0),.62,mat(CY,2.2),g)
    for i,c in enumerate((MG,CY,YE)): tor((0,0,0),.86+.13*i,.028,mat(c,5),g,(1.1+.5*i,.4*i,.7*i))
    pop(g,2,10)
    d=sph((0,0,1.55),1.42,mat((.5,.8,1),0,0,.03,.13))
    pl=box((0,-1.65,.22),(2.5,.12,.6),mat(DK,0,.6,.3),.05); label("GPT-Ada",(0,-.09,0),.38,YE,2.5,pl)
    # 企業（ビル）と研究機関（フラスコ）
    b=emp((-3.15,0,0)); box((0,0,1),(1.15,.9,2),mat((.40,.48,.68),0,.5,.3),.05,b)
    for i in range(3):
        for j in range(4): box(((i-1)*.32,-.46,.42+j*.4),(.18,.03,.22),mat(YE if (i+j)%3 else CY,2.5),0,b)
    label("企業",(0,-.6,-.32),.5,par=b); pop(b,10,9)
    f=emp((3.15,0,0)); bpy.ops.mesh.primitive_cone_add(radius1=.78,radius2=.2,depth=1.35,location=(0,0,.68),vertices=48); o=bpy.context.object; bpy.ops.object.shade_smooth(); fin(o,mat((.6,.9,1),0,0,.05,.28),f)
    bpy.ops.mesh.primitive_cone_add(radius1=.7,radius2=.42,depth=.62,location=(0,0,.35),vertices=48); o=bpy.context.object; bpy.ops.object.shade_smooth(); fin(o,mat(GR,1.2),f)
    cyl((0,0,1.6),.2,.6,mat((.6,.9,1),0,0,.05,.35),f); tor((0,0,1.9),.22,.045,mat(WH),f)
    for x,z,r in ((.15,.9,.07),(-.1,1.15,.05),(.03,1.45,.06)): sph((x,-.1,z),r,mat(GR,2.5),f)
    label("研究機関",(0,-.6,-.32),.5,par=f); pop(f,15,9)
    for sx in (-1,1):
        for i in range(4): 
            q=sph((sx*(1.72+i*.21),-.2,1.0),.055,mat(YE,6)); pop(q,20+i*2,5)
def s2():  # 仕様書 → 決められた広さの中で設計
    setup((0,-8.8,5.0),(0,0,1.0),40,-14)
    d=emp((-2.45,.2,1.35),(-.25,0,.18)); box((0,0,0),(2.1,.1,2.75),mat((.82,.86,.95),0,0,.6),.05,d)
    txt("仕様書",(0,-.07,.92),.42,mat((.02,.05,.2)),d); 
    for i in range(5): box((-.1 if i%2 else 0,-.06,.5-i*.32),(1.35 if i%2 else 1.6,.03,.09),mat((.1,.35,.7),.3),0,d)
    pop(d,1,9)
    a=emp((-.62,-.2,.75)); box((0,0,0),(.6,.16,.18),mat(YE,2.5),.02,a)
    bpy.ops.mesh.primitive_cone_add(radius1=.3,depth=.42,location=(.46,0,0),rotation=(0,math.pi/2,0),vertices=32); fin(bpy.context.object,mat(YE,2.5),a); pop(a,9,7)
    X=1.95; box((X,0,-.06),(3.0,3.0,.12),mat((.36,.42,.56),0,.4,.4),.04)
    for x,y,sx,sy in ((0,1.5,3.1,.09),(0,-1.5,3.1,.09),(1.5,0,.09,3.1),(-1.5,0,.09,3.1)): box((X+x,y,.12),(sx,sy,.28),mat(RD,3.5),.02)
    k=0
    for (x,y,w,l,h,c) in ((-.75,.75,1.1,1.1,.7,CY),(.55,.75,1.3,1.1,1.1,MG),(-.95,-.6,.7,1.3,.5,YE),(.0,-.35,.95,.75,.85,PU),(.98,-.6,.65,1.3,.6,GR),(.0,-1.02,.95,.45,.4,CY)):
        o=box((X+x,y,h/2),(w,l,h),mat(tuple(v**1.5 for v in c),0,1,.3),.05); box((0,0,h/2+.01),(w*.65,l*.65,.03),mat(c,3.5),0,o); move(o,13+k*2.4,20+k*2.4,(0,0,5)); k+=1
    label("広さに上限",(X,-1.85,-.28),.46,RD,2)
def check(p,s,par,c=(.06,.42,.22)):
    e=emp(p); e.parent=par
    box((-.17*s,0,-.06*s),(.14*s,.09*s,.4*s),mat(c),0,e,(0,-.8,0)); box((.13*s,0,.06*s),(.14*s,.09*s,.74*s),mat(c),0,e,(0,.62,0)); return e
def s3():  # 10個のうち9個が合格
    setup((0,-9.8,4.3),(0,0,1.5),42,-10)
    for i in range(10):
        x=(i%5-2)*1.42; z=2.35-(i//5)*1.75; ok=i!=8
        r=emp((x,0,z),(1.15,0,0)); c=GR if ok else RD
        chip((0,0,0),1.12,r,c,glow=1.6 if ok else .7); pop(r,1+i*2,7)
        q=emp((x+.38,-.62,z+.42)); q.rotation_euler=(-.2,0,0); 
        cyl((0,0,0),.27,.1,mat((.80,.90,.84) if ok else (.94,.82,.82)),q,(math.pi/2,0,0))
        if ok: check((0,-.1,0),.5,q)
        else:
            for a in (.785,-.785): box((0,-.1,0),(.09,.06,.4),mat((.65,.10,.12)),0,q,(0,a,0))
        pop(q,8+i*2,6)
    box((0,.1,-.42),(7.4,1.6,.12),mat((.10,.13,.22),0,.5,.2),.04)
def s4():  # 速さの比較（高さは 1 : 2.1 : 5.0）
    setup((0,-10,3.4),(0,0,1.95),41,-14)
    U=.66
    for i,(n,v,c,t) in enumerate((("お手本",1,(.50,.56,.68),"1倍"),("GPT-6.3",2.1,CY,"約2倍"),("GPT-Ada",5.0,YE,"約5倍"))):
        x=(i-1)*2.35; h=v*U
        o=box((x,0,h/2),(1.25,1.1,h),mat(tuple(min(1,q*1.15) for q in c),.5,.45,.3),.07)
        for vtx in o.data.vertices: vtx.co.z+=h/2
        o.location.z=0
        f=3+i*6; o.scale=(1,1,.01); o.keyframe_insert("scale",frame=f); o.scale=(1,1,1.05); o.keyframe_insert("scale",frame=f+11); o.scale=(1,1,1); o.keyframe_insert("scale",frame=f+15)
        q=txt(t,(x,-.62,h+.5),.58 if i==2 else .5,mat(c if i else WH,2.2)); pop(q,f+10,7)
        label(n,(x,-.75,-.42),.42)
    box((0,0,-.08),(7.4,1.9,.14),mat((.10,.13,.22),0,.5,.2),.04)
def s5():  # 画面の中の推定／第三者の検証はまだ
    setup((0,-9.4,3.0),(0,0,1.45),39,-14)
    m=emp((-1.55,0,1.6),(0,0,.14)); box((0,0,0),(3.7,.16,2.5),mat((.06,.07,.10),0,.6,.25),.08,m); box((0,-.09,0),(3.45,.02,2.25),mat((.03,.08,.16),.6),0,m)
    box((0,.1,-1.45),(.35,.2,.6),mat((.66,.68,.74),0,1,.3),.03,m); box((0,0,-1.72),(1.5,.9,.1),mat((.66,.68,.74),0,1,.3),.04,m)
    for i in range(7): box(((i-3)*.5,-.105,0),(.01,.01,2.2),mat((.36,.52,.66),.8),0,m)
    for i in range(5): box((0,-.105,(i-2)*.45),(3.4,.01,.01),mat((.36,.52,.66),.8),0,m)
    w=emp((.1,-1.0,-.1),(.5,.35,.3)); w.parent=m
    for a in (-1,1):
        for b in (-1,1):
            for A,B in (((-1,a,b*.3),(1,a,b*.3)),((a,-1,b*.3),(a,1,b*.3)),((a,b,-.3),(a,b,.3))):
                o=line(Vector(A)*.52,Vector(B)*.52,.022,mat(CY,5)); o.parent=w
    box((0,0,0),(.5,.5,.2),mat(MG,2.5),.03,w)
    w.rotation_euler=(.5,.35,-1.0); w.keyframe_insert("rotation_euler",frame=0); w.rotation_euler=(.5,.35,.3); w.keyframe_insert("rotation_euler",frame=NF)
    txt("推定",(-1.2,-.13,.78),.42,mat(YE,2.5),m)
    c=emp((2.35,-.2,1.45),(-.08,0,-.16)); box((0,0,0),(2.15,.12,2.75),mat((.62,.48,.36),0,0,.5),.07,c); box((0,-.07,-.08),(1.9,.05,2.4),mat((.85,.88,.95),0,0,.6),.02,c)
    box((0,-.1,1.3),(.8,.14,.25),mat((.5,.55,.65),0,1,.25),.04,c)
    txt("第三者の",(0,-.11,.78),.36,mat((.02,.04,.15)),c); txt("検証",(0,-.11,.36),.44,mat((.02,.04,.15)),c)
    for x,z,sx,sz in ((0,.38,.84,.08),(0,-.38,.84,.08),(.38,0,.08,.84),(-.38,0,.08,.84)): box((x,-.11,-.55+z),(sx,.04,sz),mat((.1,.12,.25)),0,c)
    q=txt("？",(0,-.115,-.55),.55,mat(RD),c); pop(c,8,9); pop(q,22,9)
def s6():  # チップを手にしたロボット
    setup((0,-9.2,2.9),(0,0,1.6),40,-16)
    r=emp((-.0,0,0)); W1=mat((.75,.8,.95),0,.2,.3); D1=mat((.45,.48,.55),0,1,.35)
    box((0,0,2.25),(1.7,1.25,1.25),W1,.32,r); box((0,-.6,2.25),(1.35,.12,.85),mat((.015,.02,.04),0,.2,.1),.05,r)
    for x in (-.33,.33): sph((x,-.67,2.3),.14,mat(CY,5),r)
    for a in range(15): t=math.pi*(1.12+.76*a/14); sph((.15*math.cos(t),-.68,2.1+.12*math.sin(t)),.026,mat(CY,5),r)
    cyl((0,0,3.05),.04,.4,D1,r); sph((0,0,3.3),.12,mat(MG,5),r)
    for x in (-.93,.93): cyl((x,0,2.25),.24,.18,mat(MG,1.2),r,(0,math.pi/2,0))
    box((0,0,1.0),(1.25,.9,1.05),W1,.25,r); tor((0,0,1.55),.3,.07,D1,r)
    for sx in (-1,1):
        a=line((sx*.68,0,1.25),(sx*1.0,-.65,.95),.11,D1); a.parent=r; b=line((sx*1.0,-.65,.95),(sx*.72,-1.15,.95),.11,D1); b.parent=r; sph((sx*1.0,-.65,.95),.14,W1,r); sph((sx*.7,-1.2,.95),.19,W1,r)
        cyl((sx*.32,0,.3),.15,.5,D1,r); box((sx*.32,-.1,.06),(.42,.65,.2),W1,.08,r)
    move(r,0,9,(0,0,.6)); pop(r,0,9)
    c=chip((0,-1.35,1.0),1.05,None,YE,"AI",3); c.rotation_euler=(1.05,0,0); pop(c,9,9)
    for x,s,cc,f,z in ((-2.75,"♪",GR,16,2.1),(2.75,"？",MG,21,2.1)):
        q=emp((x,0,z)); sph((0,.25,0),.85,mat(tuple(.04+v*.6 for v in cc),.2,.2,.3),q); txt(s,(0,-.7,0),1.05,mat(WH,3),q); pop(q,f,9)
        label("楽しみ" if x<0 else "少し怖い",(x,-.4,.75),.48)
    cyl((0,-.3,-.1),1.7,.14,mat((.10,.13,.22),0,.5,.2)); tor((0,-.3,-.02),1.62,.03,mat(CY,5))
if __name__=="__main__":
    n=int(sys.argv[1]); out=sys.argv[2]; mode=sys.argv[3] if len(sys.argv)>3 else "still"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    [s0,s1,s2,s3,s4,s5,s6][n](); s=bpy.context.scene
    if mode=="still":
        s.frame_set(NF+4); s.render.filepath=os.path.join(out,f"s{n}.png"); bpy.ops.render.render(write_still=True)
    else:
        os.makedirs(f"{out}/s{n}",exist_ok=True); s.frame_start=0; s.frame_end=NF+3; s.render.fps=FPS; s.render.filepath=f"{out}/s{n}/f"; bpy.ops.render.render(animation=True)

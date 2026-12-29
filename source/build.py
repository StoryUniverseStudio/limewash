"""Rebuilds every .blend file in this repository.

Run from the repository folder:
    blender -b --factory-startup --python-exit-code 1 -P source/build.py

It needs wood-pine and stone-weathered in folders beside this one.
"""
import bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('OUT', os.path.dirname(HERE))
BESIDE = os.path.dirname(os.path.dirname(HERE))
COLOUR = (.71, .675, .595)   # old limewash is never pure white
ON = {'wood-pine/Pine wood': {'Pine': 'Limewashed pine', 'Pine end grain': 'Limewashed pine end grain'}, 'stone-weathered/Weathered stone': {'Weathered stone': 'Limewashed stone'}}   # file: its material, and the new name


def make(name,T=None):   # short names for adding nodes, in a new material or in a node group
    m=None
    if T is None: m=bpy.data.materials.new(name); T=m.node_tree
    N=T.nodes; L=T.links.new; b=N.get('Principled BSDF'); x=[0]
    class K: pass
    k=K(); k.m,k.b,k.L,k.N=m,b,L,N
    def n(t,**kw):
        q=N.new(('' if t.startswith('NodeGroup') else 'ShaderNode')+t); x[0]+=1; q.location=(-2400+(x[0]%8)*240,500-(x[0]//8)*330)
        for a,v in kw.items(): setattr(q,a,v)
        return q
    def put(v,s):
        if isinstance(v,(int,float)): s.default_value=v
        elif isinstance(v,tuple): s.default_value=(*v,1) if len(s.default_value)==4 else v
        else: L(v,s)
    def math(op,*a,clamp=False):
        q=n('Math',operation=op,use_clamp=clamp); [put(v,q.inputs[i]) for i,v in enumerate(a)]; return q.outputs[0]
    def rng(v,a,c,d,e): q=n('MapRange'); [put(w,q.inputs[i]) for i,w in enumerate((v,a,c,d,e))]; return q.outputs[0]
    def mix(f,a,c,mode='MIX'): q=n('Mix',data_type='RGBA',blend_type=mode); put(f,q.inputs[0]); put(a,q.inputs[6]); put(c,q.inputs[7]); return q.outputs[2]
    def att(a): q=n('Attribute',attribute_name=a); return q.outputs[2]
    def noise(v,sc,det=4,r=.6): q=n('TexNoise'); put(v,q.inputs['Vector']); q.inputs['Scale'].default_value=sc; q.inputs['Detail'].default_value=det; q.inputs['Roughness'].default_value=r; return q.outputs[0]
    def mp(v,rot,sc): q=n('Mapping'); put(v,q.inputs[0]); q.inputs[2].default_value=(0,0,rot); q.inputs[3].default_value=sc; return q.outputs[0]
    def hsv(c,s,v): q=n('HueSaturation'); q.inputs['Saturation'].default_value=s; q.inputs['Value'].default_value=v; put(c,q.inputs['Color']); return q.outputs[0]
    def bump(h,dist,st=1.,nrm=None):
        q=n('Bump'); q.inputs['Strength'].default_value=st; q.inputs['Distance'].default_value=dist; put(h,q.inputs['Height'])
        if nrm is not None: L(nrm,q.inputs['Normal'])
        return q.outputs[0]
    k.n,k.put,k.math,k.rng,k.mix,k.att,k.noise,k.mp,k.hsv,k.bump=n,put,math,rng,mix,att,noise,mp,hsv,bump
    k.ob=n('TexCoord').outputs['Object']; k.uv=n('UVMap',uv_map='UVMap').outputs[0]; return k


def coat():
    """The limewash itself, as a node group that goes over any other material."""
    g=bpy.data.node_groups.new('Limewash coat','ShaderNodeTree'); I=g.interface
    def S(n,t,d=None,out=False,tip=''):
        s=I.new_socket(n,in_out='OUTPUT' if out else 'INPUT',socket_type='NodeSocket'+t); s.description=tip
        if d is not None: s.default_value=d
        return s
    S('Color','Color',(.3,.2,.1,1)); S('Roughness','Float',.7); S('Normal','Vector').hide_value=True
    for n,d,tip in(('Coverage',.86,'0 is almost none left, and 1 is freshly painted'),('Thickness',.5,'Thin and streaky, or many coats'),('Brush marks',1.,'Streaks along U'),('Flaking',.35,'Bare patches with sharp edges'),('Age',.4,'Yellowed and stained')): s=S(n,'Float',d,tip=tip); s.min_value,s.max_value,s.subtype=0,1,'FACTOR'
    S('Color','Color',out=True); S('Roughness','Float',out=True); S('Normal','Vector',out=True)
    k=make('',g); i=k.n('NodeGroupInput').outputs; o=k.n('NodeGroupOutput').inputs; M=k.math; mul=lambda a,*r:mul(M('MULTIPLY',a,r[0]),*r[1:]) if r else a; add=lambda a,*r:add(M('ADD',a,r[0]),*r[1:]) if r else a; sub=lambda *a:M('SUBTRACT',*a); cl=lambda v:M('MAXIMUM',M('MINIMUM',v,1.),0.)
    own=k.n('ObjectInfo').outputs['Random']; sh=k.n('CombineXYZ'); k.put(mul(own,37.),sh.inputs[0]); k.put(mul(own,91.),sh.inputs[1]); v=k.n('VectorMath',operation='ADD'); k.put(k.uv,v.inputs[0]); k.put(sh.outputs[0],v.inputs[1]); p=v.outputs[0]   # every board is brushed differently
    bend=k.n('VectorMath',operation='MULTIPLY_ADD'); w=k.n('TexNoise'); k.put(p,w.inputs['Vector']); w.inputs['Scale'].default_value=2.5; k.put(w.outputs['Color'],bend.inputs[0]); k.put((.05,.05,0),bend.inputs[1]); k.put(p,bend.inputs[2]); q=bend.outputs[0]
    brush=k.noise(k.mp(q,0,(5,190,1)),1,5,.68); hairs=k.noise(k.mp(q,0,(14,900,1)),1,3,.6); loads=k.noise(k.mp(q,0,(2.2,7.,1)),1,4,.6); patch=k.noise(p,5.5,7,.62); fine=k.noise(p,260,4,.65)
    streak=add(mul(brush,.62),mul(hairs,.38)); full=add(mul(i['Coverage'],1.55),mul(sub(loads,.5),.55),-.42)
    rub=mul(k.att('wear'),k.rng(k.noise(p,24,6,.7),.30,.62,.35,1.15)); grain=k.n('RGBToBW'); k.put(i['Color'],grain.inputs[0]); held=k.rng(grain.outputs[0],.05,.36,-.26,.16)   # the dark, raised grain loses its white first
    a=cl(k.rng(sub(add(full,mul(sub(i['Thickness'],.5),.5),held,mul(sub(streak,.5),i['Brush marks'],1.9)),mul(rub,1.25)),.36,.98,0,1)); a=mul(a,k.rng(i['Coverage'],0,1,.82,.985))
    edge=add(patch,mul(sub(fine,.5),.045)); gone=M('GREATER_THAN',edge,k.rng(i['Flaking'],0,1,.76,.47)); lip=k.rng(edge,sub(k.rng(i['Flaking'],0,1,.76,.47),.022),k.rng(i['Flaking'],0,1,.76,.47),0.,1.)   # flakes: a hard edge, slightly lifted
    a=mul(a,sub(1.,mul(gone,.93))); cell=k.n('TexVoronoi',feature='DISTANCE_TO_EDGE'); k.put(q,cell.inputs['Vector']); cell.inputs['Scale'].default_value=62; crack=mul(k.rng(cell.outputs[0],.0,.035,1.,0.),k.rng(k.noise(p,3.4,3),.50,.62,0.,1.),i['Thickness']); a=mul(a,sub(1.,mul(crack,.35)))
    c=k.n('RGB',label='Limewash colour',name='Limewash colour'); c.outputs[0].default_value=(*COLOUR,1); c=c.outputs[0]; c=k.mix(k.rng(loads,.35,.7,.22,0.),c,k.mix(1.,c,(.84,.82,.78),'MULTIPLY')); c=k.mix(mul(i['Age'],k.rng(k.noise(p,1.3,6,.65),.38,.68,.05,.95)),c,k.mix(1.,c,(.86,.74,.54),'MULTIPLY'))
    drip=k.noise(k.mp(k.ob,0,(9,9,.7)),1,5,.6); c=k.mix(mul(i['Age'],k.rng(drip,.56,.74,0.,.5)),c,k.mix(1.,c,(.66,.55,.40),'MULTIPLY'))
    c=k.mix(mul(k.att('cavity'),.80),c,(.10,.080,.060)); c=k.mix(mul(k.att('grime'),k.rng(k.noise(k.ob,7,7,.7),.3,.7,.25,1.),.8),c,(.17,.13,.09)); c=k.mix(mul(k.att('soot'),.92),c,(.020,.018,.016))
    k.put(k.mix(a,i['Color'],c),o['Color']); k.put(k.math('ADD',mul(i['Roughness'],sub(1.,a)),mul(a,.93)),o['Roughness'])
    h=add(mul(a,.45),mul(streak,a,i['Brush marks'],.45),mul(lip,sub(1.,gone),.35),mul(fine,a,.10),mul(crack,-.25)); k.put(k.bump(h,.00055,1.,i['Normal']),o['Normal']); return g


KNOTS = ((.213, .020, .05), (.325, .022, .05), (.298, .060, .05), (.184, .073, .05), (.240, .183, .11), (.230, .390, .11), (.312, .525, .08), (.285, .602, .05), (.205, .643, .05), (.176, .693, .05), (.230, .800, .11), (.298, .973, .06))   # every knot in the wood picture: across, down, and how much grain bends around it


def varied():
    """The wood picture is 70 cm wide, and all its knots are in one strip. This builds each board from the clear part, shuffled, and then places knots one at a time."""
    g=bpy.data.node_groups.new('Varied grain','ShaderNodeTree'); I=g.interface; I.new_socket('Vector',in_out='INPUT',socket_type='NodeSocketVector'); s=I.new_socket('Knots',in_out='INPUT',socket_type='NodeSocketFloat'); s.default_value=.4; s.min_value,s.max_value,s.subtype=0,1,'FACTOR'; s.description='How many knots. Some boards always have more than others'
    for n,t in(('Vector A','Vector'),('Vector B','Vector'),('Blend','Float'),('Knot','Vector'),('Knot blend','Float'),('Side A','Vector'),('Side B','Vector'),('Knot side','Vector')): I.new_socket(n,in_out='OUTPUT',socket_type='NodeSocket'+t)
    k=make('',g); M=k.math; i=k.n('NodeGroupInput').outputs; o=k.n('NodeGroupOutput').inputs; own=k.n('ObjectInfo').outputs['Random']; mul=lambda a,b:M('MULTIPLY',a,b); add=lambda a,*r:add(M('ADD',a,r[0]),*r[1:]) if r else a; sub=lambda a,b:M('SUBTRACT',a,b)
    def xyz(*a): q=k.n('CombineXYZ'); [k.put(v,q.inputs[j]) for j,v in enumerate(a)]; return q.outputs[0]
    def sep(v): q=k.n('SeparateXYZ'); k.put(v,q.inputs[0]); return q.outputs
    def rnd(a,b,c): q=k.n('TexWhiteNoise',noise_dimensions='3D'); k.put(xyz(a,b,add(mul(own,977.),c)),q.inputs['Vector']); return sep(q.outputs['Color'])
    flip=lambda r:sub(mul(M('GREATER_THAN',r,.5),2.),1.)
    u,v,_=sep(i[0]); wob=k.noise(i[0],9.,3); fuzz=k.noise(i[0],34.,3); t=add(mul(u,2.),mul(own,13.))
    for j,half in enumerate((0.,.5)):   # clear wood, in overlapping lengths of 35 cm
        cell=M('FLOOR',add(t,half)); at=sub(M('FRACT',add(t,half)),.5); r=rnd(cell,j*41.,0.); z=rnd(cell,j*41.,5.); fu,fv=flip(z[0]),flip(z[1]); k.put(xyz(add(mul(mul(at,fu),.5),.68,mul(r[0],.06)),add(mul(v,fv),r[1]),0.),o[('Vector A','Vector B')[j]]); k.put(xyz(fu,fv,1.),o[('Side A','Side B')[j]])
    far=add(M('ABSOLUTE',sub(M('FRACT',t),.5)),mul(sub(wob,.5),.16)); q=k.n('MapRange',interpolation_type='SMOOTHSTEP'); [k.put(w,q.inputs[z]) for z,w in enumerate((far,.19,.33,0.,1.))]; k.put(q.outputs[0],o['Blend'])
    LU,LV=.75,.17; a=add(M('DIVIDE',u,LU),mul(own,31.)); ring=M('FLOOR',a); w=rnd(ring,3.,11.); b=add(M('DIVIDE',v,LV),mul(w[1],7.),mul(own,17.)); row=M('FLOOR',b); r=rnd(ring,row,23.); z=rnd(ring,row,37.); p=rnd(ring,row,53.)   # branches grow in rings, so knots do too
    size=k.rng(z[0],0,1,.72,1.22); du=mul(sub(M('FRACT',a),add(.28,mul(w[0],.44),mul(sub(p[0],.5),.12))),LU); dv=mul(sub(M('FRACT',b),add(.5,mul(sub(r[2],.5),.36))),LV); fu,fv=flip(z[1]),flip(z[2])
    ramp=k.n('ValToRGB'); e=ramp.color_ramp; e.interpolation='CONSTANT'
    while len(e.elements)<len(KNOTS): e.elements.new(.5)
    for j in range(len(KNOTS)): e.elements[j].position=j/len(KNOTS)
    for j,(x,y,far_) in enumerate(KNOTS): e.elements[j].color=(x,1-y,far_,1)
    k.put(r[1],ramp.inputs[0]); c=k.n('SeparateColor'); k.put(ramp.outputs[0],c.inputs[0]); c=c.outputs; k.put(xyz(add(c[0],M('DIVIDE',mul(du,fu),size)),add(c[1],M('DIVIDE',mul(dv,fv),size)),0.),o['Knot']); k.put(xyz(fu,fv,1.),o['Knot side'])
    d=M('SQRT',add(M('POWER',M('DIVIDE',du,mul(c[2],size)),2.),M('POWER',M('DIVIDE',dv,mul(size,.034)),2.))); q=k.n('MapRange',interpolation_type='SMOOTHSTEP'); [k.put(w_,q.inputs[n]) for n,w_ in enumerate((add(d,mul(sub(fuzz,.5),.35)),.50,.94,1.,0.))]
    many=mul(i['Knots'],k.rng(rnd(1.,2.,71.)[0],0,1,.25,1.75)); k.put(mul(q.outputs[0],M('LESS_THAN',r[0],many)),o['Knot blend']); return g


def unrepeat(m,knots=.66):
    """Swaps each wood picture for a shuffled one."""
    T=m.node_tree; g=bpy.data.node_groups.get('Varied grain') or varied(); q=T.nodes.new('ShaderNodeGroup'); q.node_tree=g; q.name=q.label='Varied grain'; q.inputs['Knots'].default_value=knots; L=T.links.new; pics=[x for x in T.nodes if x.type=='TEX_IMAGE']; L(pics[0].inputs[0].links[0].from_socket,q.inputs[0]); q.location=(pics[0].location.x-240,pics[0].location.y)
    for x in pics:
        out=[l.to_socket for l in x.outputs[0].links]; got=[]
        for j,(v,side) in enumerate((('Vector A','Side A'),('Vector B','Side B'),('Knot','Knot side'))):
            y=x if not j else T.nodes.new('ShaderNodeTexImage'); y.image=x.image; y.interpolation=x.interpolation; y.location=(x.location.x,x.location.y-280*j); L(q.outputs[v],y.inputs[0]); c=y.outputs[0]
            if 'Normal' in x.image.name:   # a flipped piece of wood needs its bumps flipped back
                h=T.nodes.new('ShaderNodeVectorMath'); h.operation='MULTIPLY_ADD'; L(q.outputs[side],h.inputs[0]); h.inputs[1].default_value=(-.5,-.5,-.5); h.inputs[2].default_value=(.5,.5,.5); n=T.nodes.new('ShaderNodeVectorMath'); n.operation='MULTIPLY_ADD'; L(c,n.inputs[0]); L(q.outputs[side],n.inputs[1]); L(h.outputs[0],n.inputs[2]); c=n.outputs[0]
            got.append(c)
        a=got[0]
        for f,b in(('Blend',got[1]),('Knot blend',got[2])): mix=T.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; L(q.outputs[f],mix.inputs[0]); L(a,mix.inputs[6]); L(b,mix.inputs[7]); a=mix.outputs[2]
        [L(a,z) for z in out]


def over(m,name,g):
    """Puts the coat between a material's textures and its surface."""
    m.name=name; T=m.node_tree; b=T.nodes['Principled BSDF']; q=T.nodes.new('ShaderNodeGroup'); q.node_tree=g; q.name=q.label='Limewash coat'; q.location=(b.location.x-60,b.location.y+260); b.location.x+=220; T.nodes['Material Output'].location.x+=260
    for a,z in(('Base Color','Color'),('Roughness','Roughness'),('Normal','Normal')):
        l=b.inputs[a].links[0]; T.links.new(l.from_socket,q.inputs[z]); T.links.new(q.outputs[z],b.inputs[a])
    return q


def plain(g):
    k=make('Limewash'); q=k.n('Group'); q.node_tree=g; q.name=q.label='Limewash coat'; q.inputs['Color'].default_value=(.44,.385,.30,1); q.inputs['Roughness'].default_value=.95; q.inputs['Coverage'].default_value=.95; q.inputs['Thickness'].default_value=.9; q.inputs['Flaking'].default_value=.2; q.inputs['Brush marks'].default_value=.5
    lumps=k.math('ADD',k.noise(k.uv,7,5,.55),k.math('MULTIPLY',k.noise(k.uv,90,4,.6),.12)); k.L(k.bump(lumps,.010,.55),q.inputs['Normal']); [k.L(q.outputs[z],k.b.inputs[a]) for a,z in(('Base Color','Color'),('Roughness','Roughness'),('Normal','Normal'))]; k.b.inputs['Specular IOR Level'].default_value=.2


def save(name):
    for m in bpy.data.materials: m.asset_mark(); m.use_fake_user = True
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + '.blend'), compress=True, relative_remap=True)


for end in ('', ' - 4K', ' - 1K'):
    bpy.ops.wm.read_factory_settings(use_empty=True); g = coat(); plain(g)
    for path, names in ON.items():
        f = os.path.join(BESIDE, path + end + '.blend')
        if not os.path.exists(f): sys.exit(f'Missing {path}{end}.blend. Get it with asset_tool.py fetch limewash')
        with bpy.data.libraries.load(f, link=False) as (src, dst): dst.materials = list(names)
        for m, new in zip(dst.materials, names.values()):
            unrepeat(m) if new == 'Limewashed pine' else None; q = over(m, new, g)
            if new == 'Limewashed stone': q.inputs['Flaking'].default_value = .30; q.inputs['Coverage'].default_value = .84; q.inputs['Brush marks'].default_value = .25
    save('Limewash' + end)
    for i in bpy.data.images:   # the wood and stone pictures stay in their own repositories
        full = bpy.path.abspath(i.filepath).replace('\\', '/'); r = next(p.split('/')[0] for p in ON if '/' + p.split('/')[0] + '/maps/' in full); i.filepath = f'//../{r}/maps/' + full.split(f'/{r}/maps/')[1]
    bpy.ops.wm.save_mainfile(compress=True); print('MADE Limewash' + end, [m.name for m in bpy.data.materials], [i.filepath for i in bpy.data.images])

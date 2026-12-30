#!/usr/bin/env python3
# usage: python3 build.py template.nds        (GL=en for English)
import os, sys, re, glob, math, struct, random, ctypes as C, xml.etree.ElementTree as ET
import struct, ctypes as C, glob
from PIL import Image, ImageDraw, ImageFont
BASE=0x02010000; blob=bytearray(); D={}
def put(n,b): D[n]=BASE+len(blob); blob.extend(b)
w=lambda *a: struct.pack('<%di'%len(a),*a)
fx=lambda v:int(v*4096)
col=lambda r,g,b:r|g<<5|b<<10
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
def txt(n,s,W=None):
    W=W or (int(font.getlength(s))+32)//32*32
    im=Image.new('1',(W,16)); ImageDraw.Draw(im).text((0,0),s,1,font)
    b=w(W//32)
    for y in range(16): 
        for k in range(W//32): b+=struct.pack('<I',sum(1<<i for i in range(32) if im.getpixel((k*32+i,y))))
    put(n,b)
for n,s in dict(TITLE='LAST ISLAND',PLAY='ИГРАТЬ',SET='НАСТРОЙКИ',STAT='СТАТИСТИКА',DIF='Сложность',EN='Врагов',GAMES='Матчей',WINS='Побед',KILLS='Убито',HP='Здоровье',WIN='ПОБЕДА!',LOSE='ПОРАЖЕНИЕ',BACK='B - назад',OK='A - выбрать',MENU='A - в меню',OFF='до выключения DS').items(): txt(n,s)
D['DF']=BASE+len(blob)
for s in ('Легко','Норма','Сложно'): txt('x',s,96)
D['DIG']=BASE+len(blob)
for i in range(10): txt('x',str(i),32)
put('PROJ',w(4387,0,0,0,0,5850,0,0,0,0,-4200,-4096,0,0,-4148,0))
put('ROT',w(4096,0,0,0,3617,1923,0,-1923,3617))
cube=b''
for f in ((2,6,7,3),(6,4,5,7),(2,0,4,6),(7,5,1,3)):
    for v in f:
        x=4096 if v&1 else -4096; y=4096 if v&2 else 0; z=4096 if v&4 else -4096
        cube+=struct.pack('<hhhh',x,y,z,0)
put('CUBE',cube)
def model(n,boxes): put(n,w(len(boxes))+b''.join(w(*map(fx,b[:6]),b[6]) for b in boxes))
S=4; P={'INNER':[],'BODY':[],'ROOF':[],'AIR':[],'ISL':[],'DEB':[]}; random.seed(1)
def rec(x,y,z,hx,h,hz,c): return (x,y,z,hx,h,hz,c)
SEATS=[]
def walk(i,plane):
    for k in i.findall('Item'):
        p=k.find('Properties'); q=lambda n:p.find('*[@name="%s"]'%n)
        nm=q('Name').text; cf=q('CFrame'); sz=q('size'); cl=q('Color3uint8'); tr=q('Transparency')
        if cf is not None and sz is not None and cl is not None and nm not in('Sea','CrashPoint','ArmRest','BinHandle','Cup','Screen','Food','Slot','Shelf','HeadRest','Buttons') and not(tr is not None and float(tr.text)>.6):
            f=lambda e,a:float(e.find(a).text)
            s=[f(sz,a) for a in 'XYZ']; h=[sum(abs(f(cf,'R%d%d'%(r,c)))*s[c] for c in range(3))/2 for r in range(3)]
            x,y,z=(f(cf,a) for a in 'XYZ'); v=int(cl.text); c=col(v>>19&31,v>>11&31,v>>3&31)
            if not plane and x<-76 and -26<z<-12 and max(s)<16: continue
            if nm=='Seat': SEATS.append((x,y,z))
            if not plane and s[1]<=1: y+=.6 if s[0]*s[2]>=2000 else 1.2
            if max(s)>=1:
                b=rec(x/S,(y-h[1])/S,z/S,h[0]/S,2*h[1]/S,h[2]/S,c)
                if plane:
                    P['INNER' if nm in('Seat','SeatBack','Toilet','ToiletDoor','Galley','GalleyTop','CockpitWall','Panel','PilotSeat','PilotBack','Bin','Lamp','Carpet') else 'ROOF' if y-h[1]>=11.5 else 'BODY'].append(b)
                    if max(s)>=2:
                        for _ in range(2 if max(s)>8 else 1):
                            P['DEB'].append(rec(random.uniform(-9,9),0,-750+random.uniform(-9,9),min(h[0],6)/S,min(h[1],1.5)/S+.05,min(h[2],6)/S,c))
                else: P['ISL' if z<-2000 else 'AIR'].append(b)
        walk(k,plane or nm=='Airplane')
walk(ET.parse('PlaneCrashGame1.rbxlx').getroot(),False)
P['DEB']=P['DEB'][:90]+[rec(random.uniform(-6,6),0,-750+random.uniform(-6,6),.25,.9,.25,col(31,14,0)) for _ in range(7)]
for n,b in P.items(): model(n,b)
skin=col(31,23,17); d=col(5,5,9)
model('MAN',[(-.14,0,0,.11,.5,.12,d),(.14,0,0,.11,.5,.12,d),(0,.5,0,.28,.55,.16,col(4,13,31)),(-.38,.5,0,.09,.55,.11,skin),(.38,.5,0,.09,.55,.11,skin),(0,1.06,0,.2,.36,.19,skin)])
put('PROJ',w(4387,0,0,0,0,5850,0,0,0,0,-4123,-4096,0,0,-4110,0))
names=dict(PC='PLANE CRASH',GO='A - играть',COINS='Монеты',P0='У самолёта нажми A',CAM='L/R камера, SELECT вид',P1='Взлёт',P2='Набор высоты',P3='Полёт',P4='ПАДЕНИЕ!',P5='Остров',MUS='Музыка (L/R)',I0='Металлоискатель',I1='Сапог скорости',I2='Пружина прыжка',I3='Бургер',BUY='A - купить',HAVE='Уже есть',BRG='Бургеры',DIST='До клада (A - копать)')
import os
OUT=os.environ.get('GL','ru')
names['VOL']='Громкость (X/Y)'
if OUT=='en': names.update(GO='A - play',COINS='Coins',P0='Press A near the plane',P1='Takeoff',P2='Climbing',P3='Flying',P4='CRASHING!',P5='Island',I1='Speed boots',I2='Jump spring',I3='Burger',BUY='A - buy',HAVE='Owned',BRG='Burgers',CAM='L/R camera, SELECT view',VOL='Volume (X/Y)')
for n,s in names.items(): txt(n,s)
put('PH',w(*[D['P%d'%i] for i in range(6)]))
#   seconds*60, vz, vy, az
put('PHT',w(1200,0,0,0, 480,0,0,-3, 720,-1013,356,0, 1080,-1138,0,0, 600,-1283,-427,0, 900,0,0,0))
put('SHOP',w(-5120,D['I1'],50,76, 20480,D['I2'],75,80, 34816,D['I3'],10,96))
put('TRIG',b''.join(w(c,0,-q,0,4096,0,q,0,c) for c,q in ((fx(math.cos(k*math.pi/64)),fx(math.sin(k*math.pi/64))) for k in range(128))))
put('CUBE',b''.join(struct.pack('<hhhh',4096 if v&1 else -4096,4096 if v&2 else 0,4096 if v&4 else -4096,0) for f in ((2,6,7,3),(6,4,5,7),(2,0,4,6),(7,5,1,3),(3,1,0,2)) for v in f))
model('SIT',[(-.14,.4,-.22,.11,.22,.3,d),(.14,.4,-.22,.11,.22,.3,d),(0,.55,0,.28,.55,.16,col(4,13,31)),(-.38,.55,0,.09,.5,.11,skin),(.38,.55,0,.09,.5,.11,skin),(0,1.11,0,.2,.36,.19,skin)])

D['BUF']=0x02200000
def assemble(A):
    libs = glob.glob('/usr/lib/x86_64-linux-gnu/libLLVM*.so*')
    L = C.CDLL(libs[0]); P = C.c_void_p; S = C.c_char_p
    for n in ['TargetInfo','Target','TargetMC','AsmPrinter','AsmParser']: getattr(L,'LLVMInitializeARM'+n)()
    def f(n, r, *a):
        g = getattr(L, n); g.restype = r; g.argtypes = a; return g
    T = b'armv5te-none-eabi'; t = P(); err = S(); buf = P()
    assert not f('LLVMGetTargetFromTriple', C.c_int, S, P, P)(T, C.byref(t), C.byref(err)), err.value
    tm = f('LLVMCreateTargetMachine', P, P, S, S, S, C.c_int, C.c_int, C.c_int)(t, T, b'arm946e-s', b'', 0, 0, 0)
    m = f('LLVMModuleCreateWithName', P, S)(b'g')
    f('LLVMSetTarget', None, P, S)(m, T)
    f('LLVMSetModuleInlineAsm2', None, P, S, C.c_size_t)(m, A, len(A))
    assert not f('LLVMTargetMachineEmitToMemoryBuffer', C.c_int, P, P, C.c_int, P, P)(tm, m, 1, C.byref(err), C.byref(buf)), err.value
    o = C.string_at(f('LLVMGetBufferStart', P, P)(buf), f('LLVMGetBufferSize', C.c_size_t, P)(buf))
    u = lambda p: struct.unpack_from('<I', o, p)[0]
    h = lambda p: struct.unpack_from('<H', o, p)[0]
    sh = [u(0x20) + i*h(0x2E) for i in range(h(0x30))]
    names = u(sh[h(0x32)] + 16)
    sec = {o[names+u(s):o.index(b'\0', names+u(s))].decode(): (u(s+16), u(s+20)) for s in sh}
    ro_,rs_=sec.get('.rel.text',(0,0))
    for k_ in range(0,rs_,8):
        info=u(ro_+k_+4); q=sec['.strtab'][0]+u(sec['.symtab'][0]+(info>>8)*16); print('rel',info&255,o[q:o.index(b'\0',q)],hex(u(ro_+k_)))
    assert not rs_, 'relocations'
    off, size = sec['.text']
    return o[off:off+size]
src=open('arm9.s',encoding='utf-8').read()
src=re.sub(r'=(%s)\b'%'|'.join(D),lambda m:'=%d'%D[m[1]],src)
src=re.sub(r'(?m)^( text )(\w+),',lambda m:m[1]+str(D[m[2]])+',',src)
a9=(bytes(0x800)+assemble(src.encode())).ljust(0x10000,b'\0')+blob
a7=assemble(open('arm7.s','rb').read())

def crc(x):
    c=0xFFFF
    for v in x:
        c^=v
        for _ in range(8): c=(c>>1)^(0xA001 if c&1 else 0)
    return struct.pack('<H',c)
t=open(sys.argv[1],'rb').read()
u=lambda o:struct.unpack_from('<I',t,o)[0]
o9,e9,r9,n9,o7,e7,r7,n7=[u(0x20+4*i) for i in range(8)]
assert (e9,r9,e7,r7)==(0x02000800,0x02000000,0x02380000,0x02380000), 'unsuitable template'
assert len(a9)<=n9 and len(a7)<=n7, 'template is too small'
rom=bytearray(len(t)); rom[:0x4000]=t[:0x4000]   # only the header is taken from the template
rom[o9:o9+n9]=a9.ljust(n9,b'\0'); rom[o7:o7+n7]=a7.ljust(n7,b'\0')
fnt=struct.pack('<IHH',8,0,1)+b'\0'; rom[u(0x40):u(0x40)+len(fnt)]=fnt
ban=bytearray(0x840); ban[0]=1
for k in range(16): ban[0x20+k*32:0x40+k*32]=bytes([0x22 if k in (5,6,9,10) else 0x11])*32
struct.pack_into('<3H',ban,0x220,0,0x1A84,0x7E86)
name=('Plane Crash '+OUT.upper()).encode('utf-16le')
for k in range(6): ban[0x240+k*256:0x340+k*256]=name.ljust(256,b'\0')
ban[2:4]=crc(ban[0x20:]); rom[u(0x68):u(0x68)+0x840]=ban
rom[0x6c:0x6e]=crc(rom[0x4000:0x8000]); rom[0x15e:0x160]=crc(rom[:0x15e])
open('plane_crash_%s.nds'%OUT,'wb').write(rom); print('OK plane_crash_%s.nds'%OUT)

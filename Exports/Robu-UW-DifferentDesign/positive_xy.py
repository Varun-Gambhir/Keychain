from pathlib import Path
import re,zipfile
from decimal import Decimal as D
root=Path(__file__).resolve().parent.parent
src=root/'Robu-UW-2Design-Gerbers.zip'
dst=root/'Robu-UW-2Design-Positive-XY.zip'
def translate(s,drill,sign):
    scale=1 if drill else 1000000
    def move(m):
        x=D(m[1])-D('98.6')*scale*sign
        y=D(m[2])+111*scale*sign
        if drill:return f'X{x:.3f}Y{y:.3f}'
        return f'X{int(x)}Y{int(y)}'
    return re.sub(r'(?m)(?:^|(?<=G85))X(-?\d+(?:\.\d+)?)Y(-?\d+(?:\.\d+)?)',move,s)
with zipfile.ZipFile(src) as z,zipfile.ZipFile(dst,'w',8) as out:
    for name in z.namelist():
        s=z.read(name).decode()
        drill=name.endswith('XLN')
        assert drill or '%FSLAX46Y46*%' in s
        t=translate(s,drill,1)
        assert not re.search(r'^(?:X-|X[0-9.]+Y-)',t,re.M) and (drill or '%FSLAX46Y46*%' in t)
        assert not re.search(r'^[XY](?!\d+Y)',t,re.M) if not drill else True
        norm=lambda a:re.sub(r'([XY])(-?\d+\.\d+)',lambda m:m[1]+str(D(m[2]).normalize()),a) if drill else a
        assert norm(translate(t,drill,-1))==norm(s)
        print(name,t.count('G85'),len(re.findall('^X',t,re.M)))
        out.writestr(name.replace('.XLN','.drl'),t)
with zipfile.ZipFile(dst) as z:
    assert z.testzip() is None
    print(z.read('UW-NPTH.drl').decode().split('G05')[-1])

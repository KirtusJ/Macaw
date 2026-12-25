import sys,time,os,shutil; sys.path.insert(0,'/home/claude/tailorbird-os/tests'); import vm
shutil.copy('/tmp/m.img','/tmp/keep.img'); 
def up(): 
    v=vm.VM(vm.disk('/tmp/keep.img',keep=True),memory=3072); v.until('ready after',90); time.sleep(12); v.open('Macaw'); time.sleep(7); return v
S=lambda v,n: v.picture().save('/tmp/tailorbird-os/'+n+'.png')
v=up(); v.key('ctrl-n'); time.sleep(1); v.key('ret'); time.sleep(2)
v.drag(200,250,500,400); v.key('x'); v.drag(550,250,750,450); v.click(1192,346)   # brown colour?
v.key('y'); v.drag(200,600,800,650); v.key('t'); v.click(300,520); time.sleep(1); v.type('Hallo Rodrick'); v.key('ret'); time.sleep(1); v.key('ctrl-z'); v.key('ctrl-shift-z'); time.sleep(1); S(v,'before'); time.sleep(22); v.p.kill(); time.sleep(1)
v=up(); S(v,'asked'); v.key('ret'); time.sleep(4); v.move(640,410); time.sleep(1); S(v,'after'); print(v.log()[-300:]); v.end()
from PIL import Image,ImageChops
a,b=[Image.open(f'/tmp/tailorbird-os/{n}.png').convert('RGB').crop((58,144,990,770)) for n in ('before','after')]; print('difference',ImageChops.difference(a,b).getbbox())

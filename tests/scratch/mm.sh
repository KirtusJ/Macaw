for i in 1 2 3 4; do bash -c "time python3 /tmp/run.py /tmp/m$i.mac /tmp/m$i.png" 2>&1 | grep -v "user\|sys\|^$\|profile"; done; python3 -c "
from PIL import Image
o=Image.new('RGB',(1320,1210))
for i,n in enumerate(['rocket','coffee','brick','grass']):
    a=Image.open(f'/tmp/files/{n}.png').convert('RGB');b=Image.open(f'/tmp/m{i+1}.png').convert('RGB')
    if i<2: s=(640,int(640*a.size[1]/a.size[0])); o.paste(a.resize(s),(0,i*430)); o.paste(b.resize(s),(660,i*430))
    else: o.paste(a.resize((320,320)),((i-2)*660,880)); o.paste(b.resize((320,320)),((i-2)*660+325,880))
o.save('/tmp/z.png')"

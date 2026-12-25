# run.py LINES OUT.png [folder]: does the lines with files allowed
import sys; sys.path.insert(0,'/home/claude/macaw/tests'); import undo; from PIL import Image
undo.ready(); H='/home/claude/macaw/build/m.humboldt'; d=sys.argv[3] if len(sys.argv)>3 else '/tmp/files'
import os; os.makedirs(d,exist_ok=True)
r=undo.run(H,'linesf.txt',open(sys.argv[1]).read(),'/tmp/o.raw',['--read',d,'--write',d]); print(r.stdout+r.stderr,end='')
b=open('/tmp/o.raw','rb').read(); i=b.index(10); w,h=map(int,b[:i].split()); im=Image.frombuffer('RGBA',(w,h),b[i+1:],'raw','BGRA',0,1); im.save(sys.argv[2])
g=Image.new('RGBA',(w,h),(235,235,235,255)); g.alpha_composite(im); g.save('/tmp/view.png')

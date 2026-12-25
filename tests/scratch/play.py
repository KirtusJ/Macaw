# play.py IMAGE STEPS...: starts the system, opens Macaw, does the steps of tests/vm.py, pictures in /tmp/tailorbird-os
import sys,time,os; sys.path.insert(0,'/home/claude/tailorbird-os/tests'); import vm
v=vm.VM(vm.disk(sys.argv[1]),memory=3072); 
print('desk', v.until(r'desk|Desk|ready',90)); time.sleep(float(os.environ.get('BOOT','12')))
for a in sys.argv[2:]:
    k,_,x=a.partition(':')
    if a[0]=='w': time.sleep(float(a[1:]))
    elif k=='open': v.open(x)
    elif k=='s': v.picture().save('/tmp/tailorbird-os/'+x+'.png')
    elif k=='k': v.key(x)
    elif k=='t': v.type(x)
    elif k=='m': v.move(*map(int,x.split(',')))
    elif k=='c': v.click(*map(int,x.split(',')))
    elif k=='g': v.drag(*map(int,x.split(',')))
    elif k=='b': v.button(int(x))
print(v.log()[-1500:]); v.end()

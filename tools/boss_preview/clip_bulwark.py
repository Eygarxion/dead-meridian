import sys, itertools
sys.path.insert(0,'/home/claude/k2/tools/boss_preview')
import numpy as np
from common import clip_report
import bulwark as B
A=['shield']
m=B.pose()
others=[n for n in m.parts if n not in ('shield','left_forearm','left_hand','root')]
def run(label, kws):
    worst={}; lowest=-9
    for kw in kws:
        hits,low=clip_report(B.pose(**kw),A,others)
        lowest=max(lowest,low)
        for k,v in hits.items(): worst[k]=max(worst.get(k,0),v)
    print(label, {f'{a}>{b}':round(v,2) for (a,b),v in worst.items()}, 'ground', round(lowest,2))
T=np.arange(0,2.6,0.1)
S=np.arange(0,15,1.5)
run('idle',[dict(age=a) for a in (0,22,45,67)])
run('walk',[dict(limb_swing=s,amount=1.0) for s in S])
run('guard-blend',[dict(guard=g,limb_swing=s,amount=a) for g in np.arange(0,1.01,0.1) for s in (0,3.7,7.5,11) for a in (0,0.8)])
run('charge',[dict(guard=g,charge=t,limb_swing=s,amount=1.0) for g in (0.5,1.0) for t in T for s in (0,3.7,7.5,11)])
run('stun',[dict(guard=max(0,1-t/0.35),stun=t,age=a) for t in T for a in (0,4.5,13.5)])
run('punch',[dict(punch=t,guard=g) for t in T[:10] for g in (0,1.0)])
run('bash',[dict(bash=t,guard=g) for t in T[:10] for g in (0,0.5,1.0)])
run('lift',[dict(lift=t,guard=g) for t in T[:20] for g in (0,1.0)])
run('roar',[dict(roar=t,guard=g) for t in T[:19] for g in (0,0.5,1.0)])

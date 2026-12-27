import numpy as np, sys
from yam_arena import ik
from yam_arena.demo import grip_rotation
from yam_arena.constants import LEFT_BASE_POS, READY
TOP=0.7475
yaw=float(sys.argv[1]) if len(sys.argv)>1 else -np.pi/2
q=ik.matrix_to_quat_xyzw(grip_rotation(yaw))
def ok(p):
    _,pe,re=ik.solve(np.array(p),q,np.array(READY,float),base_pos=np.array(LEFT_BASE_POS),iters=150)
    return pe<0.002 and re<np.radians(1)
ys=[-0.10,-0.05,0.0,0.05,0.10,0.15,0.20,0.25,0.30]
print(f"yaw={yaw:.2f} max TCP height above table, cm (x rows, y cols)", flush=True)
print("  x\\y "+" ".join(f"{y:5.2f}" for y in ys), flush=True)
for x in [0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45]:
    row=[]
    for y in ys:
        lo,hi=0.0,0.30
        if not ok((x,y,TOP+0.02)): row.append("   --"); continue
        for _ in range(8):
            mid=(lo+hi)/2
            if ok((x,y,TOP+mid)): lo=mid
            else: hi=mid
        row.append(f"{lo*100:5.1f}")
    print(f" {x:.2f} "+" ".join(row), flush=True)

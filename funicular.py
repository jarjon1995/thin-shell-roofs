import numpy as np, math

# Form-finding of a compression shell by dynamic relaxation of a hanging net:
# hang a loaded net under gravity, flip it -> a shell that carries load in compression.
N, R = 61, 5.0
h = R/(N-1)
idx = lambda i,j: i*N + (j % N)
pos, rad = [], []
for i in range(N):
    r = i*h
    for j in range(N):
        a = 2*math.pi*j/N
        pos.append([r*math.cos(a), r*math.sin(a), 0.0]); rad.append(r)
pos = np.array(pos); rad = np.array(rad)
fixed = rad >= R-1e-9
edges = []
for i in range(N):
    for j in range(N):
        if i+1 < N: edges.append((idx(i,j), idx(i+1,j)))
        edges.append((idx(i,j), idx(i,(j+1)%N)))
edges = np.array(edges)
rest = np.linalg.norm(pos[edges[:,0]]-pos[edges[:,1]], axis=1)

k = 2e5
q_self = 50.0                                  # N/m2, light net
mass = np.full(len(pos), q_self*h*h/9.81); mass = np.where(fixed, 1e9, mass)
load = np.zeros_like(pos); load[:,2] = -q_self*h*h
dt, damp = 1e-4, 0.99
vel = np.zeros_like(pos)
for step in range(400000):
    d = pos[edges[:,0]] - pos[edges[:,1]]
    L = np.linalg.norm(d, axis=1); L = np.where(L>1e-12, L, 1e-12)
    f = -k*(L-rest)[:,None]*d/L[:,None]
    acc = np.zeros_like(pos)
    np.add.at(acc, edges[:,0], f); np.add.at(acc, edges[:,1], -f)
    acc += load/mass[:,None]
    vel = (vel + dt*acc)*damp
    step_disp = np.abs(vel*dt).max()
    pos += vel*dt
    pos[fixed] = 0.0
    if step % 50000 == 0: print(f"step {step:6d} max|dz| {step_disp:.2e} m  sag {pos[:,2].min():.3f} m")
    if step_disp < 1e-9: break

z = pos[:,2]; rise = -z.min()
# fit z = a*r^2 + b (paraboloid) to get crown radius of curvature
r = rad; A = np.vstack([r**2, np.ones_like(r)]).T
a, b = np.linalg.lstsq(A, z, rcond=None)[0]
Rc = 1/(2*abs(a))
shell = pos.copy(); shell[:,2] = -z
Ar = 0.0
for i in range(N-1):
    for j in range(N):
        p0,p1,p2 = shell[idx(i,j)], shell[idx(i+1,j)], shell[idx(i,(j+1)%N)]
        p3 = shell[idx(i+1,(j+1)%N)]
        Ar += 0.5*np.linalg.norm(np.cross(p1-p0,p2-p0)) + 0.5*np.linalg.norm(np.cross(p2-p0,p3-p0))
print(f"\nfound form: span {2*R:.0f} m, rise {rise:.2f} m, paraboloid fit residual {np.abs(A@np.array([a,b])-z).max():.2e} m")
print(f"crown radius of curvature {Rc:.1f} m, surface area {Ar:.0f} m2")
q = 5e3
n = q*Rc/2
for t_mm in (30,50,80,120):
    print(f"  t={t_mm:3d} mm -> membrane stress {n/(t_mm/1e3)/1e6:5.2f} MPa, shell mass {Ar*t_mm/1e3*2400/1000:5.1f} t")

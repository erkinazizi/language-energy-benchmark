# Energy benchmark kernels, pure Python. Usage: python3 bench.py <workload> <size>
import sys
from math import sqrt
M = 2147483647

def nbody(steps):
    PI = 3.141592653589793; SM = 4*PI*PI; DP = 365.24
    x = [0.0,4.84143144246472090e+00,8.34336671824457987e+00,1.28943695621391310e+01,1.53796971148509165e+01]
    y = [0.0,-1.16032004402742839e+00,4.12479856412430479e+00,-1.51111514016986312e+01,-2.59193146099879641e+01]
    z = [0.0,-1.03622044471123109e-01,-4.03523417114321381e-01,-2.23307578892655734e-01,1.79258772950371181e-01]
    vx = [0.0,1.66007664274403694e-03*DP,-2.76742510726411e-03*DP,2.96460137564761618e-03*DP,2.68067772490389322e-03*DP]
    vy = [0.0,7.69901118419740425e-03*DP,4.99852801234917238e-03*DP,2.37847173959480950e-03*DP,1.62824170038242295e-03*DP]
    vz = [0.0,-6.90460016972063023e-05*DP,2.30417297573763929e-05*DP,-2.96589568540237556e-05*DP,-9.51592254519715870e-05*DP]
    m = [SM,9.54791938424326609e-04*SM,2.85885980666130812e-04*SM,4.36624404335156298e-05*SM,5.15138902046611451e-05*SM]
    px = py = pz = 0.0
    for i in range(5):
        px += vx[i]*m[i]; py += vy[i]*m[i]; pz += vz[i]*m[i]
    vx[0] = -px/SM; vy[0] = -py/SM; vz[0] = -pz/SM
    dt = 0.01
    for s in range(steps):
        for i in range(5):
            for j in range(i+1, 5):
                dx = x[i]-x[j]; dy = y[i]-y[j]; dz = z[i]-z[j]
                d2 = dx*dx+dy*dy+dz*dz; mag = dt/(d2*sqrt(d2))
                mj = m[j]*mag; mi = m[i]*mag
                vx[i] -= dx*mj; vy[i] -= dy*mj; vz[i] -= dz*mj
                vx[j] += dx*mi; vy[j] += dy*mi; vz[j] += dz*mi
        for i in range(5):
            x[i] += dt*vx[i]; y[i] += dt*vy[i]; z[i] += dt*vz[i]
    e = 0.0
    for i in range(5):
        e += 0.5*m[i]*(vx[i]*vx[i]+vy[i]*vy[i]+vz[i]*vz[i])
        for j in range(i+1, 5):
            dx = x[i]-x[j]; dy = y[i]-y[j]; dz = z[i]-z[j]
            e -= m[i]*m[j]/sqrt(dx*dx+dy*dy+dz*dz)
    print("%.9f" % e)

def matrices(n):
    a = [[0.0]*n for _ in range(n)]; b = [[0.0]*n for _ in range(n)]; s = 42
    for i in range(n):
        for j in range(n):
            s = s*48271 % M; a[i][j] = float(s % 100)
            s = s*48271 % M; b[i][j] = float(s % 100)
    return a, b

def matmul(n):
    a, b = matrices(n); c = [[0.0]*n for _ in range(n)]
    for i in range(n):
        ci = c[i]; ai = a[i]
        for k in range(n):
            v = ai[k]; bk = b[k]
            for j in range(n):
                ci[j] += v*bk[j]
    t = 0.0
    for i in range(n):
        for j in range(n):
            t += c[i][j]
    print(int(t))

def matmul_numpy(n):
    import numpy as np
    a, b = matrices(n)
    print(int((np.array(a) @ np.array(b)).sum()))

def sieve(n):
    f = bytearray(n+1); cnt = 0; total = 0
    i = 2
    while i*i <= n:
        if not f[i]:
            for j in range(i*i, n+1, i):
                f[j] = 1
        i += 1
    for i in range(2, n+1):
        if not f[i]:
            cnt += 1; total += i
    print(cnt, total)

def quicksort(n):
    a = [0]*n; s = 42
    for i in range(n):
        s = s*48271 % M; a[i] = s
    st = [0, n-1]
    while st:
        hi = st.pop(); lo = st.pop()
        if lo >= hi:
            continue
        p = a[(lo+hi)//2]; i = lo; j = hi
        while i <= j:
            while a[i] < p: i += 1
            while a[j] > p: j -= 1
            if i <= j:
                a[i], a[j] = a[j], a[i]; i += 1; j -= 1
        st.append(lo); st.append(j); st.append(i); st.append(hi)
    h = 0
    for i in range(n):
        h = (h*31+a[i]) % M
    print(h)

def hashmap(n):
    m = {}; s = 42; keys = n//10
    for i in range(n):
        s = s*48271 % M; k = s % keys
        m[k] = m.get(k, 0)+1
    h = 0
    for k, v in m.items():
        h = (h+k*v) % M
    print(len(m), h)

if __name__ == "__main__":
    f = {"nbody": nbody, "matmul": matmul, "matmul_numpy": matmul_numpy, "sieve": sieve,
         "quicksort": quicksort, "hashmap": hashmap}.get(sys.argv[1])
    f(int(sys.argv[2])) if f else print("ok")

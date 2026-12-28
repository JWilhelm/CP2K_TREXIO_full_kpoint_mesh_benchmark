import re,numpy as np
def rd(f):
    t=open(f).read(); fl=lambda s:np.array([float(x) for x in re.findall(r'-?\d+\.\d+(?:[EeDd][-+]\d+)?',s.replace('D','E'))])
    k=fl(t[t.index('k point coord'):t.index('BASIS SET')]).reshape(-1,3)
    c=fl(t[t.index('ORBITAL COEFFICIENTS'):t.index('EIGENVALUES')]); e=t[t.index('EIGENVALUES'):]
    e=np.array([fl(re.sub(r'k\s+\d+.*','',b)) for b in re.split(r'(?=k\s+\d+ )',e)[1:]])
    n=e.shape[1]; assert c.size==2*len(k)*n*n,(c.size,len(k),n)
    c=c.reshape(-1,2); return k,(c[:,0]+1j*c[:,1]).reshape(len(k),n,n),e
a,b=[rd(f'{v}/gwfn.data') for v in ('orbitals_symmetry_T','orbitals_full_grid')]
print('k',abs(a[0]-b[0]).max(),'eigenvalues (Ha)',abs(a[2]-b[2]).max()); m=0
for i in range(len(a[0])):
    e=b[2][i]; j=0
    while j<len(e):
        l=j+1
        while l<len(e) and e[l]-e[l-1]<1e-5: l+=1
        P=[x[1][i][j:l].T@x[1][i][j:l].conj() for x in (a,b)]; m=max(m,abs(P[0]-P[1]).max()/abs(P[1]).max()); j=l
print('largest relative difference of the projectors on orbitals of equal energy',m)

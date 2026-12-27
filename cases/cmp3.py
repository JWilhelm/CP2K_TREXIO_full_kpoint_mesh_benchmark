import re,os,glob; exec(open('compare.py').read().split('os.chdir')[0])
def txt(d): return open(d+'/r.out',errors='replace').read()
def F(d): return re.findall(r'FORCES\|\s+\d .*',txt(d))
for c in sorted(os.listdir('st3')):
    d='st3/'+c; f=txt(d+'/fix'); how=re.findall(r'TREXIO\| (Reused SCF MO|Could not reuse SCF MOs: .{0,75}|Diagonal\w+)',f)
    print(c,open(d+'/fix/r.rc').read().split()[0],how[:2],'forces same as without export:',F(d+'/fix')==F(d+'/fix_off') and len(F(d+'/fix')), 'conv' if 'SCF run converged' in f or 'converged in' in f else 'not conv')
    if os.path.isdir(d+'/ref'):
        try: print('     ',compare(load(d+'/fix'),load(d+'/ref')))
        except Exception as e: print('     ',repr(e)[:150], re.findall(r'\[ABORT\].{60}\n.{70}',f)[:1])

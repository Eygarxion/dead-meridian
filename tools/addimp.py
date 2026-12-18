import sys,re
def add(path, imp):
    s=open(path).read()
    line='import %s;'%imp
    if line in s: return
    lines=s.split('\n')
    idx=[i for i,l in enumerate(lines) if l.startswith('import ')]
    def key(l):
        n=l[7:-1]
        return (n.startswith('java'), n)
    pos=None
    for i in idx:
        if key(lines[i])>key(line):
            pos=i;break
    if pos is None: pos=idx[-1]+1
    lines.insert(pos,line)
    open(path,'w').write('\n'.join(lines))
if __name__=='__main__':
    for imp in sys.argv[2:]: add(sys.argv[1],imp)

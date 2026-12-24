import sys; sys.path.insert(0,'.')
from dmp import *
D=Dmp(sys.argv[1])
print('ranges',len(D.mem),sum(m[1] for m in D.mem)); print([ (hex(a),hex(z)) for a,z,o in D.mem][:100])


import sys, numpy as np
p = sys.argv[1]
arr = np.load(p)
print('shape=',arr.shape,'dtype=',arr.dtype)
print('first 8 vals=',arr.flatten()[:8])

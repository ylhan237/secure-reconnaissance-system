
import sys, numpy as np
if len(sys.argv)<3:
    print('Usage: npy_to_raw.py input.npy output.bin [little|big]')
    sys.exit(1)
inp, outp = sys.argv[1], sys.argv[2]
endi = sys.argv[3] if len(sys.argv)>3 else 'little'
arr = np.load(inp)
arr = np.asarray(arr, dtype=np.float32)
if arr.shape == (1,32):
    arr = arr.reshape((32,))
if arr.shape != (32,):
    raise SystemExit('expected shape (1,32) or (32,)')
dt = '<f4' if endi=='little' else '>f4'
raw = arr.astype(dt).tobytes(order='C')
open(outp,'wb').write(raw)
print('wrote',len(raw),'bytes to',outp)

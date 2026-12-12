"""Test distinct synthetic inputs against full or truncated SHA-256."""
from sha256 import sha256
import time

def collision_test(n, bits=256):
    if not 1 <= n <= 100000 or bits not in (16,256):
        raise ValueError('Choose 1–100,000 inputs and 16 or 256 bits.')
    seen, repeats, first = {},0,None
    start = time.perf_counter()
    for i in range(n):
        value = f'message-{i}'
        digest = sha256(value.encode())[:bits//4]
        if digest in seen:
            repeats += 1
            if first is None: first = (seen[digest],value,digest)
        else: seen[digest] = value
    return n,len(seen),repeats,first,time.perf_counter()-start

if __name__ == '__main__':
    for bits in (256,16): print(bits, collision_test(10000,bits))

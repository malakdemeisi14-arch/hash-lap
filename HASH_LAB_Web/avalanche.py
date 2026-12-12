"""Measure changed output bits after flipping exactly one input bit."""
from sha256 import sha256

def bit_distance(a, b):
    return (int(a, 16) ^ int(b, 16)).bit_count()

def avalanche(data, index=0):
    if not data or not 0 <= index < len(data)*8:
        raise ValueError('Enter non-empty text and a valid bit index.')
    changed = bytearray(data)
    changed[index//8] ^= 1 << (index%8)
    a, b = sha256(data), sha256(bytes(changed))
    count = bit_distance(a,b)
    return a,b,count,count/256*100,bytes(changed)

def batch():
    return [avalanche(f'message-{i}'.encode())[2] for i in range(100)]

if __name__ == '__main__':
    a,b,c,p,_ = avalanche(input('Text: ').encode())
    print(a,b,f'{c}/256 bits; {p:.2f}%',sep='\n')

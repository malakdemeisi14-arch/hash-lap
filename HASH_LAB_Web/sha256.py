"""Generate a SHA-256 digest using Python's standard library."""
import hashlib

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

if __name__ == '__main__':
    print(sha256(input('Text: ').encode('utf-8')))

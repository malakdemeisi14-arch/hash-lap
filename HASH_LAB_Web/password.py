"""Educational password registration; no plaintext stored in the record."""
import hashlib, hmac, secrets
ITERATIONS = 600000

def password_record(password):
    if not password: raise ValueError('Enter a non-empty demo password.')
    salt = secrets.token_bytes(16)
    return salt,hashlib.pbkdf2_hmac('sha256',password.encode(),salt,ITERATIONS),ITERATIONS

def verify_password(password, record):
    salt,stored,rounds = record
    candidate = hashlib.pbkdf2_hmac('sha256',password.encode(),salt,rounds)
    return hmac.compare_digest(stored,candidate)

if __name__ == '__main__':
    from getpass import getpass
    rec = password_record(getpass('Register a fictional password: '))
    print('Access granted' if verify_password(getpass('Verify: '),rec) else 'Access denied')

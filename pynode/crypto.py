"""
Cryptography Layer
Handles RSA Key Generation, Digital Signatures, and SHA-256 Hashing.
"""
import hashlib
import random
from typing import Tuple

def is_prime(n: int, k: int = 5) -> bool:
    """Miller-Rabin primality test."""
    if n <= 1: return False
    if n <= 3: return True
    if n % 2 == 0: return False
    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d //= 2
    for _ in range(k):
        a = random.randint(2, n - 2)
        x = pow(a, d, n)
        if x == 1 or x == n - 1: continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1: break
        else:
            return False
    return True

def generate_prime(bits: int) -> int:
    """Generates a prime number of specified bit length."""
    while True:
        p = random.getrandbits(bits)
        p |= (1 << (bits - 1)) | 1
        if is_prime(p): return p

def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    """Returns (gcd, x, y) such that a*x + b*y = gcd."""
    if a == 0:
        return (b, 0, 1)
    g, y, x = extended_gcd(b % a, a)
    return (g, x - (b // a) * y, y)

def mod_inverse(e: int, phi: int) -> int:
    """Calculates the modular inverse of e mod phi."""
    g, x, y = extended_gcd(e, phi)
    if g != 1:
        raise Exception('Modular inverse does not exist')
    return x % phi

def generate_rsa_keypair(bits: int = 512) -> Tuple[Tuple[int, int], Tuple[int, int]]:
    """Generates an RSA public and private key pair."""
    p = generate_prime(bits // 2)
    q = generate_prime(bits // 2)
    n = p * q
    phi = (p - 1) * (q - 1)
    e = 65537 
    d = mod_inverse(e, phi)
    return ((e, n), (d, n))

def sha256_hash(data: str) -> str:
    """Wrapper for SHA-256 hashing."""
    return hashlib.sha256(data.encode('utf-8')).hexdigest()

def sign_data(message: str, private_key: Tuple[int, int]) -> str:
    """Creates a digital signature for a message using RSA private key."""
    d, n = private_key
    message_hash = int(sha256_hash(message), 16)
    signature = pow(message_hash, d, n)
    return hex(signature)

def verify_signature(message: str, signature_hex: str, public_key: Tuple[int, int]) -> bool:
    """Verifies a digital signature using RSA public key."""
    e, n = public_key
    signature = int(signature_hex, 16)
    message_hash = int(sha256_hash(message), 16)
    verified_hash = pow(signature, e, n)
    return message_hash == verified_hash

def key_to_str(key: Tuple[int, int]) -> str:
    return f"{hex(key[0])}:{hex(key[1])}"

def str_to_key(key_str: str) -> Tuple[int, int]:
    parts = key_str.split(":")
    return (int(parts[0], 16), int(parts[1], 16))
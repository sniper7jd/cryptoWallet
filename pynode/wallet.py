"""
Wallet Management
Handles the generation and storage of cryptographic identities.
"""
import logging
from .crypto import generate_rsa_keypair, key_to_str

logger = logging.getLogger(__name__)

class Wallet:
    def __init__(self):
        logger.info("Generating RSA Keypair (This may take a moment)...")
        self.public_key, self.private_key = generate_rsa_keypair(bits=512)
        self.address = key_to_str(self.public_key)
        logger.info("Wallet initialized successfully.")
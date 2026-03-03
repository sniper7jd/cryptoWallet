"""
Blockchain Data Structures
Contains core logic for Transactions, Blocks, and the Chain consensus.
"""
import time
import logging
from typing import List
from .crypto import sha256_hash, sign_data, verify_signature, key_to_str, str_to_key

logger = logging.getLogger(__name__)

class Transaction:
    def __init__(self, sender: str, receiver: str, amount: float):
        self.sender = sender
        self.receiver = receiver
        self.amount = amount
        self.timestamp = time.time()
        self.signature = ""
        self.tx_id = self.calculate_hash()

    def calculate_hash(self) -> str:
        tx_data = f"{self.sender}{self.receiver}{self.amount}{self.timestamp}"
        return sha256_hash(tx_data)

    def sign_transaction(self, private_key: tuple, public_key: tuple):
        if key_to_str(public_key) != self.sender:
            raise ValueError("Sender mismatch during signing.")
        self.signature = sign_data(self.tx_id, private_key)

    def is_valid(self) -> bool:
        if self.sender == "SYSTEM": return True # Mining reward
        if not self.signature: return False
        pub_key = str_to_key(self.sender)
        return verify_signature(self.tx_id, self.signature, pub_key)

    def to_dict(self) -> dict:
        return {
            "sender": self.sender, "receiver": self.receiver,
            "amount": self.amount, "timestamp": self.timestamp,
            "signature": self.signature, "tx_id": self.tx_id
        }

    @staticmethod
    def from_dict(data: dict):
        tx = Transaction(data['sender'], data['receiver'], data['amount'])
        tx.timestamp = data['timestamp']
        tx.signature = data['signature']
        tx.tx_id = data['tx_id']
        return tx

class Block:
    def __init__(self, previous_hash: str, transactions: List[Transaction]):
        self.previous_hash = previous_hash
        self.transactions = transactions
        self.timestamp = time.time()
        self.nonce = 0
        self.hash = self.calculate_hash()

    def calculate_hash(self) -> str:
        block_data = self.previous_hash + str(self.timestamp) + str(self.nonce) + "".join([tx.tx_id for tx in self.transactions])
        return sha256_hash(block_data)

    def mine_block(self, difficulty: int):
        target = "0" * difficulty
        logger.info(f"Mining block... Target difficulty: {difficulty}")
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        logger.info(f"Block Mined! Hash: {self.hash}")

    def to_dict(self) -> dict:
        return {
            "previous_hash": self.previous_hash,
            "transactions": [tx.to_dict() for tx in self.transactions],
            "timestamp": self.timestamp, "nonce": self.nonce, "hash": self.hash
        }

    @staticmethod
    def from_dict(data: dict):
        txs = [Transaction.from_dict(tx_data) for tx_data in data['transactions']]
        block = Block(data['previous_hash'], txs)
        block.timestamp = data['timestamp']
        block.nonce = data['nonce']
        block.hash = data['hash']
        return block

class Blockchain:
    def __init__(self, difficulty: int = 3):
        self.chain: List[Block] = [self.create_genesis_block()]
        self.pending_transactions: List[Transaction] = []
        self.difficulty = difficulty
        self.mining_reward = 50.0

    def create_genesis_block(self) -> Block:
        return Block("0", [])

    def get_latest_block(self) -> Block:
        return self.chain[-1]

    def add_transaction(self, transaction: Transaction) -> bool:
        if not transaction.is_valid():
            logger.warning("Invalid transaction signature rejected.")
            return False
        if any(tx.tx_id == transaction.tx_id for tx in self.pending_transactions):
            logger.warning("Duplicate transaction rejected.")
            return False
        self.pending_transactions.append(transaction)
        logger.info(f"Transaction {transaction.tx_id[:8]} added to pending pool.")
        return True

    def mine_pending_transactions(self, miner_address: str) -> Block:
        reward_tx = Transaction("SYSTEM", miner_address, self.mining_reward)
        self.pending_transactions.append(reward_tx)
        
        block = Block(self.get_latest_block().hash, self.pending_transactions)
        block.mine_block(self.difficulty)
        
        self.chain.append(block)
        self.pending_transactions = []
        return block

    def get_balance(self, address: str) -> float:
        balance = 0.0
        for block in self.chain:
            for tx in block.transactions:
                if tx.sender == address: balance -= tx.amount
                if tx.receiver == address: balance += tx.amount
        return balance

    def is_chain_valid(self, chain: List[Block] = None) -> bool:
        chain = chain or self.chain
        for i in range(1, len(chain)):
            current = chain[i]
            prev = chain[i - 1]
            if current.hash != current.calculate_hash(): return False
            if current.previous_hash != prev.hash: return False
            if not all(tx.is_valid() for tx in current.transactions): return False
        return True
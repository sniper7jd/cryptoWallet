"""
P2P Network Layer
Handles TCP/IP sockets, peer discovery, and gossip protocols.
"""
import json
import socket
import threading
import logging
from typing import Any
from .blockchain import Blockchain, Block, Transaction

logger = logging.getLogger(__name__)

class Node:
    def __init__(self, host: str, port: int, blockchain: Blockchain):
        self.host = host
        self.port = port
        self.blockchain = blockchain
        self.peers = set()
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    def start_server(self):
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        logger.info(f"Node listening on {self.host}:{self.port}")
        threading.Thread(target=self._accept_connections, daemon=True).start()

    def _accept_connections(self):
        while True:
            try:
                conn, _ = self.server_socket.accept()
                threading.Thread(target=self._handle_client, args=(conn,), daemon=True).start()
            except Exception as e:
                logger.error(f"Server acceptance error: {e}")
                break

    def _handle_client(self, conn: socket.socket):
        with conn:
            try:
                data = conn.recv(1024 * 1024)
                if not data: return
                message = json.loads(data.decode('utf-8'))
                self._process_message(message)
            except json.JSONDecodeError:
                pass
            except Exception as e:
                logger.error(f"Network processing error: {e}")

    def _process_message(self, message: dict):
        msg_type = message.get("type")
        payload = message.get("data")

        if msg_type == "NEW_TX":
            tx = Transaction.from_dict(payload)
            if self.blockchain.add_transaction(tx):
                logger.info(f"Gossip: Received new transaction {tx.tx_id[:8]}")
                self.broadcast("NEW_TX", payload)

        elif msg_type == "NEW_BLOCK":
            block = Block.from_dict(payload)
            if block.previous_hash == self.blockchain.get_latest_block().hash:
                if block.hash == block.calculate_hash():
                    self.blockchain.chain.append(block)
                    mined_ids = {tx.tx_id for tx in block.transactions}
                    self.blockchain.pending_transactions = [
                        t for t in self.blockchain.pending_transactions if t.tx_id not in mined_ids
                    ]
                    logger.info(f"Gossip: Appended new block {block.hash[:8]}")
                    self.broadcast("NEW_BLOCK", payload)
            else:
                self.request_sync()

        elif msg_type == "REQ_CHAIN":
            chain_data = [b.to_dict() for b in self.blockchain.chain]
            self.send_to_peer(payload.get("host"), payload.get("port"), "RES_CHAIN", chain_data)

        elif msg_type == "RES_CHAIN":
            new_chain = [Block.from_dict(b) for b in payload]
            if len(new_chain) > len(self.blockchain.chain) and self.blockchain.is_chain_valid(new_chain):
                self.blockchain.chain = new_chain
                logger.info(f"Chain synchronized! New length: {len(self.blockchain.chain)}")

    def send_to_peer(self, host: str, port: int, msg_type: str, data: Any):
        message = {"type": msg_type, "data": data}
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(2)
                s.connect((host, port))
                s.sendall(json.dumps(message).encode('utf-8'))
                self.peers.add((host, port))
        except Exception:
            if (host, port) in self.peers:
                self.peers.remove((host, port))

    def broadcast(self, msg_type: str, data: Any):
        for peer_host, peer_port in list(self.peers):
            self.send_to_peer(peer_host, peer_port, msg_type, data)

    def connect_to_peer(self, host: str, port: int):
        self.peers.add((host, port))
        self.send_to_peer(host, port, "REQ_CHAIN", {"host": self.host, "port": self.port})
        logger.info(f"Connected to peer {host}:{port}")

    def request_sync(self):
        for peer_host, peer_port in list(self.peers):
            self.send_to_peer(peer_host, peer_port, "REQ_CHAIN", {"host": self.host, "port": self.port})
PyNode - Decentralized Cryptocurrency Protocol

PyNode is an educational, fully functional, from-scratch implementation of a decentralized cryptocurrency network. It is built entirely using Python's standard library, demonstrating core blockchain concepts without relying on external frameworks.

🌟 Features

Custom Cryptography: Pure Python implementation of RSA (Key generation, digital signatures) and SHA-256 hashing.

Decentralized P2P Network: Custom TCP/IP socket layer for node discovery, transaction gossiping, and chain synchronization.

Proof of Work (PoW): Configurable mining difficulty to secure the network and reach consensus.

Enterprise Architecture: Modular design separating the cryptography, network, blockchain, and wallet layers.

Interactive CLI: Built-in command-line interface for managing wallets, sending transactions, and mining blocks.

🏗️ Architecture

pynode/
├── crypto.py      # RSA & SHA-256 primitives (Primality, GCD, Signatures)
├── blockchain.py  # Data structures (Transaction, Block, Blockchain)
├── network.py     # TCP/IP Server and P2P synchronization logic
└── wallet.py      # Wallet generation and key management
main.py            # Entry point and Interactive CLI


🚀 Quickstart

Prerequisites

Python 3.8 or higher

No external pip dependencies required!

Running a Local Network

1. Start the first node (Miner)
Open a terminal and run:

python main.py --port 5000


Select option 4 to mine the genesis block and earn your first reward.

Select option 1 to view and copy your Wallet Address.

2. Start a second node (Peer)
Open a new terminal and run:

python main.py --port 5001


Select option 2 and connect to port 5000. The chain will synchronize.

You can now use option 3 to send funds between the two nodes!

📜 License

Distributed under the MIT License. See LICENSE for more information.
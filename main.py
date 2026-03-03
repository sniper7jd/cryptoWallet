"""
PyNode Entry Point
Initializes the system, sets up logging, and runs the interactive CLI.
"""
import time
import logging
import argparse
from pynode.blockchain import Blockchain, Transaction
from pynode.network import Node
from pynode.wallet import Wallet

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    # Reduce noise from lower-level modules if desired
    logging.getLogger('pynode.crypto').setLevel(logging.WARNING)

def run_cli(port: int):
    print("=====================================================")
    print("  PyNode: Decentralized Cryptocurrency Protocol      ")
    print("=====================================================")
    
    wallet = Wallet()
    blockchain = Blockchain(difficulty=4)
    node = Node("127.0.0.1", port, blockchain)
    node.start_server()

    time.sleep(1) # Allow server to bind

    while True:
        print("\n--- Main Menu ---")
        print("1. View Wallet Info")
        print("2. Connect to a Peer Node")
        print("3. Send Transaction")
        print("4. Mine Pending Transactions")
        print("5. View Network & Blockchain Status")
        print("6. Exit")
        
        choice = input("Select an option (1-6): ")

        if choice == '1':
            print("\n--- Wallet Info ---")
            print(f"Address:\n{wallet.address}")
            print(f"Balance: {blockchain.get_balance(wallet.address)} coins")

        elif choice == '2':
            peer_port = input("Enter peer port (e.g., 5001) to connect to on localhost: ")
            try:
                node.connect_to_peer("127.0.0.1", int(peer_port))
            except ValueError:
                print("Invalid port format.")

        elif choice == '3':
            recipient = input("Enter recipient address (full public key string): ")
            amount_str = input("Enter amount to send: ")
            try:
                amount = float(amount_str)
                balance = blockchain.get_balance(wallet.address)
                if amount > balance:
                    print(f"Insufficient funds! You have {balance} coins.")
                    continue
                
                tx = Transaction(wallet.address, recipient, amount)
                tx.sign_transaction(wallet.private_key, wallet.public_key)
                
                if blockchain.add_transaction(tx):
                    print("Success! Transaction signed and added to pool.")
                    node.broadcast("NEW_TX", tx.to_dict())
                else:
                    print("Transaction failed validation.")
            except ValueError:
                print("Invalid amount format.")

        elif choice == '4':
            print("\nStarting PoW mining process...")
            new_block = blockchain.mine_pending_transactions(wallet.address)
            node.broadcast("NEW_BLOCK", new_block.to_dict())
            print(f"Mining complete! Reward added to your wallet.")

        elif choice == '5':
            print("\n--- Network Status ---")
            print(f"Chain Length: {len(blockchain.chain)} Blocks")
            print(f"Pending Tx:   {len(blockchain.pending_transactions)}")
            print(f"Active Peers: {len(node.peers)}")
            print(f"Chain Valid:  {blockchain.is_chain_valid()}")

        elif choice == '6':
            print("Shutting down node. Goodbye!")
            break
        else:
            print("Invalid choice, please try again.")

if __name__ == "__main__":
    setup_logging()
    parser = argparse.ArgumentParser(description="Run a PyNode Cryptocurrency Node")
    parser.add_argument('--port', type=int, default=5000, help="TCP port to listen on for P2P network")
    args = parser.parse_args()
    
    run_cli(args.port)
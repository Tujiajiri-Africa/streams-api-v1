from py_singleton import singleton
import os
import secrets
from eth_account import Account
from bitcoinlib.wallets import Wallet
from bitcoinlib.mnemonic import Mnemonic 

@singleton
class WalletService(object):
    @staticmethod
    def generate_ethereum_wallet():
        priv = secrets.token_hex(32)
        _private_key = "0x" + priv
        acct = Account.from_key(_private_key)
        return acct.address, _private_key
    
    @staticmethod
    def generate_bitcoin_wallet():
        mnemonic = Mnemonic.generate(language='english')
        wallet = Wallet.create("my_wallet", witness_type="segwit", keys=mnemonic, network="testnet")
        key = wallet.get_key()
        address = key.address
        private_key = key.wif

        return address, private_key

    @staticmethod
    def generate_solana_wallet():
        pass


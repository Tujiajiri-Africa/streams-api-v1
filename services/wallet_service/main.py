from py_singleton import singleton
import os
import secrets
from eth_account import Account

@singleton
class WalletService(object):
    @staticmethod
    def generate_etherem_wallet():
        priv = secrets.token_hex(32)
        _private_key = "0x" + priv
        acct = Account.from_key(_private_key)
        return acct.address, _private_key
    
    @staticmethod
    def generate_bitcoin_wallet():
        pass

    @staticmethod
    def generate_solana_wallet():
        pass


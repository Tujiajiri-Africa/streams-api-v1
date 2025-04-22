from py_singleton import singleton
import os
import secrets
from eth_account import Account
from bitcoinlib.wallets import Wallet
from bitcoinlib.mnemonic import Mnemonic 
from flask import Flask, request, jsonify

from dotenv import load_dotenv

load_dotenv()

@singleton
class WalletService(object):
    def __init__(self):
        pass

    @staticmethod
    def generate_ethereum_wallet():
        priv = secrets.token_hex(32)
        _private_key = "0x" + priv
        acct = Account.from_key(_private_key)

        return acct.address, _private_key
    
    @staticmethod
    def generate_bitcoin_wallet(wallet_name):

        #mnemonic = bitcoinlib.mnemonic.Mnemonic.generate(strength=128, add_checksum=True)
        wallet = Wallet.create(wallet_name, witness_type="segwit", network="bitcoin") #keys=mnemonic
        key = wallet.get_key()
        address = key.address
        private_key = key.wif

        return address, private_key

    @staticmethod
    def generate_solana_wallet():
        pass

    @staticmethod
    def send_cusd_from_escrow(amount):
        try:
            amount = request.args.get['amount']
            recipient = request.args.get['recipient'];
            if amount is None:
                return jsonify({
                    'status' : False,
                    'status_code': 400,
                    'message': "Amount is missing",
                    'data': ""
                })
            
            if recipient is None:
                return jsonify({
                    'status' : False,
                    'status_code': 400,
                    'message': "Recipient address is missing",
                    'data': ""
                })
        except:
            pass




kava_evm_testnet_stream_v4_abi = [
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "_protocolManager",
				"type": "address"
			},
			{
				"internalType": "address",
				"name": "_rewardEscrow",
				"type": "address"
			}
		],
		"stateMutability": "nonpayable",
		"type": "constructor"
	},
	{
		"inputs": [],
		"name": "ASSET_BLACKLISTED",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "DEPOSITS_NOT_ACTIVE",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "DEPOSIT_FEE_OVERCHARGE",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "EXCESS_WITHDRAWAL_DISALLOWED",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "INSUFFICIENT_BALANCE",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "INVALID_ADDRESS_FOR_FEE_RECEIVER_ROLE",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "INVALID_ADDRESS_FOR_MANAGER_ROLE",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "INVALID_ASSET",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "INVALID_COUNT_FOR_MULTIPLE_ACTIONS",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "INVALID_RECIPIENT",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "INVALID_START_TIME",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "INVALID_STOP_TIME",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "NOT_APPROVED_REWARDS_MANAGER",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "NOT_AUTHORIZED_SENDER_OR_RECIPIENT",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "REWARD_ESCROW_ALREADY_ACTIVE",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "STREAM_CANCELLED",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "STREAM_DEPLETED",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "STREAM_NOT_ACTIVE",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "UNAUTHORIZED_PROTOCOL_ACTION",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "UNAUTHORIZED_RECIPIENT",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "UNAUTHORIZED_SENDER",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "UNWANTED_NATIVE_DEPOSIT",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "WITHDRAWAL_FEE_OVERCHARGE",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "ZERO_ADDRESS_DISALLOWED",
		"type": "error"
	},
	{
		"inputs": [],
		"name": "ZERO_AMOUNT_DISALLOWED",
		"type": "error"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "approvedAccount",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "bool",
				"name": "isApproved",
				"type": "bool"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogApproveRewardManager",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "streamId",
				"type": "uint256"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogCancelStream",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "creator",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "streamId",
				"type": "uint256"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "depositedAmount",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "protocolFee",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogCreateStream",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "user",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "amount",
				"type": "uint256"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogDeposit",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "origin",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "amount",
				"type": "uint256"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogDepositNativeToken",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "account",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogExcludeFromPrototocolFee",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "user",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "destination",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "contract IERC20",
				"name": "asset",
				"type": "address"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "feeAmount",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "bool",
				"name": "isIsDepositFee",
				"type": "bool"
			}
		],
		"name": "LogFundProtocolFee",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "account",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogIncludeInProtocolFee",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "bool",
				"name": "isProtocolPaused",
				"type": "bool"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogSetProtocolPauseStatus",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "bool",
				"name": "isProtocolDepositFeeActive",
				"type": "bool"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogUpdateFeeStatus",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "newDepositFee",
				"type": "uint256"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "newWithdrawalFee",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogUpdateProtocolFeeParams",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "prevProtocolFeeReciever",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "newProtocolFeeReciever",
				"type": "address"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogUpdateProtocolFeeReceiver",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "prevProtocolManager",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "newProtocolManager",
				"type": "address"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogUpdateProtocolManager",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "sender",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "streamId",
				"type": "uint256"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "addedAmount",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "extendedStopTime",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogUpdateStream",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "updatedRecipient",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "streamId",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogUpdateStreamRecipient",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "updatedSender",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "streamId",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogUpdateStreamSender",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "destination",
				"type": "address"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "streamId",
				"type": "uint256"
			},
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "amount",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "LogWithdraw",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "prevProtocolManager",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "newProtocolManager",
				"type": "address"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "SetProtocolManager",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "caller",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "prevRewardEscrow",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "newRewardEscrow",
				"type": "address"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "SetRewardEscrow",
		"type": "event"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"name": "activeAssets",
		"outputs": [
			{
				"internalType": "address",
				"name": "",
				"type": "address"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256[]",
				"name": "_streamIds",
				"type": "uint256[]"
			}
		],
		"name": "batchCancel",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address[]",
				"name": "_assets",
				"type": "address[]"
			},
			{
				"internalType": "address[]",
				"name": "_recipients",
				"type": "address[]"
			},
			{
				"internalType": "uint256[]",
				"name": "_amounts",
				"type": "uint256[]"
			},
			{
				"internalType": "uint256[]",
				"name": "_startTimes",
				"type": "uint256[]"
			},
			{
				"internalType": "uint256[]",
				"name": "_stopTimes",
				"type": "uint256[]"
			}
		],
		"name": "batchCreateWithMultipleAssets",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "_asset",
				"type": "address"
			},
			{
				"internalType": "address[]",
				"name": "_recipients",
				"type": "address[]"
			},
			{
				"internalType": "uint256[]",
				"name": "_amounts",
				"type": "uint256[]"
			},
			{
				"internalType": "uint256[]",
				"name": "_startTimes",
				"type": "uint256[]"
			},
			{
				"internalType": "uint256[]",
				"name": "_stopTimes",
				"type": "uint256[]"
			}
		],
		"name": "batchCreateWithSingleAsset",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256[]",
				"name": "_streamIds",
				"type": "uint256[]"
			},
			{
				"internalType": "uint256[]",
				"name": "_amounts",
				"type": "uint256[]"
			}
		],
		"name": "batchWithdraw",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "cancelStream",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "_asset",
				"type": "address"
			},
			{
				"internalType": "address",
				"name": "_recipient",
				"type": "address"
			},
			{
				"internalType": "uint256",
				"name": "_depositAmount",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "_startTime",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "_stopTime",
				"type": "uint256"
			}
		],
		"name": "createStream",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "streamId",
				"type": "uint256"
			}
		],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "getAsset",
		"outputs": [
			{
				"internalType": "contract IERC20",
				"name": "asset",
				"type": "address"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "getProtocolFees",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "protocolFees",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "getRatePerSecond",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "ratePerSecond",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "getRecipientBalance",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "recipientBalance",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "getRemainingBalance",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "remainingBalance",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "getSenderBalance",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "senderBalance",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "getStartTime",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "startTime",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "getStatus",
		"outputs": [
			{
				"components": [
					{
						"internalType": "bool",
						"name": "isCancelled",
						"type": "bool"
					},
					{
						"internalType": "bool",
						"name": "isDepleted",
						"type": "bool"
					}
				],
				"internalType": "struct StreamManager.StreamStatus",
				"name": "status",
				"type": "tuple"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "getStopTime",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "stopTime",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "getStream",
		"outputs": [
			{
				"internalType": "address",
				"name": "sender",
				"type": "address"
			},
			{
				"internalType": "address",
				"name": "recipient",
				"type": "address"
			},
			{
				"internalType": "contract IERC20",
				"name": "asset",
				"type": "address"
			},
			{
				"internalType": "uint256",
				"name": "createdAt",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "startTime",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "stopTime",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "depositedAmount",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "withdrawnAmount",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "remainingBalance",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "protocolFeeAmount",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "streamId",
				"type": "uint256"
			},
			{
				"components": [
					{
						"internalType": "bool",
						"name": "isCancelled",
						"type": "bool"
					},
					{
						"internalType": "bool",
						"name": "isDepleted",
						"type": "bool"
					}
				],
				"internalType": "struct StreamManager.StreamStatus",
				"name": "status",
				"type": "tuple"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "getStreamDeposit",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "deposit",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "getTotalAmountStreamed",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "totalAmountStreamed",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			}
		],
		"name": "getWithdrawnAmount",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "withdrawnAmount",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "protocolManager",
		"outputs": [
			{
				"internalType": "contract IProtocolManager",
				"name": "",
				"type": "address"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "rewardEscrow",
		"outputs": [
			{
				"internalType": "contract IRewardEscrow",
				"name": "",
				"type": "address"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "_additionalAmount",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "_extendedStopTime",
				"type": "uint256"
			}
		],
		"name": "topUpStream",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "totalActiveAssets",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "",
				"type": "address"
			},
			{
				"internalType": "contract IERC20",
				"name": "",
				"type": "address"
			}
		],
		"name": "totalDepositByUserPerAsset",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "",
				"type": "address"
			},
			{
				"internalType": "contract IERC20",
				"name": "",
				"type": "address"
			}
		],
		"name": "totalFeesByUserPerAsset",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "contract IERC20",
				"name": "",
				"type": "address"
			}
		],
		"name": "totalLiquidityPerAsset",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "contract IERC20",
				"name": "",
				"type": "address"
			}
		],
		"name": "totalProtocolFeesByAsset",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "totalStreamingUsers",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "",
				"type": "address"
			}
		],
		"name": "totalStreamsByUser",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "_newProtocolManager",
				"type": "address"
			}
		],
		"name": "updateProtocolManager",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "_newRewardEscrow",
				"type": "address"
			}
		],
		"name": "updateRewardEscrow",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			},
			{
				"internalType": "address",
				"name": "_newRecipient",
				"type": "address"
			}
		],
		"name": "updateStreamRecipient",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			},
			{
				"internalType": "address",
				"name": "_newSender",
				"type": "address"
			}
		],
		"name": "updateStreamSender",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "",
				"type": "address"
			},
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"name": "userPaymentStreams",
		"outputs": [
			{
				"internalType": "address",
				"name": "sender",
				"type": "address"
			},
			{
				"internalType": "address",
				"name": "recipient",
				"type": "address"
			},
			{
				"internalType": "contract IERC20",
				"name": "asset",
				"type": "address"
			},
			{
				"internalType": "uint256",
				"name": "createdAt",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "startTime",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "stopTime",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "depositedAmount",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "withdrawnAmount",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "remainingBalance",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "protocolFeeAmount",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "streamId",
				"type": "uint256"
			},
			{
				"components": [
					{
						"internalType": "bool",
						"name": "isCancelled",
						"type": "bool"
					},
					{
						"internalType": "bool",
						"name": "isDepleted",
						"type": "bool"
					}
				],
				"internalType": "struct StreamManager.StreamStatus",
				"name": "status",
				"type": "tuple"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_streamId",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "_withdrawalAmount",
				"type": "uint256"
			}
		],
		"name": "withdrawFromStream",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	}
]
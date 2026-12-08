# testnet-only vesting schedule template
# paper/testnet, no mainnet, no keys, no live
def generate_vesting(total, cliff, duration):
    return {"total": total, "cliff": cliff, "duration": duration, "chain": "testnet"}

if __name__ == "__main__":
    print(generate_vesting(1000, 30, 365))

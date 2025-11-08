import re

class CryptoExtractor:
    PATTERNS = {
        "Bitcoin (BTC)": r"\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b",
        "Ethereum (ETH)": r"\b0x[a-fA-F0-9]{40}\b",
        "Solana (SOL)": r"\b[1-9A-HJ-NP-Za-km-z]{32,44}\b",
        "Tron (TRX)": r"\bT[A-Za-z1-9]{33}\b",
        "Dogecoin (DOGE)": r"\bD[5-9A-HJ-NP-U][1-9A-HJ-NP-Za-km-z]{32}\b",
        "Litecoin (LTC)": r"\b[LM][a-km-zA-HJ-NP-Z1-9]{26,33}\b",
        "Ripple (XRP)": r"\br[a-zA-Z0-9]{24,34}\b",
        "Cardano (ADA)": r"\baddr1[a-z0-9]{58}\b",
        "Polkadot (DOT)": r"\b1[0-9a-zA-Z]{47}\b",
        "Monero (XMR)": r"\b4[0-9AB][1-9A-HJ-NP-Za-km-z]{93}\b",
        "Binance (BNB)": r"\bbnb1[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{38}\b",
        "Polygon (MATIC)": r"\b0x[a-fA-F0-9]{40}\b",
        "Avalanche (AVAX)": r"\bX-avax1[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{38}\b",
        "Криптовалюты (упоминания)": r"\b(bitcoin|btc|ethereum|eth|bnb|usdt|tether|tron|trx|monero|xmr|solana|sol|dogecoin|doge|litecoin|ltc|ripple|xrp|cardano|ada|polkadot|dot|avalanche|avax|chainlink|link|uniswap|uni|polygon|matic|stellar|xlm|cosmos|atom|algorand|algo|vechain|vet|filecoin|fil|hedera|hbar|near|elrond|egld|fantom|ftm|aptos|apt|optimism|op|arbitrum|arb|wallet|seed|mnemonic|private\s+key)\b",
        "Seed-фразы (BIP39)": r"\b(?:[a-z]{3,}\s){11,23}[a-z]{3,}\b",
    }
    
    @classmethod
    def extract(cls, content):
        results = []
        for name, pattern in cls.PATTERNS.items():
            matches = re.finditer(pattern, content, re.IGNORECASE | re.DOTALL)
            for match in matches:
                results.append({
                    'type': name,
                    'value': match.group(0),
                    'category': 'Криптовалюта' if 'Seed' not in name else 'Seed-фразы'
                })
        return results

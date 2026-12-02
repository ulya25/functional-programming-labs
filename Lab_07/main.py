from pathlib import Path

from core import process_transactions
from models import TransactionRank

RATES = {"UAH": 1.0, "USD": 40.0, "EUR": 43.0}


def main() -> None:
    base = Path(__file__).parent
    for name in ("sample_data.json", "sample_data.csv"):
        top, stats = process_transactions(base / name, rates=RATES, target="UAH", top=3)
        print(f"\n== {name} ==")
        for t in top:
            print(f"  #{t['id']} {t['type']:<10} {t['amount']:>10.2f} {t['currency']}")
        print(
            f"  count={stats['count']:.0f} total={stats['total']:.2f}"
            f" average={stats['average']:.2f}"
        )
        best = max(TransactionRank.from_transaction(t) for t in top)
        print("  max за TransactionRank:", best)


if __name__ == "__main__":
    main()

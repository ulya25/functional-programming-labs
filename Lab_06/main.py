from closures import make_id_generator
from decorators import idempotent, retries, timed

ledger: list[tuple[str, int]] = []
state = {"calls": 0}
new_txn_id = make_id_generator("txn")


def payment_key(key: str, amount: int) -> str:
    return key


@timed("payment")
@retries(
    attempts=3,
    exceptions=(TimeoutError,),
    delay=0.01,
    backoff=2.0,
    logger=print,
)
@idempotent(payment_key)
def send_payment(key: str, amount: int) -> str:
    state["calls"] += 1
    if state["calls"] < 3:
        raise TimeoutError("network is down")
    ledger.append((key, amount))
    return new_txn_id()


def main() -> None:
    print("Перший виклик (дві невдачі, третя спроба вдала):")
    print("результат:", send_payment("pay-1", 100))
    print("\nПовтор із тим самим ключем (операція не виконується вдруге):")
    print("результат:", send_payment("pay-1", 100))
    print("\nреальних спроб виконання:", state["calls"])
    print("записів у реєстрі:", ledger)


if __name__ == "__main__":
    main()

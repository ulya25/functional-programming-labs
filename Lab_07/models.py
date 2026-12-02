from functools import total_ordering
from typing import TypedDict


class Transaction(TypedDict):
    id: int
    type: str
    amount: float
    currency: str
    status: str


@total_ordering
class TransactionRank:
    """Порядок транзакцій: за сумою, потім за id."""

    __slots__ = ("amount", "id")

    def __init__(self, id: int, amount: float) -> None:
        self.id = id
        self.amount = amount

    @classmethod
    def from_transaction(cls, t: Transaction) -> "TransactionRank":
        return cls(t["id"], t["amount"])

    def _key(self) -> tuple[float, int]:
        return (self.amount, self.id)

    def __repr__(self) -> str:
        return f"TransactionRank(id={self.id}, amount={self.amount})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, TransactionRank):
            return NotImplemented
        return self._key() == other._key()

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, TransactionRank):
            return NotImplemented
        return self._key() < other._key()

    def __hash__(self) -> int:
        return hash(self._key())

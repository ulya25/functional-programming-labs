from streams import (
    chunked,
    naturals,
    running_batch_totals,
    select_batches,
    sliding_window,
    take,
)


def main() -> None:
    print("chunked([1..5], 2):", list(chunked([1, 2, 3, 4, 5], 2)))
    print("перші 3 пакети по 4:", take(3, chunked(naturals(), 4)))
    print("пропустити 2 пакети, взяти 3:", select_batches(naturals(), 4, 2, 3))
    batches = take(5, chunked(naturals(), 3))
    print("накопичувальні суми пакетів:", list(running_batch_totals(batches)))
    print("вікна по 3:", take(4, sliding_window(naturals(), 3)))


if __name__ == "__main__":
    main()

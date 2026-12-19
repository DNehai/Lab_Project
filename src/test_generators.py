import pytest
from guess_data import (over_guesses, under_guesses, distances, describe_guesses,
                        available_hints, hint_names)


@pytest.fixture
def history():
    return [10, 60, 30, 80, 50, 49]


@pytest.mark.parametrize("guesses, secret, expected", [
    ([10, 60, 80, 50], 50, [60, 80]),
    ([1, 2, 3], 50, []),
    ([70, 90], 50, [70, 90]),
    ([], 50, []),
])
def test_over_guesses_param(guesses, secret, expected):
    assert over_guesses(guesses, secret) == expected


@pytest.mark.parametrize("guesses, secret, expected", [
    ([10, 60, 80, 50], 50, [10]),
    ([1, 2, 3], 50, [1, 2, 3]),
    ([70, 90], 50, []),
    ([0, 49, 50], 50, [0, 49]),
    ([], 50, []),
])
def test_under_guesses(guesses, secret, expected):
    assert under_guesses(guesses, secret) == expected


@pytest.mark.parametrize("secret", [1, 30, 50, 60, 100])
def test_over_and_under_split_guesses(history, secret):
    over = over_guesses(history, secret)
    under = under_guesses(history, secret)
    assert all([g > secret for g in over])
    assert all([g < secret for g in under])
    assert set(over).isdisjoint(under)
    assert len(over) + len(under) + history.count(secret) == len(history)


def test_over_and_under_keep_order(history):
    assert over_guesses(history, 50) == [60, 80]
    assert under_guesses(history, 50) == [10, 30, 49]


@pytest.mark.parametrize("guesses, secret, expected", [
    ([10, 60, 50], 50, [40, 10, 0]),
    ([], 50, []),
])
def test_distances_param(guesses, secret, expected):
    assert distances(guesses, secret) == expected


@pytest.mark.parametrize("guesses, secret, expected", [
    ([10, 60, 50], 50, ["Попытка 1: 10 — меньше", "Попытка 2: 60 — больше", "Попытка 3: 50 — угадано"]),
    ([7], 3, ["Попытка 1: 7 — больше"]),
    ([], 50, []),
])
def test_describe_guesses(guesses, secret, expected):
    result = describe_guesses(guesses, secret)
    assert result == expected
    assert len(result) == len(guesses)


ALL_HINTS = [hint_names[k] for k in (1, 2, 3, 4, 5)]
NO_COMPARE = [hint_names[k] for k in (1, 2, 3, 5)]


@pytest.mark.parametrize("secret, guess, expected", [
    (50, None, NO_COMPARE),    #попыток ещё не было
    (50, 10, ALL_HINTS),
    (50, 0, NO_COMPARE),       #деление на ноль невозможно
    (50, 100, NO_COMPARE),     #ровно в 2 раза больше
    (50, 25, NO_COMPARE),      #ровно в 2 раза меньше
    (0, 10, NO_COMPARE),
])
def test_available_hints(secret, guess, expected):
    assert available_hints(secret, guess) == expected

import pytest
from models import SecretNumber, RangeSecretNumber, Attempt, BIGGER, SMALLER, GUESSED


@pytest.fixture
def secret():
    return SecretNumber(50)


@pytest.fixture
def range_secret():
    return RangeSecretNumber(50, 1, 100)


@pytest.mark.parametrize("guess, expected", [
    (50, "угадал"),
    (10, "меньше"),
    (49, "меньше"),
    (51, "больше"),
    (99, "больше"),
])
def test_secret_number_check(secret, guess, expected):
    assert secret.check(guess) == expected

@pytest.mark.parametrize("secret_obj, guess, expected", [
    (SecretNumber(50), 10, "меньше"),
    (RangeSecretNumber(50, 1, 100), 10, "меньше, холодно"),
    (SecretNumber(50), 45, "меньше"),
    (RangeSecretNumber(50, 1, 100), 45, "меньше, горячо"),
    (SecretNumber(50), 59, "больше"),
    (RangeSecretNumber(50, 1, 100), 59, "больше, горячо"),
    (RangeSecretNumber(50, 1, 100), 60, "больше, холодно"),
    (SecretNumber(50), 50, "угадал"),
    (RangeSecretNumber(50, 1, 100), 50, "угадал"),
])
def test_check_polymorphism(secret_obj, guess, expected):
    assert secret_obj.check(guess) == expected

def test_inheritance():
    assert issubclass(RangeSecretNumber, SecretNumber)
    assert isinstance(RangeSecretNumber(5, 1, 10), SecretNumber)

def test_polymorphic_loop_over_different_classes():
    results = [s.check(10) for s in (SecretNumber(50), RangeSecretNumber(50, 1, 100))]
    assert results[0] != results[1]
    assert all([r.startswith(SMALLER) for r in results])

def test_value_is_read_only(secret, range_secret):
    assert secret.value == 50
    assert range_secret.value == 50
    with pytest.raises(AttributeError):
        secret.value = 7
    with pytest.raises(AttributeError):
        range_secret.lo = 7

@pytest.mark.parametrize("bad", ["5", 5.5, None, True])
def test_secret_number_rejects_non_int(bad):
    with pytest.raises(TypeError):
        SecretNumber(bad)

@pytest.mark.parametrize("bad", ["5", 5.5, None])
def test_check_rejects_non_int(secret, bad):
    with pytest.raises(TypeError):
        secret.check(bad)

@pytest.mark.parametrize("value, lo, hi", [(200, 1, 100), (0, 1, 100), (5, 10, 1)])
def test_range_secret_number_rejects_bad_range(value, lo, hi):
    with pytest.raises(ValueError):
        RangeSecretNumber(value, lo, hi)

@pytest.mark.parametrize("lo, hi, expected", [(1, 100, 9), (1, 1000, 99), (1, 5, 1), (7, 7, 1)])
def test_hot_distance(lo, hi, expected):
    assert RangeSecretNumber(lo, lo, hi).hot_distance == expected

def test_secret_number_str_and_repr(secret, range_secret):
    assert str(secret) == "Загаданное число: 50"
    assert repr(secret) == "SecretNumber(50)"
    assert str(range_secret) == "Загаданное число: 50 (диапазон 1–100)"
    assert repr(range_secret) == "RangeSecretNumber(50, 1, 100)"

def test_to_dict(secret, range_secret):
    assert secret.to_dict() == {"secret": 50}
    assert range_secret.to_dict() == {"secret": 50, "range": [1, 100]}

@pytest.mark.parametrize("number, result, expected", [
    (10, "меньше", "10 — меньше"),
    (42, "угадал", "42 — угадал"),
    (60, "больше, горячо", "60 — больше, горячо"),
])
def test_attempt_str(number, result, expected):
    assert str(Attempt(number, result)) == expected

def test_attempt_repr():
    assert repr(Attempt(10, "меньше")) == "Attempt(10, 'меньше')"

def test_attempt_is_read_only():
    attempt = Attempt(10, SMALLER)
    assert attempt.number == 10
    assert attempt.result == SMALLER
    with pytest.raises(AttributeError):
        attempt.number = 5
    with pytest.raises(AttributeError):
        attempt.result = BIGGER

@pytest.mark.parametrize("result, correct, bigger, smaller", [
    (GUESSED, True, False, False),
    (BIGGER, False, True, False),
    ("больше, горячо", False, True, False),
    (SMALLER, False, False, True),
    ("меньше, холодно", False, False, True),
])

def test_attempt_flags(result, correct, bigger, smaller):
    attempt = Attempt(1, result)
    assert attempt.is_correct is correct
    assert attempt.is_bigger is bigger
    assert attempt.is_smaller is smaller

def test_attempt_eq_lt_and_sorting():
    assert Attempt(5, SMALLER) == Attempt(5, SMALLER)
    assert Attempt(5, SMALLER) != Attempt(5, BIGGER)
    assert Attempt(5, SMALLER) != 5
    assert Attempt(3, SMALLER) < Attempt(7, SMALLER)
    assert sorted([Attempt(7, BIGGER), Attempt(3, SMALLER)]) == [Attempt(3, SMALLER), Attempt(7, BIGGER)]
    assert len({Attempt(5, SMALLER), Attempt(5, SMALLER)}) == 1

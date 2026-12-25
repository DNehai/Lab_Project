import json
import pytest
from game import Game, HINTS, HINT_NAMES
from models import SecretNumber, RangeSecretNumber, Attempt
from save_load import SaveManager


@pytest.fixture
def save_manager(tmp_path):
    return SaveManager(tmp_path / "guess_save.json")


@pytest.fixture
def game(save_manager):
    return Game(SecretNumber(50), save_manager)


def feed(monkeypatch, answers):
    #Подставляем заранее заготовленные ответы вместо input()
    it = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(it))


# ---------- Логика игры ----------

def test_make_guess_returns_attempt_and_updates_state(game):
    attempt = game.make_guess(10)
    assert isinstance(attempt, Attempt)
    assert str(attempt) == "10 — меньше"
    assert game.attempts_count == 1
    assert game.used_numbers == {10}
    assert game.wins == 0


def test_correct_guess_increments_wins(game):
    assert game.make_guess(50).is_correct
    assert game.wins == 1


def test_duplicate_guess_raises(game):
    game.make_guess(10)
    with pytest.raises(ValueError):
        game.make_guess(10)
    assert game.attempts_count == 1


def test_internal_structures_are_protected(game):
    game.make_guess(10)
    assert isinstance(game.attempts, tuple)
    assert isinstance(game.used_numbers, frozenset)
    with pytest.raises(AttributeError):
        game.attempts.append(Attempt(1, "меньше"))
    with pytest.raises(AttributeError):
        game.wins = 100
    with pytest.raises(AttributeError):
        game.hints_left = 100


def test_game_works_with_both_secret_classes(save_manager):
    plain = Game(SecretNumber(50), save_manager)
    hot_cold = Game(RangeSecretNumber(50, 1, 100), save_manager)
    assert plain.make_guess(10).result == "меньше"
    assert hot_cold.make_guess(10).result == "меньше, холодно"


GUESSES = [10, 60, 30, 80, 50, 49]


@pytest.mark.parametrize("secret_value, bigger, smaller", [
    (50, [60, 80], [10, 30, 49]),
    (1, [10, 60, 30, 80, 50, 49], []),
    (100, [], [10, 60, 30, 80, 50, 49]),
    (60, [80], [10, 30, 50, 49]),
])
def test_bigger_and_smaller_attempts_split(save_manager, secret_value, bigger, smaller):
    game = Game(SecretNumber(secret_value), save_manager)
    for g in GUESSES:
        game.make_guess(g)
    assert game.bigger_attempts() == bigger
    assert game.smaller_attempts() == smaller
    assert set(game.bigger_attempts()).isdisjoint(game.smaller_attempts())
    assert len(bigger) + len(smaller) + GUESSES.count(secret_value) == len(GUESSES)


def test_bigger_and_smaller_work_for_range_secret(save_manager):
    game = Game(RangeSecretNumber(50, 1, 100), save_manager)
    for g in (10, 60, 45):
        game.make_guess(g)
    assert game.bigger_attempts() == [60]
    assert game.smaller_attempts() == [10, 45]


def test_describe_attempts_and_distances(game):
    for g in (10, 60, 50):
        game.make_guess(g)
    assert game.describe_attempts() == ["Попытка 1: 10 — меньше", "Попытка 2: 60 — больше", "Попытка 3: 50 — угадал"]
    assert game.distances() == [40, 10, 0]
    assert game.numbers() == [10, 60, 50]


def test_empty_history_generators(game):
    assert game.bigger_attempts() == []
    assert game.smaller_attempts() == []
    assert game.describe_attempts() == []
    assert game.distances() == []


ALL_HINTS = [HINT_NAMES[k] for k in (1, 2, 3, 4, 5)]
NO_COMPARE = [HINT_NAMES[k] for k in (1, 2, 3, 5)]


@pytest.mark.parametrize("guess, expected", [
    (None, NO_COMPARE),
    (10, ALL_HINTS),
    (0, NO_COMPARE),
    (100, NO_COMPARE),
    (25, NO_COMPARE),
])
def test_available_hints(game, guess, expected):
    if guess is not None:
        game.make_guess(guess)
    assert game.available_hints() == expected


@pytest.mark.parametrize("secret, guess, dice, expected", [
    (42, None, 1, HINTS["even"]),
    (7, None, 1, HINTS["odd"]),
    (49, None, 2, HINTS["square"]),
    (50, None, 2, HINTS["not_square"]),
    (123, None, 3, HINTS["sum"].format(6)),
    (10, 15, 4, HINTS["bigger_lt2"]),
    (10, 30, 4, HINTS["bigger_gt2"]),
    (30, 20, 4, HINTS["smaller_lt2"]),
    (30, 10, 4, HINTS["smaller_gt2"]),
    (50, None, 4, HINTS["range"].format(40, 60)),
    (50, None, 5, HINTS["range"].format(40, 60)),
])
def test_hint(save_manager, secret, guess, dice, expected):
    game = Game(SecretNumber(secret), save_manager)
    if guess is not None:
        game.make_guess(guess)
    assert game.hint(dice=dice) == expected


def test_hints_run_out(game):
    for _ in range(3):
        game.hint(dice=5)
    assert game.hints_left == 0
    with pytest.raises(RuntimeError):
        game.hint(dice=5)


def test_new_game_resets_state_but_keeps_wins(game):
    game.make_guess(50)
    game.hint(dice=5)
    game.new_game(5, 5)
    assert game.secret.value == 5
    assert game.attempts_count == 0
    assert game.used_numbers == frozenset()
    assert game.hints_left == 3
    assert game.wins == 1


@pytest.mark.parametrize("hot_cold, expected_class", [(False, SecretNumber), (True, RangeSecretNumber)])
def test_new_game_chooses_class(game, hot_cold, expected_class):
    game.new_game(1, 10, hot_cold)
    assert type(game.secret) is expected_class
    assert 1 <= game.secret.value <= 10


def test_new_game_swaps_bounds(game):
    game.new_game(20, 10, True)
    assert (game.secret.lo, game.secret.hi) == (10, 20)


def test_game_str(game):
    game.make_guess(50)
    assert str(game) == "Игра: попыток 1, подсказок 3, побед 1"


# ---------- Сохранение и загрузка ----------

@pytest.mark.parametrize("secret", [SecretNumber(42), RangeSecretNumber(42, 1, 100)])
def test_save_and_load_roundtrip(save_manager, secret):
    game = Game(secret, save_manager)
    game.make_guess(10)
    game.make_guess(60)
    game.hint(dice=5)
    game.save()

    loaded = Game(SecretNumber(1), save_manager)
    loaded.load()
    assert type(loaded.secret) is type(secret)
    assert loaded.secret.value == 42
    assert loaded.numbers() == [10, 60]
    assert [a.result for a in loaded.attempts] == [a.result for a in game.attempts]
    assert loaded.used_numbers == {10, 60}
    assert loaded.hints_left == 2
    assert loaded.wins == 0


def test_load_broken_json_raises_and_keeps_state(save_manager):
    save_manager.path.write_text("{oops", encoding="utf-8")
    game = Game(SecretNumber(50), save_manager)
    game.make_guess(10)
    with pytest.raises(json.JSONDecodeError):
        game.load()
    assert game.numbers() == [10]


def test_load_inconsistent_range_raises(save_manager):
    state = {"secret": 500, "guesses": [], "stats": {"attempts": 0, "hints_left": 3, "wins": 0}, "range": [1, 100]}
    save_manager.save(state)
    game = Game(SecretNumber(50), save_manager)
    with pytest.raises(ValueError):
        game.load()
    assert game.secret.value == 50


def test_load_old_format_from_lab5(save_manager):
    state = {"secret": 33, "guesses": [1, 99], "stats": {"attempts": 2, "hints_left": 1, "wins": 3}}
    save_manager.save(state)
    game = Game(RangeSecretNumber(5, 1, 10), save_manager)
    game.load()
    assert type(game.secret) is SecretNumber
    assert game.wins == 3 and game.hints_left == 1


# ---------- Консольный цикл ----------

def test_run_win_and_exit(monkeypatch, capsys, game):
    feed(monkeypatch, ["1", "10", "1", "50", "0"])
    game.run()
    out = capsys.readouterr().out
    assert "Победа" in out
    assert "История попыток" in out
    assert game.wins == 1


def test_run_invalid_input(monkeypatch, capsys, game):
    feed(monkeypatch, ["1", "abc", "qwerty", "4"])
    game.run()
    out = capsys.readouterr().out
    assert "целое число" in out
    assert "Такой команды нет" in out
    assert "Загаданное число: 50" in out


def test_run_duplicate_guess(monkeypatch, capsys, game):
    feed(monkeypatch, ["1", "10", "guess", "10", "4"])
    game.run()
    assert "уже называли" in capsys.readouterr().out
    assert game.attempts_count == 1


def test_run_hints_exhausted(monkeypatch, capsys, game):
    feed(monkeypatch, ["2", "2", "2", "hint", "4"])
    game.run()
    assert "Подсказки закончились" in capsys.readouterr().out


def test_run_new_game_with_hot_cold(monkeypatch, game):
    feed(monkeypatch, ["3", "5", "5", "1", "4"])
    game.run()
    assert isinstance(game.secret, RangeSecretNumber)
    assert game.secret.value == 5


def test_run_new_game_invalid_bounds(monkeypatch, capsys, game):
    feed(monkeypatch, ["3", "a", "b", "4"])
    game.run()
    assert "целыми числами" in capsys.readouterr().out
    assert game.secret.value == 50


def test_run_save_then_load_restores_saved_state(monkeypatch, capsys, game):
    feed(monkeypatch, ["1", "10", "5", "1", "60", "6", "4"])
    game.run()
    out = capsys.readouterr().out
    assert "Игра сохранена" in out and "Игра загружена" in out
    assert game.numbers() == [10]


def test_run_load_missing_file(monkeypatch, capsys, game):
    feed(monkeypatch, ["6", "4"])
    game.run()
    assert "не найден" in capsys.readouterr().out


def test_run_load_broken_file(monkeypatch, capsys, game, save_manager):
    save_manager.path.write_text("{oops", encoding="utf-8")
    feed(monkeypatch, ["load", "4"])
    game.run()
    assert "повреждён" in capsys.readouterr().out

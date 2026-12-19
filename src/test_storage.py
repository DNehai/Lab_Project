import json
import pytest
from save_load import game_state, save_game, load_game

GOOD_STATS = {"attempts": 1, "hints_left": 3, "wins": 0}


@pytest.fixture
def save_path(tmp_path):
    #Временный путь для файла сохранения
    return tmp_path / "guess_save.json"


@pytest.mark.parametrize("secret, guesses, attempts, hints_left, wins", [
    (42, [10, 60, 42], 3, 2, 1),
    (1, [], 0, 3, 0),
    (100, [5, 50, 75, 90, 99], 5, 0, 4),
    (-7, [0, -20], 2, 1, 0),
])
def test_save_and_load(save_path, secret, guesses, attempts, hints_left, wins):
    state = game_state(secret, guesses, attempts, hints_left, wins)
    save_game(state, save_path)
    assert load_game(save_path) == state


@pytest.mark.parametrize("secret, guesses", [(42, [10, 60]), (7, [])])
def test_saved_file_is_valid_json(save_path, secret, guesses):
    state = game_state(secret, guesses, len(guesses), 3, 0)
    save_game(state, save_path)
    assert json.loads(save_path.read_text(encoding="utf-8")) == state


def test_save_overwrites_old_file(save_path):
    save_game(game_state(10, [1], 1, 3, 0), save_path)
    new_state = game_state(77, [5, 6], 2, 2, 1)
    save_game(new_state, save_path)
    assert load_game(save_path) == new_state


def test_game_state_copies_guesses():
    guesses = [1, 2]
    state = game_state(5, guesses, 2, 3, 0)
    guesses.append(3)
    assert state["guesses"] == [1, 2]
    assert state["stats"] == {"attempts": 2, "hints_left": 3, "wins": 0}


@pytest.mark.parametrize("text", ["{не json", "", '{"secret": 5,'])
def test_load_broken_json(save_path, text):
    save_path.write_text(text, encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        load_game(save_path)


@pytest.mark.parametrize("data", [
    [],
    {"secret": 5},
    {"secret": "5", "guesses": [], "stats": GOOD_STATS},
    {"secret": 5, "guesses": "abc", "stats": GOOD_STATS},
    {"secret": 5, "guesses": [1, "x"], "stats": GOOD_STATS},
    {"secret": 5, "guesses": [], "stats": {"attempts": 1}},
])
def test_load_invalid_structure(save_path, data):
    save_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        load_game(save_path)


def test_load_missing_file(save_path):
    with pytest.raises(FileNotFoundError):
        load_game(save_path)

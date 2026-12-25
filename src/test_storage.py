import json
import pytest
from save_load import SaveManager, SAVE_FILE

GOOD_STATS = {"attempts": 1, "hints_left": 3, "wins": 0}


@pytest.fixture
def save_path(tmp_path):
    #Временный путь для файла сохранения
    return tmp_path / "guess_save.json"


@pytest.fixture
def manager(save_path):
    return SaveManager(save_path)


@pytest.mark.parametrize("state", [
    {"secret": 42, "guesses": [10, 60, 42], "stats": {"attempts": 3, "hints_left": 2, "wins": 1}},
    {"secret": 1, "guesses": [], "stats": {"attempts": 0, "hints_left": 3, "wins": 0}},
    {"secret": 100, "guesses": [5, 50, 75], "stats": {"attempts": 3, "hints_left": 0, "wins": 4}, "range": [1, 100]},
    {"secret": -7, "guesses": [0, -20], "stats": {"attempts": 2, "hints_left": 1, "wins": 0}, "range": [-50, 50]},
])
def test_save_and_load(manager, state):
    manager.save(state)
    assert manager.load() == state


def test_saved_file_is_valid_json(manager, save_path):
    state = {"secret": 42, "guesses": [10, 60], "stats": GOOD_STATS}
    manager.save(state)
    assert json.loads(save_path.read_text(encoding="utf-8")) == state


def test_save_overwrites_old_file(manager):
    manager.save({"secret": 10, "guesses": [1], "stats": GOOD_STATS})
    new_state = {"secret": 77, "guesses": [5, 6], "stats": GOOD_STATS}
    manager.save(new_state)
    assert manager.load() == new_state


def test_exists_and_path(manager, save_path):
    assert manager.path == save_path
    assert manager.exists() is False
    manager.save({"secret": 1, "guesses": [], "stats": GOOD_STATS})
    assert manager.exists() is True


def test_default_path():
    assert SaveManager().path.name == SAVE_FILE == "guess_save.json"


@pytest.mark.parametrize("text", ["{не json", "", '{"secret": 5,'])
def test_load_broken_json(manager, save_path, text):
    save_path.write_text(text, encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        manager.load()


@pytest.mark.parametrize("data", [
    [],
    {"secret": 5},
    {"secret": "5", "guesses": [], "stats": GOOD_STATS},
    {"secret": 5, "guesses": "abc", "stats": GOOD_STATS},
    {"secret": 5, "guesses": [1, "x"], "stats": GOOD_STATS},
    {"secret": 5, "guesses": [], "stats": {"attempts": 1}},
    {"secret": 5, "guesses": [], "stats": {"attempts": 1, "hints_left": "3", "wins": 0}},
    {"secret": 5, "guesses": [], "stats": GOOD_STATS, "range": [1]},
    {"secret": 5, "guesses": [], "stats": GOOD_STATS, "range": "1-10"},
])
def test_load_invalid_structure(manager, save_path, data):
    save_path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        manager.load()


def test_load_missing_file(manager):
    with pytest.raises(FileNotFoundError):
        manager.load()

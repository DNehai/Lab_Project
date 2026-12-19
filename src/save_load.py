import json

SAVE_FILE = "guess_save.json"

def game_state(secret, guesses, attempts, hints_left, wins):
    return {
        "secret": secret,
        "guesses": list(guesses),
        "stats": {"attempts": attempts, "hints_left": hints_left, "wins": wins},
    }

def save_game(state, path=SAVE_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=4)

def load_game(path=SAVE_FILE):
    with open(path, "r", encoding="utf-8") as f:
        state = json.load(f)
    if not isinstance(state, dict) or not {"secret", "guesses", "stats"} <= state.keys():
        raise ValueError("В файле сохранения нет нужных данных")
    if not isinstance(state["secret"], int):
        raise ValueError("Секретное число должно быть целым")
    if not isinstance(state["guesses"], list) or not all([isinstance(g, int) for g in state["guesses"]]):
        raise ValueError("Попытки должны быть списком целых чисел")
    if not isinstance(state["stats"], dict) or not {"attempts", "hints_left", "wins"} <= state["stats"].keys():
        raise ValueError("Статистика сохранена некорректно")
    return state

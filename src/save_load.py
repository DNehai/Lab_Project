import json
from pathlib import Path

SAVE_FILE = "guess_save.json"   #Файл, в который сохраняется состояние игры


class SaveManager:
    #Хранилище: сохранение и загрузка состояния игры в JSON.
    def __init__(self, path=SAVE_FILE):
        self._path = Path(path)

    @property
    def path(self):
        return self._path

    def exists(self):
        return self._path.exists()

    def save(self, state):
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=4)

    def load(self):
        with open(self._path, "r", encoding="utf-8") as f:
            state = json.load(f)
        self._validate(state)
        return state

    @staticmethod
    def _is_int(value):
        return isinstance(value, int) and not isinstance(value, bool)

    def _validate(self, state):
        if not isinstance(state, dict) or not {"secret", "guesses", "stats"} <= state.keys():
            raise ValueError("В файле сохранения нет нужных данных")
        if not self._is_int(state["secret"]):
            raise ValueError("Секретное число должно быть целым")
        if not isinstance(state["guesses"], list) or not all([self._is_int(g) for g in state["guesses"]]):
            raise ValueError("Попытки должны быть списком целых чисел")
        stats = state["stats"]
        if not isinstance(stats, dict) or not {"attempts", "hints_left", "wins"} <= stats.keys():
            raise ValueError("Статистика сохранена некорректно")
        if not all([self._is_int(v) for v in stats.values()]):
            raise ValueError("Статистика должна состоять из целых чисел")
        if "range" in state:
            rng = state["range"]
            if not isinstance(rng, list) or len(rng) != 2 or not all([self._is_int(x) for x in rng]):
                raise ValueError("Диапазон должен быть списком из двух целых чисел")

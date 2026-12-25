import random
from models import SecretNumber, RangeSecretNumber, Attempt
from save_load import SaveManager

HINTS_PER_GAME = 3   #Кол-во подсказок в одной игре

#Словарь с текстами подсказок
HINTS = {
    "even": "Число чётное.",
    "odd": "Число нечётное.",
    "square": "Число является квадратом другого числа.",
    "not_square": "Число не является квадратом другого числа.",
    "sum": "Сумма цифр загаданного числа равна {}",
    "range": "Число находится в диапазоне от {} до {}",
    "bigger_lt2": "Последнее число, которое вы ввели, менее чем в 2 раза больше загаданного числа.",
    "bigger_gt2": "Последнее число, которое вы ввели, более чем в 2 раза больше загаданного числа.",
    "smaller_lt2": "Последнее число, которое вы ввели, менее чем в 2 раза меньше загаданного числа.",
    "smaller_gt2": "Последнее число, которое вы ввели, более чем в 2 раза меньше загаданного числа.",
}

#Названия видов подсказок: номер броска кубика в название
HINT_NAMES = {
    1: "чётность числа",
    2: "квадрат другого числа",
    3: "сумма цифр",
    4: "сравнение с последней попыткой",
    5: "диапазон",
}

MENU = '''1.Отгадать число(guess)
2.Подсказка(hint)
3.Загадать новое число(new)
4.Завершить игру(exit)
5.Сохранить игру(save)
6.Загрузить игру(load)'''


class Game:
    #Игра: хранит загаданное число, историю попыток, подсказки, статистику и содержит главный цикл
    def __init__(self, secret=None, save_manager=None):
        self._secret = secret if secret is not None else SecretNumber(random.randint(1, 100))
        self._save_manager = save_manager if save_manager is not None else SaveManager()
        self._attempts = []         #Список попыток (объекты Attempt)
        self._used = set()          #Множество использованных попыток (числа)
        self._hints_left = HINTS_PER_GAME
        self._wins = 0

    #Свойства только для чтения
    @property
    def secret(self):
        return self._secret

    @property
    def attempts(self):
        return tuple(self._attempts)

    @property
    def used_numbers(self):
        return frozenset(self._used)

    @property
    def attempts_count(self):
        return len(self._attempts)

    @property
    def hints_left(self):
        return self._hints_left

    @property
    def wins(self):
        return self._wins

    #Игровая логика
    def new_game(self, lo=1, hi=100, hot_cold=False):
        if lo > hi:
            lo, hi = hi, lo
        value = random.randint(lo, hi)
        self._secret = RangeSecretNumber(value, lo, hi) if hot_cold else SecretNumber(value)
        self._attempts = []
        self._used = set()
        self._hints_left = HINTS_PER_GAME

    def make_guess(self, number):
        if number in self._used:
            raise ValueError("Вы уже называли это число. Попробуйте другое.")
        attempt = Attempt(number, self._secret.check(number))     #Полиморфизм: check у SecretNumber и RangeSecretNumber
        self._attempts.append(attempt)
        self._used.add(number)
        if attempt.is_correct:
            self._wins += 1
        return attempt

    #Генераторы списков
    def numbers(self):
        return [a.number for a in self._attempts]

    def bigger_attempts(self):
        return [a.number for a in self._attempts if a.is_bigger]            #Простое условие

    def smaller_attempts(self):
        marked = [a.number if a.is_smaller else None for a in self._attempts]   #Полное условие (if-else): длина та же
        return [n for n in marked if n is not None]                             #Убираем None: длина другая

    def distances(self):
        return [abs(a.number - self._secret.value) for a in self._attempts]

    def describe_attempts(self):
        return [f"Попытка {i}: {a}" for i, a in enumerate(self._attempts, 1)]

    def available_hints(self):
        return [name for dice, name in HINT_NAMES.items() if dice != 4 or self._can_compare()]

    #Подсказки
    def _last_number(self):
        return self._attempts[-1].number if self._attempts else None

    def _can_compare(self):
        #Можно ли дать подсказку-сравнение с последней попыткой
        secret = self._secret.value
        guess = self._last_number()
        return guess is not None and guess != 0 and secret != 0 and secret / 2 != guess and guess / 2 != secret

    def hint(self, dice=None):
        #dice можно задать вручную (для тестов), иначе бросаем кубик
        if self._hints_left == 0:
            raise RuntimeError("Подсказки закончились.")
        text = self._build_hint(dice)
        self._hints_left -= 1
        return text

    def _build_hint(self, dice):
        secret = self._secret.value
        guess = self._last_number()
        if dice is None:
            dice = random.randint(1, 5)
        if dice == 1:
            return HINTS["even"] if secret % 2 == 0 else HINTS["odd"]
        if dice == 2:
            return HINTS["square"] if secret ** 0.5 == int(secret ** 0.5) else HINTS["not_square"]
        if dice == 3:
            return HINTS["sum"].format(sum([int(i) for i in str(abs(secret))]))
        if dice == 4 and self._can_compare():
            if secret < guess:
                return HINTS["bigger_lt2"] if guess / secret < 2 else HINTS["bigger_gt2"]
            return HINTS["smaller_lt2"] if secret / guess < 2 else HINTS["smaller_gt2"]
        return HINTS["range"].format(secret - 10, secret + 10)

    #Сохранение и загрузка
    def game_state(self):
        state = self._secret.to_dict()
        state["guesses"] = self.numbers()
        state["stats"] = {"attempts": self.attempts_count, "hints_left": self._hints_left, "wins": self._wins}
        return state

    def restore(self, state):
        if "range" in state:
            secret = RangeSecretNumber(state["secret"], *state["range"])
        else:
            secret = SecretNumber(state["secret"])
        attempts = [Attempt(g, secret.check(g)) for g in state["guesses"]]   #Результаты пересчитываем
        stats = state["stats"]
        self._secret = secret       #Всё присваиваем только после успешной проверки данных
        self._attempts = attempts
        self._used = {a.number for a in attempts}
        self._hints_left = stats["hints_left"]
        self._wins = stats["wins"]

    def save(self):
        self._save_manager.save(self.game_state())

    def load(self):
        self.restore(self._save_manager.load())

    def __str__(self):
        return f"Игра: попыток {self.attempts_count}, подсказок {self._hints_left}, побед {self._wins}"

    #Вывод меню в консоль
    def show_help(self):
        print(MENU)

    def run(self):
        print("Угадай число")
        self.show_help()
        while True:
            command = input("Введите номер или название команды(ввeдите help для инструкций): ")
            if command == 'help':
                self.show_help()
            elif command == '1' or command == 'guess':
                if self._command_guess():
                    break
            elif command == '2' or command == 'hint':
                self._command_hint()
            elif command == '3' or command == 'new':
                self._ask_new_game()
            elif command == '4' or command == 'exit':
                print("Завершаем игру...")
                print(self._secret)
                break
            elif command == '5' or command == 'save':
                self._command_save()
            elif command == '6' or command == 'load':
                self._command_load()
            else:
                print("Такой команды нет. Попробуйте снова.")

    def _command_guess(self):
        #Возвращает True, если игру нужно завершить
        try:
            number = int(input("Введите число: "))
        except ValueError:
            print("Нужно ввести целое число.")
            return False
        try:
            attempt = self.make_guess(number)
        except ValueError as error:
            print(error)
            return False
        print(f"Результат: {attempt}")
        if not attempt.is_correct:
            return False
        print("Вы угадали число! Победа!")
        print(f"Кол-во попыток: {self.attempts_count}")
        print(f"Побед: {self._wins}")
        print(f"Ваши попытки: {self.numbers()}")
        print(f"Попытки больше загаданного числа: {self.bigger_attempts()}")
        print(f"Попытки меньше загаданного числа: {self.smaller_attempts()}")
        print(f"Расстояния до загаданного числа: {self.distances()}")
        print("История попыток:")
        for line in self.describe_attempts():
            print(line)
        if input("Хотите продолжить?[1 - да|0 - нет]: ") == '1':
            while not self._ask_new_game():
                pass
            return False
        print("Завершаем игру...")
        return True

    def _ask_new_game(self):
        #Спрашивает границы и режим, начинает новую игру. Возвращает False, если ввод некорректен
        lo = input("Введите нижнюю границу: ")
        hi = input("Введите верхнюю границу: ")
        try:
            lo, hi = int(lo), int(hi)
        except ValueError:
            print("Границы должны быть целыми числами.")
            return False
        if lo > hi:
            print("Нижняя граница не может быть больше верхней. Мы поменяем их местами...")
            lo, hi = hi, lo
        hot_cold = input("Включить подсказки холодно/горячо?[1 - да|0 - нет]: ") == '1'
        self.new_game(lo, hi, hot_cold)
        print("Загадываем новое число...")
        return True

    def _command_hint(self):
        if self._hints_left == 0:
            print("Подсказки закончились.")
            return
        print("Доступные виды подсказок: " + ", ".join(self.available_hints()))
        print(self.hint())

    def _command_save(self):
        try:
            self.save()
        except OSError:
            print("Не удалось сохранить игру.")
        else:
            print(f"Игра сохранена в {self._save_manager.path}")

    def _command_load(self):
        try:
            self.load()
        except FileNotFoundError:
            print("Файл сохранения не найден.")
        except ValueError:   #Битый JSON или неверная структура
            print("Файл сохранения повреждён.")
        else:
            print("Игра загружена.")

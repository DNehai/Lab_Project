#Результаты проверки попытки
BIGGER = "больше"      #названное число больше загаданного
SMALLER = "меньше"     #названное число меньше загаданного
GUESSED = "угадал"     #число угадано

def _check_int(value, name):
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{name} должно быть целым числом")

class SecretNumber:
    #Загаданное число. Доступ только на чтение
    def __init__(self, value):
        _check_int(value, "Загаданное число")
        self._value = value

    @property
    def value(self):
        return self._value

    def check(self, guess):
        #Возвращает больше, меньше или угадал
        _check_int(guess, "Попытка")
        if guess == self._value:
            return GUESSED
        if guess > self._value:
            return BIGGER
        else:
            return SMALLER

    def to_dict(self):
        #Часть состояния игры которая относится к загаданному числу(для сохранения в JSON)
        return {"secret": self._value}

    def __str__(self):
        return f"Загаданное число: {self._value}"

    def __repr__(self):
        return f"SecretNumber({self._value})"

class RangeSecretNumber(SecretNumber):
    #Загаданное число из диапазона [lo; hi]: к ответу добавляется подсказка «горячо» / «холодно»
    def __init__(self, value, lo=1, hi=100):
        _check_int(lo, "Нижняя граница")
        _check_int(hi, "Верхняя граница")
        if lo > hi:
            raise ValueError("Нижняя граница не может быть больше верхней")
        super().__init__(value)
        if not lo <= value <= hi:
            raise ValueError("Загаданное число должно лежать в диапазоне")
        self._lo = lo
        self._hi = hi

    @property
    def lo(self):
        return self._lo

    @property
    def hi(self):
        return self._hi

    @property
    def hot_distance(self):
        #Расстояние до загаданного числа, в пределах которого «горячо»: 10% диапазона, но не меньше 1
        return max(1, (self._hi - self._lo) // 10)

    def check(self, guess):
        #Переопределённый метод: тот же ответ + «горячо»/«холодно» (кроме случая «угадал»)
        result = super().check(guess)
        if result == GUESSED:
            return result
        temperature = "горячо" if abs(guess - self._value) <= self.hot_distance else "холодно"
        return f"{result}, {temperature}"

    def to_dict(self):
        data = super().to_dict()
        data["range"] = [self._lo, self._hi]
        return data

    def __str__(self):
        return f"Загаданное число: {self._value} (диапазон {self._lo}–{self._hi})"

    def __repr__(self):
        return f"RangeSecretNumber({self._value}, {self._lo}, {self._hi})"


class Attempt:
    #Одна попытка: названное число и результат проверки. Неизменяемый объект
    def __init__(self, number, result):
        self._number = number
        self._result = result

    @property
    def number(self):
        return self._number

    @property
    def result(self):
        return self._result

    @property
    def is_correct(self):
        return self._result == GUESSED

    @property
    def is_bigger(self):
        return self._result.startswith(BIGGER)     #startswith: работает и для «больше, горячо»

    @property
    def is_smaller(self):
        return self._result.startswith(SMALLER)

    def __str__(self):
        return f"{self._number} — {self._result}"

    def __repr__(self):
        return f"Attempt({self._number!r}, {self._result!r})"

    def __eq__(self, other):
        if not isinstance(other, Attempt):
            return NotImplemented
        return (self._number, self._result) == (other._number, other._result)

    def __lt__(self, other):
        if not isinstance(other, Attempt):
            return NotImplemented
        return self._number < other._number

    def __hash__(self):
        return hash((self._number, self._result))

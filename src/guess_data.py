import random as r
#Словарь с подсказками и сообщениями
hints = {
    "win": "Вы угадали число! Победа!",
    "bigger": "Вы назвали число большее загаданного. Попробуйте ещё раз.",
    "smaller": "Вы назвали число меньшее загаданного. Попробуйте ещё раз.",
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

#Названия видов подсказок: номер "броска кубика" в hint -> название
hint_names = {
    1: "чётность числа",
    2: "квадрат другого числа",
    3: "сумма цифр",
    4: "сравнение с последней попыткой",
    5: "диапазон",
}

def show_help():                        #Вывод меню
    print('''1.Отгадать число(guess)
2.Подсказка(hint)
3.Загадать новое число(new)
4.Завершить игру(exit)
5.Сохранить игру(save)
6.Загрузить игру(load)''')

def check_guess(secret, guess):
    if guess == secret:       #Проверка угадал ли пользователь число
        print(hints["win"])
        return True
    if guess < secret:        #Проверка больше или меньше число загаданного числа и вывод соответствующего текста
        print(hints["smaller"])
    else:
        print(hints["bigger"])
    return False

def add_guess(guesses, used_guesses, g):
    guesses.append(g)   #Добавляем попытку в список попыток
    used_guesses.add(g) #Добавляем попытку в множество уникальных попыток
    return guesses, used_guesses

def over_guesses(guesses, secret):
    return [g for g in guesses if g > secret]

def under_guesses(guesses, secret):
    marked = [g if g < secret else None for g in guesses]
    return [g for g in marked if g is not None]

def distances(guesses, secret):
    return [abs(g - secret) for g in guesses]

def describe_guesses(guesses, secret):
    return [f"Попытка {i}: {g} — " + ("меньше" if g < secret else "больше" if g > secret else "угадано")
            for i, g in enumerate(guesses, 1)]

def can_compare(secret, guess):
    return guess is not None and guess != 0 and secret != 0 and secret / 2 != guess and guess / 2 != secret

def available_hints(secret, guess=None):
    return [name for dice, name in hint_names.items() if dice != 4 or can_compare(secret, guess)]

def hint(secret, guess=None, dice=None):
    if dice is None:          #dice можно задать вручную для тестов, иначе бросаем кубик
        dice = r.randint(1, 5)
    if dice == 1:
        if secret % 2 == 0:
            return hints["even"]
        return hints["odd"]
    elif dice == 2:
        if secret ** 0.5 == int(secret ** 0.5):
            return hints["square"]
        return hints["not_square"]
    elif dice == 3:
        sm = sum([int(i) for i in str(abs(secret))])
        return hints["sum"].format(sm)
    elif dice == 4 and can_compare(secret, guess):
        if secret < guess:
            if guess / secret < 2:
                return hints["bigger_lt2"]
            return hints["bigger_gt2"]
        else:
            if secret / guess < 2:
                return hints["smaller_lt2"]
            return hints["smaller_gt2"]
    return hints["range"].format(secret - 10, secret + 10)

def generate_secret(lo=1, hi=100):
    if int(lo) > int(hi):
        print("Нижняя граница не может быть больше верхней. Мы поменяем их местами...")
        lo, hi = hi, lo
    print("Загадываем новое число...")
    return r.randint(int(lo), int(hi))

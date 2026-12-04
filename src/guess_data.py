import random as r
def show_help():
    print('''1.Отгадать число(guess)
2.Подсказка(hint)
3.Загадать новое число(new)
4.Завершить игру(exit)''')
def check_guess(guess, secret):
    if guess == secret:       # Проверка угадал ли пользователь число
        print("Вы угадали число! Победа!")# Вывод текста в случае победы
        return True
    else:
        if guess < secret:  # Проверка больше или меньше число загаданного числа и вывод соответсвующего текста
            print("Вы назвали число меньшее загаданного. Попробуйте ещё раз.")
        else:
            print("Вы назвали число большее загаданного. Попробуйте ещё раз.")


def hint(secret, guess=None):
    dice = r.randint(1, 5)
    if dice == 1:
        if secret%2==0:
            print("Число чётное.")
        else:
            print("Число нечётное.")
    elif dice == 2:
        if secret**0.5==int(secret**0.5):
            print("Число является квадратом другого числа.")
        else:
            print("Число не является квадратом другого числа.")
    elif dice == 3:
        sm = 0
        for i in str(abs(secret)):
            sm += int(i)
        print(f"Сумма цифр загаданного числа равна {sm}")
    elif dice == 4 and (secret/2!=guess or guess/2!=secret) and guess != None:
        if secret < guess:
            if guess / secret < 2:
                print("Последнее число, которое вы ввели, менее чем в 2 раза больше загаданного числа.")
            else:
                print("Последнее число, которое вы ввели, более чем в 2 раза больше загаданного числа.")
        else:
            if secret / guess < 2:
                print("Последнее число, которое вы ввели, менее чем в 2 раза меньше загаданного числа.")
            else:
                print("Последнее число, которое вы ввели, более чем в 2 раза меньше загаданного числа.")
    else:
        print(f"Число находится в диапазоне от {secret-10} до {secret+10}")
def generate_secret(lo=1, hi=100):
    if int(lo) > int(hi):
        print("Нижняя граница не может быть больше верхней. Мы поменяем их местами...")
        lo, hi = hi, lo
    print("Загадываем новое число...")
    return r.randint(int(lo), int(hi))

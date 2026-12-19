from guess_data import *


guesses = []            #Список попыток
used_guesses = set()    #Множество использованных попыток
attempts = 0    #Счётчик попыток
hints_left = 3  #Кол-во подсказок
secret_num = r.randint(1, 100)  #Число, которое нужно угадать
print("Угадай число")   #Вывод названия игры
print('''1.Отгадать число(guess)
2.Подсказка(hint)
3.Загадать новое число(new)
4.Завершить игру(exit)''')
while True:     #Основной цикл while
    command = input("Введите номер или название команды(ввeдите help для инструкций): ")       #Вывод меню выбора команд
    if command == 'help':
        show_help()
    elif command == '1' or command == 'guess':                            #Команда guess
        g = int(input("Введите число: "))
        if g in used_guesses:                                             #Проверка называл ли пользователь такое число
            print("Вы уже называли это число. Попробуйте другое.")
            continue
        add_guess(guesses, used_guesses, g)
        attempts += 1
        game_cont_flag = check_guess(secret_num, g)
        if game_cont_flag == True:
            print(f'Кол-во попыток: {attempts}')
            print(f'Ваши попытки: {guesses}')
            print(f'Попытки больше загаданного числа: {over_guesses(guesses, secret_num)}')
            print(f'Расстояния до загаданного числа: {distances(guesses, secret_num)}')
            if input("Хотите продолжить?[1 - да|0 - нет]: ") == '1':  # Проверка хочет ли пользователь играть дальше
                lo = input("Введите нижнюю границу: ")
                hi = input("Введите верхнюю границу: ")
                secret_num = generate_secret(lo, hi)
                attempts = 0
                hints_left = 3
                guesses = []
                used_guesses = set()
            else:
                print("Завершаем игру...")
                break
    elif command == '2' or command == 'hint':                            #Комманда hint
        if hints_left == 0:
            print("Подсказки закончились.")
        else:
            if len(guesses) != 0:           #Последняя попытка (или None, если попыток ещё не было)
                last_guess = guesses[-1]
            else:
                last_guess = None
            print(hint(secret_num, last_guess))
            hints_left -= 1
    elif command == '3' or command == 'new':                            #Команда new
        lo = input("Введите нижнюю границу: ")
        hi = input("Введите верхнюю границу: ")
        secret_num = generate_secret(lo, hi)
        attempts = 0                            #Обнуление счётчика попыток
        hints_left = 3                          #Обнуление счётчика подсказок
        guesses = []                            #Очистка списка с попытками
        used_guesses = set()
    elif command == '4' or command == 'exit':                            #Команда exit
        print("Завершаем игру...")
        break                                   #Завершение цикла
    else:
        print("Такой команды нет. Попробуйте снова.")


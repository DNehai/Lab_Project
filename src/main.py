from guess_data import *
last_guess = None
attempts = 0    #Счётчик попыток
hints = 3       #Кол-во подсказок
secret_num = r.randint(1, 100)  #Число, которое нужно угадать
print("Угадай число")   #Вывод названия игры
print('''1.Отгадать число(guess)
2.Подсказка(hint)
3.Загадать новое число(new)
4.Завершить игру(exit)''')
while True:     #Основной цикл while
    command = input("Введите номер или название команды(ввeдите help для инфструкций): ")       #Вывод меню выбора команд
    if command == 'help':
        show_help()
    elif command == '1' or command == 'guess':                            #Команда guess
        last_guess = int(input("Введите число: "))
        attempts += 1
        game_cont_flag = check_guess(last_guess, secret_num)
        if game_cont_flag == True:
            print(f'Кол-во попыток: {attempts}')
            if input("Хотите продолжить?[1 - да|0 - нет]: ") == '1':  # Проверка хочет ли пользователь играть дальше
                lo = input("Введите нижнюю границу: ")
                hi = input("Введите верхнюю границу: ")
                secret_num = generate_secret(lo, hi)
                attempts = 0
                hints = 3
            else:
                print("Завершаем игру...")
                break
    elif command == '2' or command == 'hint':                            #Комманда hint
        if hints == 0:
            print("Подсказки закончились.")
        else:
            hint(secret_num, last_guess)
            hints -= 1
    elif command == '3' or command == 'new':                            #Команда new
        lo = input("Введите нижнюю границу: ")
        hi = input("Введите верхнюю границу: ")
        secret_num = generate_secret(lo, hi)
        attempts = 0                            #Обнуление счётчика
        hints = 3
    elif command == '4' or command == 'exit':                            #Команда exit
        print("Завершаем игру...")
        break                                   #Завершение цикла
    else:
        print("Такой команды нет. Попробуйте снова.")
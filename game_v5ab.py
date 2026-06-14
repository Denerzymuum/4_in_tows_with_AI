import copy
import random

"""Фундаментальные настройки игры"""
COLS = 12
ROWS = 10
PLAYER_ICON = "▬"
BOT_ICON = "☺"
EMPTY_ICON = "."
DEPTH = 5
"""Функции"""
def print_map(game_map):
    for i in range(COLS):
        print(f"{i+1}", end="\t")
    print()
    """Печатает карту"""
    for row in game_map:
        for icon in row:
            print(f"{icon}", end="\t")
        print()


def change_map(game_map, icon, col):
    """
    Меняет карту. Заменяет пустоту на иконку icon в самом нижнем ряду с пустотой столбца col
    :param game_map: карта
    :param icon: иконка
    :param col: столбец
    :return:
    """
    for row in range(1, ROWS+1):
        if game_map[-row][col] == EMPTY_ICON:
            game_map[-row][col] = icon
            return game_map


def fulness_check(game_map, col):
    """
    Проверяет столбец на заполненность
    :param game_map:
    :param col:
    :return:
    """
    return True if game_map[0][col] != EMPTY_ICON else False


def check_win(game_map):
    """
    Проверяет карту целиком на победу
    :param game_map:
    :return:
    """
    """Проверка горизонталей"""
    for j in range(ROWS):
        for i in range(COLS-3):
            if game_map[j][i] == game_map[j][i+1] == game_map[j][i+2] == game_map[j][i+3] and game_map[j][i] != EMPTY_ICON:
                return game_map[j][i]
    """Проверка вертикалей"""
    for j in range(ROWS-3):
        for i in range(COLS):
            if game_map[j][i] == game_map[j + 1][i] == game_map[j + 2][i] == game_map[j + 3][i] and game_map[j][i] != EMPTY_ICON:
                return game_map[j][i]

    """Проверка опускающихся диагоналей"""
    for j in range(ROWS-3):
        for i in range(COLS-3):

            i = (i+1) * -1

            if game_map[j][i] == game_map[j + 1][i - 1] == game_map[j + 2][i - 2] == game_map[j + 3][i - 3] and game_map[j][i] != EMPTY_ICON:
                return game_map[j][i]

    """Проверка растущих диагоналей"""
    for j in range(ROWS - 3):
        for i in range(COLS - 3):
            if game_map[j][i] == game_map[j + 1][i + 1] == game_map[j + 2][i + 2] == game_map[j + 3][i + 3] and game_map[j][i] != EMPTY_ICON:
                return game_map[j][i]


def rate_the_line(one, two, three, four):
    """
    Оценивает линию, получая все 4 клетки линии
    :return: рейтинг линию
    """
    amount_player_cell = 0
    amount_bot_cell = 0
    if one == PLAYER_ICON:
        amount_player_cell += 1
    elif one == BOT_ICON:
        amount_bot_cell += 1
    if two == PLAYER_ICON:
        amount_player_cell += 1
    elif two == BOT_ICON:
        amount_bot_cell += 1
    if three == PLAYER_ICON:
        amount_player_cell += 1
    elif three == BOT_ICON:
        amount_bot_cell += 1
    if four == PLAYER_ICON:
        amount_player_cell += 1
    elif four == BOT_ICON:
        amount_bot_cell += 1

    if amount_player_cell == 0 == amount_bot_cell:  # Если все клетки в линии пустые
        return 0
    elif amount_bot_cell > 0 and amount_player_cell > 0:  # Линия запорота
        return 0
    elif amount_player_cell == 1:
        return -2
    elif amount_player_cell == 2:
        return -10
    elif amount_player_cell == 3:
        return -80
    elif amount_player_cell == 4:
        return -10000
    elif amount_bot_cell == 1:
        return 2
    elif amount_bot_cell == 2:
        return 10
    elif amount_bot_cell == 3:
        return 80
    elif amount_bot_cell == 4:
        return 10000


def rate_the_map(game_map):
    rating_of_map = 0
    """
    :param game_map:
    :return:
    """
    """Проверка горизонталей"""
    for j in range(ROWS):
        for i in range(COLS-3):
            rating_of_map += rate_the_line(game_map[j][i], game_map[j][i+1], game_map[j][i+2], game_map[j][i+3])

    """Проверка вертикалей"""
    for j in range(ROWS-3):
        for i in range(COLS):
            rating_of_map += rate_the_line(game_map[j][i], game_map[j + 1][i], game_map[j + 2][i], game_map[j + 3][i])

    """Проверка опускающихся диагоналей"""
    for j in range(ROWS-3):
        for i in range(COLS-3):
            i = (i+1) * -1
            rating_of_map += rate_the_line(game_map[j][i], game_map[j + 1][i - 1], game_map[j + 2][i - 2], game_map[j + 3][i - 3])


    """Проверка растущих диагоналей"""
    for j in range(ROWS - 3):
        for i in range(COLS - 3):
            rating_of_map += rate_the_line(game_map[j][i], game_map[j + 1][i + 1], game_map[j + 2][i + 2], game_map[j + 3][i + 3])

    return rating_of_map


def minimax(game_map, depth, number_of_call=1, is_maxing=True, alpha=-1000000000, beta=1000000000):
    if number_of_call > 1:
        winner = check_win(game_map)
        if winner == PLAYER_ICON:
            return -100000+number_of_call
        elif winner == BOT_ICON:
            return 100000-number_of_call

    # if number_of_call == 1:
        # print("""Начался перебор ходов.""")

    current_icon = BOT_ICON if is_maxing else PLAYER_ICON
    if number_of_call <= depth:  # Если заданная глубина не достигнута, то
        rating_dict = {}


        for col in range(COLS):  # Перебираем все номера столбцов, куда можно сходить
            if not fulness_check(game_map, col):  # Если столбец с этим номером не заполнен
                hypothetic_map = copy.deepcopy(game_map)
                hypothetic_map = change_map(hypothetic_map, current_icon, col)
                rating = minimax(game_map=hypothetic_map, depth=depth,number_of_call=number_of_call+1, is_maxing=not is_maxing, alpha=alpha, beta=beta)
                rating_dict[col] = rating


        if number_of_call == 1:
            print(rating_dict)
            return max(rating_dict, key=rating_dict.get)
        if is_maxing:
            return max(rating_dict.values())
        else:
            return min(rating_dict.values())
    else:
        rating = rate_the_map(game_map)
        # print(f"1 из вариантов (Оценка позиций: {rating}):")
        # print_map(game_map)
        return rating  # Возвращает рейтинг в том случае, когда себя больше не вызывает, когда нужная глубина достигнута



"""Начало игры"""
real_map = []  # Создание карты
for i in range(ROWS):
    row = [EMPTY_ICON for j in range(COLS)]
    real_map.append(row)

move_player = random.choice([False, True])  # 50/50 кто первым ходит

print("Начальная карта: ")
print_map(real_map)


while True:  # Бесконечный игровой цикл
    if move_player:
        print("Ваш ход: ", end="")
    else:
        print("Ход компьютера: ", end="")

    if move_player:
        current_icon = PLAYER_ICON
    else:
        current_icon = BOT_ICON

    if current_icon == PLAYER_ICON:
        warning_message = ''
        player_choice = input(">").strip()
        while True:
            if player_choice.isdigit():
                if 0 < int(player_choice) <= COLS:
                    warning_message = "Введи номер столбца. "
                    if fulness_check(real_map, int(player_choice)-1):
                        warning_message = "Столбец уже заполнен. "
                    else:
                        break
            player_choice = input(f"\rНеккоректный ввод. {warning_message}>")

        print("Выбор принят")
        real_map = change_map(real_map, current_icon, int(player_choice)-1)  # Отдаём карту в функцию изменения карты и получаем новую
    else:
        print("Бот сходил")

        the_best_col = minimax(real_map, DEPTH)

        real_map = change_map(real_map, current_icon, the_best_col)  # Отдаём карту в функцию изменения карты и получаем новую

    move_player = not move_player  # Смена ходящего
    print(f"Рейтинг карты: {rate_the_map(real_map)}")
    print_map(real_map)

    winner = check_win(real_map)  # None/▬/☺
    if winner:
        print(f"Игра окончена. Победил", winner)
        break





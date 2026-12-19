from guess_data import check_guess, add_guess, hint, over_guesses, distances, hints


def test_check_guess(capsys):
    assert check_guess(50, 50) is True
    assert capsys.readouterr().out.strip() == hints["win"]
    assert check_guess(50, 10) is False
    assert capsys.readouterr().out.strip() == hints["smaller"]
    assert check_guess(50, 90) is False
    assert capsys.readouterr().out.strip() == hints["bigger"]

def test_add_guess():
    guesses = []
    used_guesses = set()
    add_guess(guesses, used_guesses, 5)
    assert guesses == [5]
    assert used_guesses == {5}
    add_guess(guesses, used_guesses, 7)
    assert guesses == [5, 7]
    assert used_guesses == {5, 7}
    assert add_guess(guesses, used_guesses, 1) == ([5, 7, 1], {5, 7, 1})
    add_guess(guesses, used_guesses, 7)
    assert guesses == [5, 7, 1, 7]
    assert used_guesses == {5, 7, 1}

def test_hint():
    assert hint(42, dice=1) == hints["even"]
    assert hint(7, dice=1) == hints["odd"]
    assert hint(49, dice=2) == hints["square"]
    assert hint(50, dice=2) == hints["not_square"]
    assert hint(123, dice=3) == hints["sum"].format(6)
    assert hint(10, 15, dice=4) == hints["bigger_lt2"]
    assert hint(10, 30, dice=4) == hints["bigger_gt2"]
    assert hint(30, 20, dice=4) == hints["smaller_lt2"]
    assert hint(30, 10, dice=4) == hints["smaller_gt2"]
    assert hint(50, dice=4) == hints["range"].format(40, 60)   # без последней попытки
    assert hint(50, dice=5) == hints["range"].format(40, 60)

def test_over_guesses():
    assert over_guesses([10, 60, 80, 50], 50) == [60, 80]
    assert over_guesses([1, 2, 3], 50) == []
    assert over_guesses([], 50) == []

def test_distances():
    assert distances([10, 60, 50], 50) == [40, 10, 0]
    assert distances([], 50) == []


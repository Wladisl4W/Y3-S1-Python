def check_brackets(filename):
    """
    Проверяет правильность расстановки круглых скобок в файле
    """
    with open(filename, 'r', encoding='utf-8') as f:
        text = f.read()

    balance = 0

    for char in text:
        if char == '(':
            balance += 1
        elif char == ')':
            balance -= 1
            # Если баланс стал отрицательным, значит закрывающая скобка идет перед открывающей
            if balance < 0:
                return False

    return balance == 0

print("Проверка скобок в файле с правильными скобками:", check_brackets('test_correct.txt'))
print("Проверка скобок в файле с неправильными скобками:", check_brackets('test_incorrect.txt'))
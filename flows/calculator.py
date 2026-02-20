def divide(a, b):
    return a / b  # Bug: no check for division by zero

def average(numbers):
    return sum(numbers) / len(numbers)  # Bug: crashes on empty list

def find_max(numbers):
    max_val = 0  # Bug: wrong initial value, fails for all-negative lists
    for n in numbers:
        if n > max_val:
            max_val = n
    return max_val
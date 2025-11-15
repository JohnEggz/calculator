from math import sqrt


operators = ["-", "+", "*", "/", "^", "√"]
operators_value = {
    "-": 0,
    "+": 0,
    "*": 1,
    "/": 1,
    "^": 2,
    "√": 2,
}
legal_chars = "-+*/^()1234567890.√"

def normalise(text: str) -> str:
    rt = "√"
    text = text.replace(")(", ")*(")
    text = text.replace("(-", "(0-")
    text = text.replace("\n", "")
    text = text.replace(" ", "")
    return text

def denest(text: str) -> str:
    if not text or len(text) < 2 or text[0] != '(' or text[-1] != ')':
        return text
    if len(text) == 2 and text == "()":
        raise Exception("Bracket is empty")

    nest_depth = 0
    is_fully_enclosed = True
    for idx, letter in enumerate(text):
        if letter == '(':
            nest_depth += 1
        elif letter == ')':
            nest_depth -= 1

        if nest_depth == 0 and idx < len(text) - 1:
            is_fully_enclosed = False
            break

    if nest_depth != 0:
        raise Exception("Brackets are not closed")

    if is_fully_enclosed:
        return denest(text[1:-1])
    else:
        return text

def finder(text: str) -> float:
    text = denest(text)
    found_operators = []
    starting_point: tuple[int, int, int]|None = None

    nest_depth = 0
    for idx, letter in enumerate(text):
        if letter not in legal_chars:
            raise Exception("letter", letter, "is not a legal char")

        if letter in operators:
            found_operators.append(letter)
            value = operators_value[letter]
            if not starting_point:
                starting_point = (nest_depth, idx, value)
            rival_nest, rival_idx, rival_value = starting_point

            if nest_depth < rival_nest or (nest_depth == rival_nest and value <= rival_value and value < 2):
                starting_point = (nest_depth, idx, value)
                # print(starting_point)

        if letter == "(":
            if text[idx+1] == ")":
                raise Exception("Bracket is empty")
            nest_depth += 1
        if letter == ")":
            nest_depth -= 1

    if nest_depth != 0:
        raise Exception("Brackets are not closed")

    if starting_point:
        rival_nest, rival_idx, rival_value = starting_point
        left_part = text[:rival_idx]
        right_part = text[rival_idx+1:]
        letter = text[rival_idx]
        # print("-"*10)
        # print(text)
        # print(f'{" "*rival_idx}{letter}')
        # print(left_part)
        # print(right_part)
        return solver(left_part, right_part, letter)
    return float(text)


def solver(left_part:str, right_part:str, operator:str) -> float:
    match operator:
        case "+":
            return finder(left_part) + finder(right_part)
        case "-":
            if not left_part:
                left_part = "0"
            return finder(left_part) - finder(right_part)
        case "*":
            return finder(left_part) * finder(right_part)
        case "/":
            return finder(left_part) / finder(right_part)
        case "^":
            return finder(left_part) ** finder(right_part)
        case "√":
            if not left_part:
                left_part = "1"
            return finder(left_part) * sqrt(finder(right_part))
        case _:
            raise Exception("Operator not yet implemented")

current_text = """
-(-2*2)
"""
"""
√
"""
try:
    print(finder(normalise(current_text)))
except Exception as e:
    print(e)
    print("NaN")

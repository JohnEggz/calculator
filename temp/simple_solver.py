current_text = ""
operators = ["-", "+", "*", "/", "^"]
solution = None

def finder(text: str) -> float:
    if not text:
        return "NaN"
    idx = len(text) - 1
    while idx >= 0:
        letter = text[idx]
        if letter in operators:
            left_part = text[:idx]
            right_part = text[idx+1:]
            return solver(left_part, right_part, letter)
            # print(left_part, "", letter, "", right_part)
        idx -= 1
    
    return float(text)


def solver(left_part:str, right_part:str, operator:str) -> float:
    try:
        match operator:
            case "+":
                return finder(left_part) + finder(right_part)
            case "-":
                return finder(left_part) - finder(right_part)
            case "*":
                return finder(left_part) * finder(right_part)
            case "/":
                return finder(left_part) / finder(right_part)
            case "^":
                return finder(left_part) ** finder(right_part)
            case _:
                raise Exception("Operator not yet implemented")
    except Exception as e:
        print(e)


print(finder(current_text))

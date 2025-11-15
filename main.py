from functools import partial
from math import sqrt
import sys
from typing import Callable
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication, QButtonGroup, QGridLayout, QHBoxLayout, QLineEdit, QMessageBox, QWidget, QVBoxLayout, QPushButton
)

style_widget = """
            QWidget {
                background-color: #1A1112;
                color: #F0DEDF;
                font-family: Arial;
            }
            QLineEdit {
                background-color: #1A1112;
                font-size: 60px;
                border-radius: 4px;
                padding: 5px;
                selection-background-color: #7986CB;
            }
            QLineEdit#solution {
                color: #E9BF8F;
                font-size: 30px;
            }
            QPushButton {
                border-radius: 30px;
                padding: 8px 15px;
                font-size: 40px;
                min-height: 40px;
                background-color: #3D3233; 
                color: white;
            }
            QPushButton#test {
                border-radius: 20px;
                font-size: 20px;
                min-height: 20px;
                background-color: #72333C;
                color: white;
            }
            QPushButton:hover {
                background-color: #78909C;
            }
            QPushButton:pressed {
                background-color: #455A64;
            }
            QPushButton:checked:hover {
                background-color: #43A047; 
            }
            QPushButton#operation {
                background-color: #5C3F42;
            }
            QPushButton#clear {
                background-color: #72333C;
            }
            QPushButton#solve {
                color: black;
                background-color: #E9BF8F;
            }
            QPushButton#radio {
                border-radius: 20px;
                font-size: 20px;
                min-height: 20px;
                background-color: #3D3233;
                color: white;
            }
            QPushButton#radio:hover {
                background-color: #78909C;
            }
            QPushButton#radio:pressed {
                background-color: #455A64;
            }
            QPushButton#radio:checked {
                color: black;
                background-color: #E9BF8F;
                font-weight: bold;
            }
            QPushButton#radio:checked:hover {
                color: black;
                background-color: #F9BF8F;
            }
        """
# style_widget = ""

class CalculatorLogic:
    def __init__(self):

        # dec, bin, hex
        self.base = "dec"
        self.current_equation = ""
        self.current_error: str | None = None

    def solve_equaiton(self) -> float | None:
        operators = ["-", "+", "*", "/", "^", "√"]
        operators_value = {
            "-": 0,
            "+": 0,
            "*": 1,
            "/": 1,
            "^": 2,
            "√": 2,
        }
        match self.base:
            case "dec":
                legal_chars = "-+*/^()1234567890.√"
            case "bin":
                legal_chars = "-+*/^()10√"
            case "hex":
                legal_chars = "-+*/^()1234567890abcdefABCDEF√"
            case _:
                raise Exception("operation not suported")

        def normalise(text: str) -> str:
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
                return solver(left_part, right_part, letter)
            
            if not text:
                raise Exception("")
            match self.base:
                case "dec":
                    return float(text)
                case "bin":
                    converted_text = int(text, 2)
                    return float(converted_text)
                case "hex":
                    converted_text = int(text, 16)
                    return float(converted_text)
                case _:
                    raise Exception("operation not suported")


        def solver(left_part: str, right_part: str, operator: str) -> float:
            left_val = finder(left_part) if left_part else 0
            right_val = finder(right_part)

            match operator:
                case "+":
                    return left_val + right_val
                case "-":
                    if not left_part:
                        left_val = 0
                    return left_val - right_val
                case "*":
                    return left_val * right_val
                case "/":
                    if right_val < 0:
                        raise ZeroDivisionError()
                    return left_val / right_val
                case "^":
                    return left_val ** right_val
                case "√":
                    if not left_part:
                        left_val = 1
                    if right_val < 0:
                        raise Exception("root of negative is not real")
                    return left_val * sqrt(right_val)
                case _:
                    raise Exception("Operator not yet implemented")

        try:
            self.current_error = None
            return finder(normalise(self.current_equation))
        except Exception as e:
            print(e)
            self.current_error = str(e)
            return

class MyWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QVBoxLayout Example")
        self.setGeometry(100, 100, 300, 200)
        self.setStyleSheet(style_widget)

        self.logic = CalculatorLogic()
        self.last_cursor_position = 0
        self.is_convert = False

        self._current_test_case_index: int = -1
        self.test_cases: list[str] = [
            "3+5*2",
            "-4.5/1.5",
            "(2+3)^2",
            "√9+7",
            "3.1415*2",
            "10^(-2)",
            "((3+5)*2)-4",
            "-(6/3)^3",
            "0.5+0.25",
            "√(16/4)",
            
            "101+10",
            "(1010/10)^10",
            "-1+10",
            "√10",
            "1^10+1",
            
            "A+F",
            "(1F+2)*A",
            "√FF",
            "a^b+C",
        ]


        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.addStretch()
        main_layout.addWidget(self._setup_display())
        main_layout.addWidget(self._setup_solution_display())
        main_layout.addStretch()
        main_layout.addLayout(self._setup_custom_radio())
        main_layout.addLayout(self._create_buttons_grid())
        self.setLayout(main_layout)

    def _setup_custom_radio(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)
        options = ["dec", "bin", "hex"]

        for i, option_text in enumerate(options):
            button = QPushButton(option_text)
            button.setCheckable(True)
            button.setObjectName("radio")
            layout.addWidget(button)
            self.button_group.addButton(button, i)
        self.button_group.buttonClicked.connect(self.on_radio_button_clicked)

        if self.button_group.buttons():
            first_button = self.button_group.buttons()[0]
            first_button.setChecked(True)
            self.logic.base = first_button.text()

        layout.addStretch()
        convert_button = QPushButton("convert")
        convert_button.setCheckable(True)
        convert_button.setObjectName("radio")
        convert_button.toggled.connect(self.on_convert_button_toggled)
        layout.addWidget(convert_button)
        layout.addStretch()
        layout.addWidget(self._make_test_button())
        return layout

    def _make_test_button(self) -> QPushButton:
        test_button = QPushButton("test")
        test_button.setObjectName("test")
        test_button.clicked.connect(self._cycle_test_case)
        return test_button

    def _cycle_test_case(self):
        self._current_test_case_index += 1
        if self._current_test_case_index >= len(self.test_cases):
            self._current_test_case_index = 0
        next_test_case_str = self.test_cases[self._current_test_case_index]
        self.display.setText(next_test_case_str)
        self._on_text_changed()

    def on_convert_button_toggled(self, checked_state):
        self.is_convert = checked_state
        self._on_text_changed()

    def on_radio_button_clicked(self, button: QPushButton):
        self.logic.base = button.text()
        self._on_text_changed()

    def _setup_display(self) -> QWidget:
        self.display = QLineEdit()
        self.display.setAlignment(Qt.AlignRight)
        self.display.setMinimumHeight(80)
        self.display.setFocus()
        self.display.textEdited.connect(self._on_text_changed)
        self.display.cursorPositionChanged.connect(self._on_cursor_position_changed)
        return self.display

    def _setup_solution_display(self) -> QWidget:
        self.solution_display = QLineEdit()
        self.solution_display.setObjectName("solution")
        self.solution_display.setReadOnly(True)
        self.solution_display.setAlignment(Qt.AlignRight)
        self.solution_display.setMinimumHeight(60)
        return self.solution_display

    def _on_cursor_position_changed(self):
        self.last_cursor_position = self.display.cursorPosition()

    def _on_text_changed(self):
        self.logic.current_equation = self.display.text()
        solution = self.logic.solve_equaiton()
        if not solution:
            self.solution_display.setText(self.logic.current_error)
            return

        if not self.is_convert:
            match self.logic.base:
                case "dec":
                    result = str(solution)
                case "bin":
                    result = bin(int(solution))[2:]
                case "hex":
                    result = hex(int(solution))[2:]
                case _:
                    raise Exception("operation not suported")
        else:
            result = str(solution) + " | " + bin(int(solution)) + " | " + hex(int(solution))
        self.solution_display.setText(result)

    def _create_buttons_grid(self) -> QGridLayout:
        grid_layout = QGridLayout()
        buttons: list[dict[str, str | int | None | Callable]] = [
            {'name': '(', 'y': 0, 'x': 0},
            {'name': ')', 'y': 0, 'x': 1},


            {'name': 'A', 'y': 0, 'x': 4},
            {'name': 'B', 'y': 1, 'x': 4},
            {'name': 'C', 'y': 2, 'x': 4},
            {'name': 'D', 'y': 3, 'x': 4},
            {'name': 'E', 'y': 4, 'x': 4},
            {'name': 'F', 'y': 5, 'x': 4},

            {'name': 'AC','y': 1, 'x': 0, 'color': "clear", 'func': self.clear_button},
            {'name': '^', 'y': 1, 'x': 1, 'color': "operation"},
            {'name': '√', 'y': 1, 'x': 2, 'color': "operation"},
            {'name': '/', 'y': 1, 'x': 3, 'color': "operation"},

            {'name': '7', 'y': 2, 'x': 0},
            {'name': '8', 'y': 2, 'x': 1},
            {'name': '9', 'y': 2, 'x': 2},
            {'name': '*', 'y': 2, 'x': 3, 'color': "operation"},

            {'name': '4', 'y': 3, 'x': 0},
            {'name': '5', 'y': 3, 'x': 1},
            {'name': '6', 'y': 3, 'x': 2},
            {'name': '-', 'y': 3, 'x': 3, 'color': "operation"},

            {'name': '1', 'y': 4, 'x': 0},
            {'name': '2', 'y': 4, 'x': 1},
            {'name': '3', 'y': 4, 'x': 2, 'func': self.add_number},
            {'name': '+', 'y': 4, 'x': 3, 'color': "operation"},

            {'name': '0', 'y': 5, 'x': 0},
            {'name': '.', 'y': 5, 'x': 1},
            {'name': 'C', 'y': 5, 'x': 2, 'func': self.clear_button},
            {'name': '=', 'y': 5, 'x': 3, 'color': "solve", 'func': self.solve_button},
        ]
        for button in buttons:
            name = button["name"]
            if not isinstance(name, str):
                raise Exception("name is missing")
            y = button['y']
            if not isinstance(y, int):
                raise Exception("y is missing")
            x = button['x']
            if not isinstance(x, int):
                raise Exception("x is missing")
            color = button.get('color')
            func = button.get('func')
            if not isinstance(func, Callable):
                func = self.add_number

            use_func = partial(func, name)
            new_button = self._create_button(name, use_func, color)

            grid_layout.addWidget(new_button, y, x)
        return grid_layout

    def add_number(self, text: str):
        temp_cursor_pos = self.last_cursor_position
        equation = self.display.text()
        left_part = equation[:temp_cursor_pos]
        right_part = equation[temp_cursor_pos:]
        new_text = (left_part + text + right_part)
        self.display.setText(new_text)
        self.display.setFocus()
        self.display.setCursorPosition(temp_cursor_pos+1)
        self._on_text_changed()

    def clear_button(self, text: str):
        temp_cursor_pos = self.last_cursor_position
        equation = self.display.text()
        if text == "AC":
            self.display.setText("")
            self.display.setFocus()
        elif text =="C":
            new_text = (equation[:-1])
            self.display.setText(new_text)
            self.display.setFocus()
            self.display.setCursorPosition(temp_cursor_pos)
        else:
            raise Exception("Button not used")
        self._on_text_changed()

    def showDialogBox(self):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Information)
        msg.setText(self.logic.current_error)
        msg.setWindowTitle("Error")
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec_()

    def solve_button(self, text: str):
        self._on_text_changed()
        if self.logic.current_error:
            self.showDialogBox()
            self.display.setFocus()
            return
        result = self.solution_display.text()
        self.solution_display.setText("")
        self.display.setText(result)
        self.display.setFocus()


    def _create_button(
        self,
        text: str,
        slot: Callable,
        color: str | None,
    ) -> QPushButton:
        button = QPushButton(text)
        button.clicked.connect(slot)
        if color:
            button.setObjectName(color)
        return button



if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyWindow()
    window.show()
    sys.exit(app.exec_())

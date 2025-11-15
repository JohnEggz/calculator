from functools import partial
from math import sqrt
import sys
from typing import Callable, Any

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
                border-radius: 40px;
                padding: 8px 15px;
                font-size: 40px;
                min-height: 80px;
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

class CalculatorLogic:
    def __init__(self):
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

                    if nest_depth < rival_nest or \
                       (nest_depth == rival_nest and value <= rival_value and value < 2):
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
                    if right_val == 0:
                        raise ZeroDivisionError("Division by zero")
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
            self.current_error = str(e)
            return

class MyWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Calculator")
        self.setGeometry(100, 100, 300, 200)
        self.setStyleSheet(style_widget)

        self.logic = CalculatorLogic()
        self._last_cursor_position = 0
        self._is_convert_mode = False

        self._current_test_case_index: int = -1
        self._test_cases: list[str] = [
            "3+5*2", "-4.5/1.5", "(2+3)^2", "√9+7", "3.1415*2",
            "10^(-2)", "((3+5)*2)-4", "-(6/3)^3", "0.5+0.25", "√(16/4)",
            "101+10", "(1010/10)^10", "-1+10", "√10", "1^10+1",
            "A+F", "(1F+2)*A", "√FF", "a^b+C",
        ]

        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.addStretch()
        main_layout.addWidget(self._create_display_field())
        main_layout.addWidget(self._create_solution_field())
        main_layout.addStretch()
        main_layout.addLayout(self._create_base_conversion_panel())
        main_layout.addLayout(self._create_calculator_button_grid())
        self.setLayout(main_layout)

    def _create_base_conversion_panel(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        self._base_button_group = QButtonGroup(self)
        self._base_button_group.setExclusive(True)
        base_options = ["dec", "bin", "hex"]

        for i, option_text in enumerate(base_options):
            button = QPushButton(option_text)
            button.setCheckable(True)
            button.setObjectName("radio")
            layout.addWidget(button)
            self._base_button_group.addButton(button, i)
        self._base_button_group.buttonClicked.connect(self._on_base_button_clicked)

        if self._base_button_group.buttons():
            first_button = self._base_button_group.buttons()[0]
            first_button.setChecked(True)
            self.logic.base = first_button.text()

        layout.addStretch()
        convert_button = QPushButton("convert")
        convert_button.setCheckable(True)
        convert_button.setObjectName("radio")
        convert_button.toggled.connect(self._on_convert_button_toggled)
        layout.addWidget(convert_button)
        layout.addStretch()
        layout.addWidget(self._create_test_button())
        return layout

    def _create_test_button(self) -> QPushButton:
        test_button = QPushButton("test")
        test_button.setObjectName("test")
        test_button.clicked.connect(self._cycle_test_case)
        return test_button

    def _cycle_test_case(self):
        self._current_test_case_index += 1
        if self._current_test_case_index >= len(self._test_cases):
            self._current_test_case_index = 0
        next_test_case_str = self._test_cases[self._current_test_case_index]
        self._display_input.setText(next_test_case_str)
        self._update_display_and_solution()

    def _on_convert_button_toggled(self, checked_state: bool):
        self._is_convert_mode = checked_state
        self._update_display_and_solution()

    def _on_base_button_clicked(self, button: QPushButton):
        self.logic.base = button.text()
        self._update_display_and_solution()

    def _create_display_field(self) -> QLineEdit:
        self._display_input = QLineEdit()
        self._display_input.setAlignment(Qt.AlignRight)
        self._display_input.setMinimumHeight(80)
        self._display_input.setFocus()
        self._display_input.textEdited.connect(self._update_display_and_solution)
        self._display_input.cursorPositionChanged.connect(self._on_cursor_position_changed)
        return self._display_input

    def _create_solution_field(self) -> QLineEdit:
        self._display_solution = QLineEdit()
        self._display_solution.setObjectName("solution")
        self._display_solution.setReadOnly(True)
        self._display_solution.setAlignment(Qt.AlignRight)
        self._display_solution.setMinimumHeight(60)
        return self._display_solution

    def _on_cursor_position_changed(self):
        self._last_cursor_position = self._display_input.cursorPosition()

    def _update_display_and_solution(self):
        self.logic.current_equation = self._display_input.text()
        solution = self.logic.solve_equaiton()

        if self.logic.current_error:
            self._display_solution.setText(self.logic.current_error)
            return

        if solution is None: # Handle cases where solution is None without error
            self._display_solution.setText("")
            return

        if not self._is_convert_mode:
            match self.logic.base:
                case "dec":
                    result = str(solution)
                case "bin":
                    result = bin(int(solution))[2:]
                case "hex":
                    result = hex(int(solution))[2:]
                case _:
                    result = "" # Fallback
        else:
            result = f"{solution} | {bin(int(solution))} | {hex(int(solution))}"
        self._display_solution.setText(result)

    def _create_calculator_button_grid(self) -> QGridLayout:
        grid_layout = QGridLayout()
        button_configs: list[dict[str, str | int | Callable[..., Any] | None]] = [
            {'text': 'AC', 'row': 0, 'col': 0, 'style_id': "clear", 'action': self._clear_button_pressed},
            {'text': '(', 'row': 0, 'col': 1, 'style_id': "operation"}, # Added brackets for full calculator
            {'text': ')', 'row': 0, 'col': 2, 'style_id': "operation"},
            {'text': '/', 'row': 0, 'col': 3, 'style_id': "operation"},

            {'text': '7', 'row': 1, 'col': 0},
            {'text': '8', 'row': 1, 'col': 1},
            {'text': '9', 'row': 1, 'col': 2},
            {'text': '*', 'row': 1, 'col': 3, 'style_id': "operation"},

            {'text': '4', 'row': 2, 'col': 0},
            {'text': '5', 'row': 2, 'col': 1},
            {'text': '6', 'row': 2, 'col': 2},
            {'text': '-', 'row': 2, 'col': 3, 'style_id': "operation"},

            {'text': '1', 'row': 3, 'col': 0},
            {'text': '2', 'row': 3, 'col': 1},
            {'text': '3', 'row': 3, 'col': 2},
            {'text': '+', 'row': 3, 'col': 3, 'style_id': "operation"},

            {'text': '^', 'row': 4, 'col': 0, 'style_id': "operation"},
            {'text': '0', 'row': 4, 'col': 1},
            {'text': '.', 'row': 4, 'col': 2},
            {'text': '√', 'row': 4, 'col': 3, 'style_id': "operation"},

            {'text': 'C', 'row': 5, 'col': 0, 'style_id': "clear", 'action': self._clear_button_pressed},
            {'text': '=', 'row': 5, 'col': 1, 'style_id': "solve", 'col_span': 3, 'action': self._solve_button_pressed},
        ]

        for config in button_configs:
            button_text = config["text"]
            row = config['row']
            col = config['col']
            style_id = config.get('style_id')
            col_span = config.get('col_span', 1)
            action = config.get('action')

            button_slot: Callable[[str], None]
            if action:
                button_slot = partial(action, button_text)
            else:
                button_slot = partial(self._append_to_expression, button_text)

            new_button = self._create_button(button_text, button_slot, style_id)
            grid_layout.addWidget(new_button, row, col, 1, col_span)
        return grid_layout

    def _append_to_expression(self, text: str):
        temp_cursor_pos = self._last_cursor_position
        equation = self._display_input.text()
        left_part = equation[:temp_cursor_pos]
        right_part = equation[temp_cursor_pos:]
        new_text = (left_part + text + right_part)
        self._display_input.setText(new_text)
        self._display_input.setFocus()
        self._display_input.setCursorPosition(temp_cursor_pos + len(text))
        self._update_display_and_solution()

    def _clear_button_pressed(self, button_text: str):
        if button_text == "AC":
            self._display_input.setText("")
            self._display_input.setFocus()
        elif button_text == "C":
            current_text = self._display_input.text()
            if not current_text:
                return
            temp_cursor_pos = self._last_cursor_position
            new_text = current_text[:temp_cursor_pos - 1] + \
                       current_text[temp_cursor_pos:]
            self._display_input.setText(new_text)
            self._display_input.setFocus()
            self._display_input.setCursorPosition(max(0, temp_cursor_pos - 1))
        self._update_display_and_solution()

    def _show_error_dialog(self):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Critical)
        msg.setText(self.logic.current_error)
        msg.setWindowTitle("Error")
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec_()

    def _solve_button_pressed(self, _: str): # The text argument is not used here
        self._update_display_and_solution()
        if self.logic.current_error:
            self._show_error_dialog()
            self._display_input.setFocus()
            return

        result = self._display_solution.text()
        if self._is_convert_mode: # If in convert mode, result is compound, keep original
            pass
        elif result and self.logic.current_equation: # Only set if there's a valid result
            self._display_solution.setText("")
            self._display_input.setText(result)
        self._display_input.setFocus()
        self._display_input.setCursorPosition(len(self._display_input.text()))


    def _create_button(
        self,
        text: str,
        slot: Callable[..., Any],
        style_id: str | None,
    ) -> QPushButton:
        button = QPushButton(text)
        button.clicked.connect(slot)
        if style_id:
            button.setObjectName(style_id)
        return button

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyWindow()
    window.show()
    sys.exit(app.exec_())

import ast
import operator

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label

Window.clearcolor = (0.08, 0.08, 0.1, 1)

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
}


def safe_eval(expression):
    """Evaluate a basic math expression without using eval()."""
    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](walk(node.left), walk(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](walk(node.operand))
        raise ValueError("bad expression")

    return walk(ast.parse(expression, mode="eval"))


def format_number(value):
    if isinstance(value, float):
        if value == int(value) and abs(value) < 1e15:
            return str(int(value))
        return f"{value:.10g}"
    return str(value)


class CalculatorApp(App):
    title = "Calculator"

    def build(self):
        self.expression = ""
        root = BoxLayout(orientation="vertical", padding=10, spacing=10)

        self.display = Label(
            text="0",
            font_size="56sp",
            halign="right",
            valign="middle",
            size_hint=(1, 0.28),
        )
        self.display.bind(size=lambda w, s: setattr(w, "text_size", s))
        root.add_widget(self.display)

        grid = GridLayout(cols=4, spacing=8, size_hint=(1, 0.72))
        layout = [
            ("C", 1), ("<", 1), ("/", 1), ("*", 1),
            ("7", 1), ("8", 1), ("9", 1), ("-", 1),
            ("4", 1), ("5", 1), ("6", 1), ("+", 1),
            ("1", 1), ("2", 1), ("3", 1), ("=", 1),
        ]
        for label, _ in layout:
            grid.add_widget(self.make_button(label))
        grid.add_widget(self.make_button("0"))
        grid.add_widget(self.make_button("."))
        grid.add_widget(self.make_button("("))
        grid.add_widget(self.make_button(")"))

        root.add_widget(grid)
        return root

    def make_button(self, label):
        is_op = label in "/*-+="
        is_clear = label in ("C", "<")
        if label == "=":
            color = (0.95, 0.55, 0.1, 1)
        elif is_op:
            color = (0.25, 0.3, 0.45, 1)
        elif is_clear:
            color = (0.5, 0.2, 0.2, 1)
        else:
            color = (0.2, 0.2, 0.25, 1)
        btn = Button(
            text=label,
            font_size="30sp",
            background_normal="",
            background_color=color,
        )
        btn.bind(on_release=self.on_press)
        return btn

    def on_press(self, button):
        key = button.text
        if key == "C":
            self.expression = ""
        elif key == "<":
            self.expression = self.expression[:-1]
        elif key == "=":
            self.calculate()
            return
        else:
            self.expression += key
        self.display.text = self.expression or "0"

    def calculate(self):
        if not self.expression:
            return
        try:
            result = format_number(safe_eval(self.expression))
        except ZeroDivisionError:
            result = "Can't divide by 0"
            self.expression = ""
            self.display.text = result
            return
        except Exception:
            self.display.text = "Error"
            self.expression = ""
            return
        self.expression = result
        self.display.text = result


if __name__ == "__main__":
    CalculatorApp().run()

#!/usr/bin/env python3
"""
Mini Python Agent Project

A tiny command-line AI-agent-style assistant.
It demonstrates the core Agent loop:
1. Understand user intent
2. Select a tool
3. Execute the tool
4. Return result
5. Keep simple memory

Run:
    python mini_agent.py

Example inputs:
    计算 23 * (7 + 5)
    帮我记一下 明天提交作业
    查看待办
    删除待办 1
    查找 .py 文件
    退出
"""

import ast
import operator
from pathlib import Path
from datetime import datetime


class SafeCalculator:
    """A small safe calculator for arithmetic expressions."""

    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def calculate(self, expression: str):
        try:
            tree = ast.parse(expression, mode="eval")
            return self._eval(tree.body)
        except Exception as exc:
            return f"计算失败：{exc}"

    def _eval(self, node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value

        if isinstance(node, ast.BinOp):
            op_type = type(node.op)
            if op_type not in self.OPERATORS:
                raise ValueError("不支持的运算符")
            left = self._eval(node.left)
            right = self._eval(node.right)
            return self.OPERATORS[op_type](left, right)

        if isinstance(node, ast.UnaryOp):
            op_type = type(node.op)
            if op_type not in self.OPERATORS:
                raise ValueError("不支持的一元运算符")
            return self.OPERATORS[op_type](self._eval(node.operand))

        raise ValueError("只允许数字和基础四则运算")


class TodoMemory:
    """Simple file-based memory for todo items."""

    def __init__(self, file_path="agent_memory.txt"):
        self.file_path = Path(file_path)
        self.file_path.touch(exist_ok=True)

    def add(self, item: str) -> str:
        item = item.strip()
        if not item:
            return "你想让我记什么？"

        with self.file_path.open("a", encoding="utf-8") as f:
            f.write(item + "\n")
        return f"已记下：{item}"

    def list_items(self) -> str:
        items = self._read_items()
        if not items:
            return "当前没有待办。"

        lines = ["当前待办："]
        for index, item in enumerate(items, start=1):
            lines.append(f"{index}. {item}")
        return "\n".join(lines)

    def delete(self, index_text: str) -> str:
        items = self._read_items()
        try:
            index = int(index_text.strip())
        except ValueError:
            return "请提供要删除的待办编号，例如：删除待办 1"

        if index < 1 or index > len(items):
            return "这个编号不存在。"

        removed = items.pop(index - 1)
        self.file_path.write_text("\n".join(items) + ("\n" if items else ""), encoding="utf-8")
        return f"已删除：{removed}"

    def _read_items(self):
        content = self.file_path.read_text(encoding="utf-8")
        return [line.strip() for line in content.splitlines() if line.strip()]


class FileFinder:
    """Find files in current directory."""

    def find(self, keyword: str) -> str:
        keyword = keyword.strip()
        if not keyword:
            keyword = "*"

        base_dir = Path.cwd()
        results = []

        # If user says .py, convert it to *.py
        pattern = f"*{keyword}*" if not keyword.startswith("*") else keyword
        if keyword.startswith("."):
            pattern = f"*{keyword}"

        for path in base_dir.rglob(pattern):
            if path.is_file():
                results.append(str(path.relative_to(base_dir)))
                if len(results) >= 20:
                    break

        if not results:
            return f"没有找到匹配 {keyword!r} 的文件。"

        output = [f"找到以下文件，最多显示 20 个："]
        output.extend(results)
        return "\n".join(output)


class MiniAgent:
    """A rule-based mini agent with tool selection."""

    def __init__(self):
        self.calculator = SafeCalculator()
        self.todo = TodoMemory()
        self.file_finder = FileFinder()

    def run(self):
        print("Mini Agent 已启动。输入'帮助'查看功能，输入'退出'结束。")

        while True:
            user_input = input("\n你：").strip()
            if not user_input:
                continue

            if user_input in {"退出", "exit", "quit", "q"}:
                print("Agent：再见！")
                break

            response = self.handle(user_input)
            print(f"Agent：{response}")

    def handle(self, text: str) -> str:
        """Plan: choose which tool should handle the request."""
        normalized = text.strip()

        if normalized in {"帮助", "help"}:
            return self.help_message()

        if normalized.startswith("计算"):
            expression = normalized.replace("计算", "", 1).strip()
            result = self.calculator.calculate(expression)
            return f"计算结果：{result}"

        if normalized.startswith("帮我记一下"):
            item = normalized.replace("帮我记一下", "", 1).strip()
            return self.todo.add(item)

        if normalized.startswith("记一下"):
            item = normalized.replace("记一下", "", 1).strip()
            return self.todo.add(item)

        if normalized in {"查看待办", "待办", "todo", "list"}:
            return self.todo.list_items()

        if normalized.startswith("删除待办"):
            index_text = normalized.replace("删除待办", "", 1).strip()
            return self.todo.delete(index_text)

        if normalized.startswith("查找"):
            keyword = normalized.replace("查找", "", 1).replace("文件", "").strip()
            return self.file_finder.find(keyword)

        if normalized in {"现在时间", "时间"}:
            return datetime.now().strftime("现在是 %Y-%m-%d %H:%M:%S")

        return (
            "我暂时没理解。你可以试试：\n"
            "- 计算 12 * (3 + 4)\n"
            "- 帮我记一下 明天提交作业\n"
            "- 查看待办\n"
            "- 删除待办 1\n"
            "- 查找 .py 文件"
        )

    def help_message(self) -> str:
        return (
            "我支持这些功能：\n"
            "1. 计算：计算 23 * (7 + 5)\n"
            "2. 记待办：帮我记一下 明天提交作业\n"
            "3. 查看待办：查看待办\n"
            "4. 删除待办：删除待办 1\n"
            "5. 查找文件：查找 .py 文件\n"
            "6. 查看时间：现在时间\n"
            "7. 退出：退出"
        )


if __name__ == "__main__":
    MiniAgent().run()

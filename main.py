from __future__ import annotations

import argparse
import sys
from typing import List, Optional, TextIO


INDENT = "   "


class Entry:
    """base component in the directory tree"""

    def __init__(self, name: str) -> None:
        self._name = name
        self._parent: Optional["Directory"] = None

    @property
    def name(self) -> str:
        return self._name

    @property
    def parent(self) -> Optional["Directory"]:
        return self._parent

    def set_parent(self, parent: "Directory") -> None:
        self._parent = parent

    def render_tree(self, output: TextIO, depth: int) -> None:
        raise NotImplementedError

    def file_count(self, recursive: bool) -> int:
        raise NotImplementedError

    def immediate_file_count(self) -> int:
        return 0

    def enter(self) -> "Directory":
        raise NotADirectoryError(f"{self.name} is not a directory")


class FileEntry(Entry):
    """leaf node representing a file"""

    def render_tree(self, output: TextIO, depth: int) -> None:
        output.write(f"{INDENT * depth}{self.name}\n")

    def file_count(self, recursive: bool) -> int:  # pylint: disable=unused-argument
        return 1

    def immediate_file_count(self) -> int:
        return 1


class Directory(Entry):
    """composite node for directories"""

    def __init__(self, name: str) -> None:
        super().__init__(name)
        self._children: List[Entry] = []

    def add_child(self, child: Entry) -> None:
        child.set_parent(self)
        self._children.append(child)

    def list_names(self) -> List[str]:
        return [child.name for child in self._children]

    def render_tree(self, output: TextIO, depth: int) -> None:
        output.write(f"{INDENT * depth}{self.name}:\n")
        for child in self._children:
            child.render_tree(output, depth + 1)

    def file_count(self, recursive: bool) -> int:
        if recursive:
            return sum(child.file_count(True) for child in self._children)
        return sum(child.immediate_file_count() for child in self._children)

    def enter(self) -> "Directory":
        return self

    def find_child(self, name: str) -> Optional[Entry]:
        for child in self._children:
            if child.name == name:
                return child
        return None


class DirectoryFactory:
    """builds a directory tree from a formatted text file"""

    INDENT_WIDTH = len(INDENT)

    @classmethod
    def create_dir_tree(cls, file_obj: TextIO) -> Directory:
        root: Optional[Directory] = None
        stack: List[tuple[int, Directory]] = []

        for raw_line in file_obj:
            line = raw_line.rstrip("\r\n")
            if not line.strip():
                continue

            indent = cls._count_indent(line)
            depth = indent // cls.INDENT_WIDTH
            token = line.strip()

            if token.endswith(":"):
                node: Entry = Directory(token[:-1])
            else:
                node = FileEntry(token)

            if depth == 0:
                if root is not None:
                    raise ValueError("Multiple root directories detected")
                if not isinstance(node, Directory):
                    raise ValueError("Root entry must be a directory")
                root = node
                stack = [(depth, node)]
                continue

            while stack and stack[-1][0] >= depth:
                stack.pop()
            if not stack:
                raise ValueError("Invalid indentation structure")

            parent_dir = stack[-1][1]
            parent_dir.add_child(node)

            if isinstance(node, Directory):
                stack.append((depth, node))

        if root is None:
            raise ValueError("Directory file was empty")
        return root

    @staticmethod
    def _count_indent(line: str) -> int:
        indent = len(line) - len(line.lstrip(" "))
        if indent % len(INDENT) != 0:
            raise ValueError("Indentation must use multiples of three spaces")
        return indent


class Explorer:
    """handles user commands over the directory tree"""

    def __init__(self, root: Directory) -> None:
        self.current = root

    def process(self, input_stream: TextIO, output: TextIO) -> None:
        while True:
            output.write(f"{self.current.name}> ")
            output.flush()
            line = input_stream.readline()
            if line == "":
                break

            command_line = line.strip()
            if not command_line:
                continue

            parts = command_line.split()
            command = parts[0]
            args = parts[1:]

            if command == "q" and not args:
                break
            if command == "list" and not args:
                self._list(output)
            elif command == "listall" and not args:
                self._listall(output)
            elif command == "count" and not args:
                self._count(output, recursive=False)
            elif command == "countall" and not args:
                self._count(output, recursive=True)
            elif command == "chdir" and len(args) == 1:
                self._chdir(args[0], output)
            elif command == "up" and not args:
                self._up(output)
            else:
                output.write("invalid command\n")

    def _list(self, output: TextIO) -> None:
        names = self.current.list_names()
        output.write(" ".join(names))
        output.write("\n")

    def _listall(self, output: TextIO) -> None:
        self.current.render_tree(output, 0)

    def _count(self, output: TextIO, recursive: bool) -> None:
        output.write(f"{self.current.file_count(recursive)}\n")

    def _chdir(self, name: str, output: TextIO) -> None:
        target = self.current.find_child(name)
        if target is None:
            output.write("no such directory\n")
            return
        try:
            self.current = target.enter()
        except NotADirectoryError:
            output.write("no such directory\n")

    def _up(self, output: TextIO) -> None:
        if self.current.parent is None:
            output.write("no such directory\n")
        else:
            self.current = self.current.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Directory Explorer")
    parser.add_argument(
        "source",
        nargs="?",
        default="directory.txt",
        help="path to the directory description file (default: directory.txt)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    with open(args.source, encoding="utf-8") as file_obj:
        root = DirectoryFactory.create_dir_tree(file_obj)
    explorer = Explorer(root)
    explorer.process(sys.stdin, sys.stdout)


if __name__ == "__main__":
    main()



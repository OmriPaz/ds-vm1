from enum import Enum


class CommandType(str, Enum):
    C_ARITHMETIC = "C_ARITHMETIC"
    C_PUSH = "C_PUSH"
    C_POP = "C_POP"
    C_LABEL = "C_LABEL"
    C_GOTO = "C_GOTO"
    C_IF = "C_IF"
    C_FUNCTION = "C_FUNCTION"
    C_RETURN = "C_RETURN"
    C_CALL = "C_CALL"


ARITHMETIC_COMMANDS = {"add", "sub", "neg", "eq", "gt", "lt", "and", "or", "not"}

COMMAND_TYPES = {
    "push":     CommandType.C_PUSH,
    "pop":      CommandType.C_POP,
    "label":    CommandType.C_LABEL,
    "goto":     CommandType.C_GOTO,
    "if-goto":  CommandType.C_IF,
    "function": CommandType.C_FUNCTION,
    "return":   CommandType.C_RETURN,
    "call":     CommandType.C_CALL,
}


class Parser:
    def __init__(self, input_path):
        self.input_path = input_path
        self.lines = []
        with open(input_path, "r") as f:
            for rawLine in f:
                line = rawLine.split("//", 1)[0] # drop comments
                line = line.strip()
                if line:
                    self.lines.append(line)
        self.index = -1  # Index of last line read
        self.current = None

    def hasMoreLines(self):
        return self.index + 1 < len(self.lines)

    def advance(self):
        self.index += 1
        self.current = self.lines[self.index].split()

    def commandType(self):
        cmd = self.current[0]
        if cmd in ARITHMETIC_COMMANDS:
            return CommandType.C_ARITHMETIC
        return COMMAND_TYPES[cmd]

    def arg1(self):
        if self.commandType() == CommandType.C_ARITHMETIC:
            return self.current[0]
        return self.current[1]

    def arg2(self):
        return int(self.current[2])

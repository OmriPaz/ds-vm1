import os

SEGMENTS = {"local": "LCL", "argument": "ARG", "this": "THIS", "that": "THAT"}
TEMP_BASE = 5
POINTER_BASE = 3

UNARY = {"neg": "M=-M", "not": "M=!M"}
BINARY = {"add": "M=D+M", "sub": "M=M-D", "and": "M=D&M", "or": "M=D|M"}
COMPARE = {"eq": "JEQ", "gt": "JGT", "lt": "JLT"}

LABEL_CMP_PREFIX = "CMP_TRUE"


class CodeWriter:
    def __init__(self, output_path):
        self.out = open(output_path, "w")
        self.file_name = None
        self.label_count = 0

    def _emit(self, *lines):
        for line in lines:
            self.out.write(line + "\n")

    def _push_d(self):
        self._emit("@SP", "A=M", "M=D", "@SP", "M=M+1")

    def _pop_d(self):
        self._emit("@SP", "AM=M-1", "D=M")

    def writeArithmetic(self, command):
        if command in UNARY:
            self._emit("@SP", "A=M-1", UNARY[command])
        elif command in BINARY:
            self._pop_d()
            self._emit("@SP", "A=M-1", BINARY[command])
        elif command in COMPARE:
            self._pop_d()
            self._emit("@SP", "A=M-1", "D=M-D",
                       "M=-1",  # Assume True
                       f"@{LABEL_CMP_PREFIX}_{self.label_count}",
                       f"D;{COMPARE[command]}",
                       "@SP", "A=M-1", "M=0",  # False Branch
                       f"({LABEL_CMP_PREFIX}_{self.label_count})")
            self.label_count += 1

    def writePushPop(self, command, segment, index):
        if command == "push" and segment == "constant":
            self._emit(f"@{index}", "D=A")
            self._push_d()
        elif command == "push" and segment in SEGMENTS:
            self._emit(f"@{index}" , "D=A", f"@{SEGMENTS[segment]}", "A=D+M", "D=M")
            self._push_d()
        elif command == "pop" and segment in SEGMENTS:
            self._emit(f"@{index}", "D=A", f"@{SEGMENTS[segment]}", "D=D+M", "@R13", "M=D")
            self._pop_d()
            self._emit("@R13", "A=M", "M=D")
        elif command == "push" and segment == "temp":
            self._emit(f"@{TEMP_BASE+index}","D=M")
            self._push_d()
        elif command == "pop" and segment == "temp":
            self._pop_d()
            self._emit(f"@{TEMP_BASE+index}", "M=D")
        elif command == "push" and segment == "pointer":
            self._emit(f"@{POINTER_BASE+index}","D=M")
            self._push_d()
        elif command == "pop" and segment == "pointer":
            self._pop_d()
            self._emit(f"@{POINTER_BASE+index}", "M=D")
        elif command == "push" and segment == "static":
            self._emit(f"@{self.file_name}.{index}","D=M")
            self._push_d()
        elif command == "pop" and segment == "static":
            self._pop_d()
            self._emit(f"@{self.file_name}.{index}", "M=D")
        else:
            raise ValueError(f"Unknown command: {command} {segment}")

    def setFileName(self, vm_path):
        self.file_name = os.path.basename(vm_path)
        self.file_name = os.path.splitext(self.file_name)[0]

    def close(self):
        self.out.close()
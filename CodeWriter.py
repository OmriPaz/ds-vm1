import os

# ORDER IS IMPORTANT HERE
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
        self.current_function = ""

    def _emit(self, *lines):
        for line in lines:
            self.out.write(line + "\n")

    def _push_d(self):
        self._emit("@SP", "A=M", "M=D", "@SP", "M=M+1")

    def _pop_d(self):
        self._emit("@SP", "AM=M-1", "D=M")

    def _push_state(self):
        for seg in SEGMENTS.values():
            self._emit(f"@{seg}", "D=M")
            self._push_d()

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

    def writeLabel(self, label):
        self._emit(f"({self.current_function}${label})")

    def writeGoto(self, label):
        self._emit(f"@{self.current_function}${label}", "0;JMP")

    def writeIf(self, label):
        self._pop_d()  # Assume output is valid
        self._emit(f"@{self.current_function}${label}", "D;JNE")

    def writeCall(self, functionName, nArgs):
        ret = f"{self.current_function}$ret.{self.label_count}"
        self.label_count += 1
        self._emit(f"@{ret}", "D=A")
        self._push_d()
        self._push_state()
        self._emit("@SP", "D=M", "@LCL", "M=D", "@ARG", "M=D",
                   f"@{nArgs + 5}", "D=A", "@ARG", "M=M-D")
        self._emit(f"@{functionName}", "0;JMP")
        self._emit(f"({ret})")
    
    def writeFunction(self, functionName, nVars):
        self.current_function = functionName
        self._emit(f"({functionName})")
        for _ in range(nVars):
            self._emit("@0", "D=A")
            self._push_d()

    def writeReturn(self):
        # endFrame
        self._emit("@LCL", "D=M", "@R13", "M=D")
        # Return address
        self._emit("@R13", "D=M", "@5", "A=D-A", "D=M", "@R14", "M=D")
        self._pop_d()
        self._emit("@ARG", "A=M", "M=D", "D=A", "@SP", "M=D+1")
        for idx, seg in enumerate(('THAT', 'THIS', 'ARG', 'LCL')):
            self._emit("@R13", "D=M", f"@{idx+1}", "A=D-A",
                       "D=M", f"@{seg}", "M=D")
        self._emit("@R14", "A=M", "0;JMP")

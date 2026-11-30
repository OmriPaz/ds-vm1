import sys
import os.path
from parser import Parser, CommandType
from CodeWriter import CodeWriter

def main():
    """ Main program """
    input_path = sys.argv[1]
    output_path = os.path.splitext(input_path)[0] + ".asm"
    my_code_writer = CodeWriter(output_path)
    # Check if dir or single file

    my_code_writer.close()

def translate_file(path, my_code_writer):
    my_parser = Parser(path)
    my_code_writer.setFileName(path)
    while my_parser.hasMoreLines():
        my_parser.advance()
        command_type = my_parser.commandType()
        if command_type == CommandType.C_PUSH:
            my_code_writer.writePushPop("push", my_parser.arg1(), my_parser.arg2())
        elif command_type == CommandType.C_POP:
            my_code_writer.writePushPop("pop", my_parser.arg1(), my_parser.arg2())
        elif command_type == CommandType.C_ARITHMETIC:
            my_code_writer.writeArithmetic(my_parser.arg1())
        elif command_type == CommandType.C_IF:
            my_code_writer.writeIf(my_parser.arg1())
        elif command_type == CommandType.C_GOTO:
            my_code_writer.writeGoto(my_parser.arg1())
        elif command_type == CommandType.C_LABEL:
            my_code_writer.writeLabel(my_parser.arg1())
        elif command_type == CommandType.C_CALL:
            my_code_writer.writeCall(my_parser.arg1(), my_parser.arg2())
        elif command_type == CommandType.C_FUNCTION:
            my_code_writer.writeFunction(my_parser.arg1(), my_parser.arg2())
        elif command_type == CommandType.C_RETURN:
            my_code_writer.writeReturn()


if __name__ == "__main__":
    main()
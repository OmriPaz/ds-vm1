import sys
import os.path
from parser import Parser, CommandType
from CodeWriter import CodeWriter

def main():
    """ Main program """
    input_path = sys.argv[1]
    output_path = os.path.splitext(input_path)[0] + ".asm"
    my_parser = Parser(input_path)
    my_code_writer = CodeWriter(output_path)
    my_code_writer.setFileName(input_path) 
    while my_parser.hasMoreLines():
        my_parser.advance()
        command_type = my_parser.commandType()
        if command_type == CommandType.C_PUSH:
            my_code_writer.writePushPop("push", my_parser.arg1(), my_parser.arg2())
        elif command_type == CommandType.C_POP:
            my_code_writer.writePushPop("pop", my_parser.arg1(), my_parser.arg2())
        elif command_type == CommandType.C_ARITHMETIC:
            my_code_writer.writeArithmetic(my_parser.arg1())
    my_code_writer.close()



if __name__ == "__main__":
    main()
from typing import Optional
from enum import Enum, auto
import sys
import pathlib

class CommandType(Enum):
    C_ARITHETIC=auto()
    C_PUSH=auto()
    C_POP=auto()
    C_LABEL=auto()
    C_GOTO=auto()
    C_IF=auto()
    C_FUNCTION=auto()
    C_RETURN=auto()
    C_CALL=auto()


SEGMENT_MAP = {
    "local":"LCL",
    "argument":"ARG",
    "this":"THIS",
    "that":"THAT",
}

SEGMENT_INDEX_MAP = {
    "constant": 0,
    "pointer": 3,

}

class Parser:
    contents: list[str]
    current_instr: int
    next_isntr: Optional[int]

    def _valid_line(self, line: str) -> bool:
        if len(line)==0 or "//" in line:
            return False
        return True
    
    def _find_next_instr_idx(self, current_idx: int) -> Optional[int]:
        i = current_idx+1
        while i < len(self.contents):
            if self._valid_line(self.contents[i]):
                return i
            i = i+1
        return None
    
    def __init__(self, in_file):
        with open(in_file, "r") as file:
            self.contents = [l.strip() for l in file.readlines()]
        self.current_instr = -1
        self.next_isntr = self._find_next_instr_idx(self.current_instr)

    
    def hasMoreLines(self) -> bool:
        return self.next_isntr is not None
    
    def advance(self):
        self.current_instr = self.next_isntr
        self.next_isntr = self._find_next_instr_idx(self.current_instr)
    
    def commandType(self) -> CommandType:
        instr = self.contents[self.current_instr]
        if " " in instr:
            idx = instr.index(" ")
        else:
            idx = len(instr)
        match instr[:idx]:
            case "push":
                return CommandType.C_PUSH
            case "pop":
                return CommandType.C_POP
            case "add"|"sub"|"neg"|"eq"|"gt"|"lt"|"and"|"or"|"not":
                return CommandType.C_ARITHETIC
            case _:
                raise ValueError
            
    def arg1(self) -> str:
        instr = self.contents[self.current_instr]
        if " " in instr:
            lidx = instr.index(" ")
            ridx = instr.rindex(" ")
            return instr[lidx+1:ridx]
        else:
            return instr
        
    def arg2(self) -> int:
        instr = self.contents[self.current_instr]
        ridx = instr.rindex(" ")
        return int(instr[ridx+1:])
    

class CodeWriter:
    def __init__(self, out_file: pathlib.Path):
        self.out_file = open(out_file, "w")
        self.label_count = 0
        self.name = out_file.stem

    def close(self):
        self.out_file.close()

    def writePushPop(self, command: CommandType, segment: str, index: int):
        if command == CommandType.C_POP:
            if segment == "temp":
                base_index = 5+index
                index_instrs = f"""
                @{base_index}
                """
            elif segment == "pointer":
                base_index = 3 + index
                index_instrs = f"""
                @{base_index}
                """
            elif segment == "static":
                index_label = f"{self.name}.{index}"
                index_instrs = f"""
                @{index_label}
                """
            else:
                index_instrs = f"""
                @R13
                M=D
                @{SEGMENT_MAP[segment]}
                D=M
                @{index}
                D=D+A
                @R14
                M=D
                @R13
                D=M
                @R14
                A=M
                """
            instrs = f"""
            // pop {segment} {index}
            @SP
            M=M-1
            A=M
            D=M
            {index_instrs}
            M=D
            """
        elif command == CommandType.C_PUSH:
            if segment == "constant":
                select_instrs = f"""
                @{index}
                D=A
                """
            elif segment == "temp":
                select_instrs = f"""
                @{index+5}
                D=M
                """
            elif segment == "pointer":
                select_instrs = f"""
                @{index+3}
                D=M
                """
            elif segment == "static":
                index_label = f"{self.name}.{index}"
                select_instrs = f"""
                @{index_label}
                D=M
                """
            else:
                select_instrs = f"""
                @{SEGMENT_MAP[segment]}
                D=M
                @{index}
                A=D+A
                D=M
                """
            instrs = f"""
            // push {segment} {index}
            {select_instrs}
            @SP
            A=M
            M=D
            @SP
            M=M+1
            """

        self.out_file.write(instrs)

    def getLabel(self) -> str:
        i = self.label_count
        self.label_count = i+1
        return f"LABEL_{i}"

    def writeArithmetic(self, command: str):
        match command:
            case "add":     
                instrs = """
                // add
                @SP
                M=M-1
                A=M
                D=M
                @SP
                A=M-1
                M=D+M
                """
            case "sub":
                instrs = """
                // sub
                @SP
                M=M-1
                A=M
                D=M
                @SP
                A=M-1
                M=M-D
                """
            case "neg":
                instrs = """
                // neg
                @SP
                A=M-1
                M=-M
                """
            case "not":
                instrs = """
                // not
                @SP
                A=M-1
                M=!M
                """
            case "eq":
                iftrue_label = self.getLabel()
                done_label = self.getLabel()
                instrs = f"""
                // eq
                @SP
                M=M-1
                A=M
                D=M
                @SP
                A=M-1
                D=M-D
                @{iftrue_label}
                D;JEQ
                //False
                @SP
                A=M-1
                M=0
                @{done_label}
                0;JMP
                ({iftrue_label})
                @SP
                A=M-1
                M=-1
                ({done_label})
                """
            case "gt":
                iftrue_label = self.getLabel()
                done_label = self.getLabel()
                instrs = f"""
                // gt
                @SP
                M=M-1
                A=M
                D=M
                @SP
                A=M-1
                D=M-D
                @{iftrue_label}
                D;JGT
                //False
                @SP
                A=M-1
                M=0
                @{done_label}
                0;JMP
                ({iftrue_label})
                @SP
                A=M-1
                M=-1
                ({done_label})
                """
            case "lt":
                iftrue_label = self.getLabel()
                done_label = self.getLabel()
                instrs = f"""
                // lt
                @SP
                M=M-1
                A=M
                D=M
                @SP
                A=M-1
                D=M-D
                @{iftrue_label}
                D;JLT
                //False
                @SP
                A=M-1
                M=0
                @{done_label}
                0;JMP
                ({iftrue_label})
                @SP
                A=M-1
                M=-1
                ({done_label})
                """
            case "and":
                instrs = """
                // and
                @SP
                M=M-1
                A=M
                D=M
                @SP
                A=M-1
                M=D&M
                """
            case "or":
                instrs = """
                // or
                @SP
                M=M-1
                A=M
                D=M
                @SP
                A=M-1
                M=D|M
                """
        self.out_file.write(instrs)

    def writeEndLoop(self):
        instrs = """
        (END)
        @END
        0;JMP
        """
        self.out_file.write(instrs)

def translate(in_file, out_file):
    parser = Parser(in_file)
    cw = CodeWriter(out_file)

    while parser.hasMoreLines():
        parser.advance()
        instr_type = parser.commandType()
        match instr_type:
            case CommandType.C_POP|CommandType.C_PUSH:
                cw.writePushPop(instr_type, parser.arg1(), parser.arg2())
            case CommandType.C_ARITHETIC:
                cw.writeArithmetic(parser.arg1())
    cw.writeEndLoop()
    cw.close()

if __name__ == "__main__":
    in_file = pathlib.Path(sys.argv[1])
    out_file = in_file.parent / (in_file.stem + ".asm")
    translate(in_file, out_file)

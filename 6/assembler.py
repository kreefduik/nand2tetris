from enum import Enum, auto
import pathlib
import sys

class InstructionType(Enum):
    A_INSTRUCTION = auto()
    C_INSTRUCTION = auto()
    L_INSTRUCTION = auto()

class Parser:
    contents: str
    current_line: int

    def _is_whitespace(self, s:str):
        return (len(s) == 0) or (s[:2] == "//")
    
    def __init__(self, file_path):
        with open(file_path, "r") as file:
            self.contents = [l.strip() for l in file.readlines()]
        
        self.current_line = -1

    def advance(self):
        idx = None
        for i in range(self.current_line+1, len(self.contents)):
            if not self._is_whitespace(self.contents[i]):
                idx = i
                break
        
        if idx is None:
            raise ValueError
        
        self.current_line = idx

    def has_more_lines(self) -> bool:
        for i in range(self.current_line+1, len(self.contents)):
            if not self._is_whitespace(self.contents[i]):
                return True
        return False
    
    def instruction_type(self) -> InstructionType:
        line = self.contents[self.current_line]
        if "@" in line:
            return InstructionType.A_INSTRUCTION
        if "(" in line:
            return InstructionType.L_INSTRUCTION
        return InstructionType.C_INSTRUCTION

    def symbol(self) -> str:
        line = self.contents[self.current_line]
        l = len(line)
        if line[-1] == ")":
            l = l-1
        return line[1:l]
    
    def dest(self) -> str:
        line = self.contents[self.current_line]
        if "=" in line:
            return line[:line.index("=")]
        return ""
    
    def comp(self) -> str:
        line = self.contents[self.current_line]
        if "=" in line:
            start = line.index("=")+1
        else:
            start = 0
        
        if ";" in line:
            end = line.index(";")
        else:
            end = len(line)
        return line[start:end]
    
    def jump(self) -> str:
        line = self.contents[self.current_line]
        if ";" in line:
            return line[line.index(";")+1:]
        else:
            return ""
    
    def reset(self):
        self.current_line = -1


DEST_CODE_MAP = {
    "":"000",
    "M":"001",
    "D":"010",
    "DM":"011",
    "MD":"011",
    "A":"100",
    "AM":"101",
    "AD":"110",
    "ADM":"111",
}

COMP_CODE_MAP = {
    "0":"0101010",
    "1":"0111111",
    "-1":"0111010",
    "D":"0001100",
    "A":"0110000",
    "M":"1110000",
    "!D":"0001101",
    "!A":"0110001",
    "!M":"1110001",
    "-D":"0001111",
    "-A":"0110011",
    "-M":"1110011",
    "D+1":"0011111",
    "A+1":"0110111",
    "M+1":"1110111",
    "D-1":"0001110",
    "A-1":"0110010",
    "M-1":"1110010",
    "D+A":"0000010",
    "D+M":"1000010",
    "D-A":"0010011",
    "D-M":"1010011",
    "A-D":"0000111",
    "M-D":"1000111",
    "D&A":"0000000",
    "D&M":"1000000",
    "D|A":"0010101",
    "D|M":"1010101",
}

JUMP_CODE_MAP = {
    "":"000",
    "JGT":"001",
    "JEQ":"010",
    "JGE":"011",
    "JLT":"100",
    "JNE":"101",
    "JLE":"110",
    "JMP":"111",
}

def assemble(in_file_path, out_file_path):
    parser = Parser(in_file_path)

    symbol_table = {f"R{i}":i for i in range(16)}
    symbol_table["SP"]=0
    symbol_table["LCL"]=1
    symbol_table["ARG"]=2
    symbol_table["THIS"]=3
    symbol_table["THAT"]=4
    symbol_table["SCREEN"]=16384
    symbol_table["KBD"]=24576

    var_idx = 16
    rom_idx = 0
    while parser.has_more_lines():
        parser.advance()
        if parser.instruction_type() == InstructionType.L_INSTRUCTION:
            symbol_table[parser.symbol()]=rom_idx
        else:
            rom_idx = rom_idx+1
    parser.reset()

    out_lines = []
    while parser.has_more_lines():
        parser.advance()
        if parser.instruction_type() == InstructionType.A_INSTRUCTION:
            symbol = parser.symbol()
            if not symbol[0].isnumeric():
                if symbol not in symbol_table.keys():
                    symbol_table[symbol] = var_idx
                    var_idx = var_idx + 1
                transformed_symbol = symbol_table[symbol]
            else:
                transformed_symbol = int(symbol)
            bin_str = bin(transformed_symbol)[2:].rjust(16,"0")
            out_lines.append(bin_str+"\n")
        elif parser.instruction_type() == InstructionType.C_INSTRUCTION:
            out_lines.append("111"+COMP_CODE_MAP[parser.comp()]+DEST_CODE_MAP[parser.dest()]+JUMP_CODE_MAP[parser.jump()]+"\n")
    
    out_lines[-1]=out_lines[-1][:-1]
    with open(out_file_path, "w") as file:
        file.writelines(out_lines)
    
if __name__ == "__main__":
    path_str = sys.argv[1]
    in_path = pathlib.Path(path_str)
    out_path = in_path.parent / f"{in_path.stem}.hack"
    assemble(in_path, out_path)
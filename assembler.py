
import re
import sys


# 1. SYMBOL TABLE


SYMBOLS = {
    "SP": 0,
    "LCL": 1,
    "ARG": 2,
    "THIS": 3,
    "THAT": 4,
    "SCREEN": 16384,
    "KBD": 24576
}

# Predefined registers R0 to R15
for i in range(16):
    SYMBOLS["R" + str(i)] = i


# ==========================================
# 2. COMP TABLE
# ==========================================

COMP = {
    "0": "0101010",
    "1": "0111111",
    "-1": "0111010",
    "D": "0001100",
    "A": "0110000",
    "M": "1110000",
    "!D": "0001101",
    "!A": "0110001",
    "!M": "1110001",
    "-D": "0001111",
    "-A": "0110011",
    "-M": "1110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "M+1": "1110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "M-1": "1110010",
    "D+A": "0000010",
    "A+D": "0000010",
    "D+M": "1000010",
    "M+D": "1000010",
    "D-A": "0010011",
    "D-M": "1010011",
    "A-D": "0000111",
    "M-D": "1000111",
    "D&A": "0000000",
    "A&D": "0000000",
    "D&M": "1000000",
    "M&D": "1000000",
    "D|A": "0010101",
    "A|D": "0010101",
    "D|M": "1010101",
    "M|D": "1010101"
}


# ==========================================
# 3. DEST TABLE
# ==========================================

DEST = {
    "": "000",
    "M": "001",
    "D": "010",
    "MD": "011",
    "A": "100",
    "AM": "101",
    "AD": "110",
    "AMD": "111"
}


# ==========================================
# 4. JUMP TABLE
# ==========================================

JUMP = {
    "": "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111"
}


# ==========================================
# 5. READ AND CLEAN ASM FILE
# ==========================================

def clean_lines(filename):

    instructions = []

    with open(filename, "r") as file:

        for line_number, line in enumerate(file, 1):

            # Remove comments
            line = line.split("//")[0]

            # Remove whitespace
            line = re.sub(r"\s+", "", line)

            if line:
                instructions.append((line, line_number))

    return instructions


# ==========================================
# 6. FIRST PASS - HANDLE LABELS
# ==========================================

def first_pass(instructions):

    rom_address = 0
    labels = {}

    for instruction, line_number in instructions:

        if instruction.startswith("(") and instruction.endswith(")"):

            label = instruction[1:-1]

            if not re.fullmatch(r"[A-Za-z_.$:][A-Za-z0-9_.$:]*", label):
                raise ValueError(
                    f"Invalid label at line {line_number}"
                )

            if label in SYMBOLS or label in labels:
                raise ValueError(
                    f"Duplicate or reserved label: {label}"
                )

            labels[label] = rom_address

        else:
            rom_address += 1

    SYMBOLS.update(labels)


# ==========================================
# 7. SECOND PASS - TRANSLATE INSTRUCTIONS
# ==========================================

def second_pass(instructions):

    machine_code = []
    next_variable = 16

    for instruction, line_number in instructions:

        # Skip labels
        if instruction.startswith("(") and instruction.endswith(")"):
            continue

        try:

            # A-INSTRUCTION
            if instruction.startswith("@"):

                symbol = instruction[1:]

                if not symbol:
                    raise ValueError("Empty A-instruction")

                if symbol.isdigit():

                    address = int(symbol)

                else:

                    if not re.fullmatch(
                        r"[A-Za-z_.$:][A-Za-z0-9_.$:]*",
                        symbol
                    ):
                        raise ValueError("Invalid symbol")

                    if symbol not in SYMBOLS:

                        if next_variable > 16383:
                            raise ValueError("RAM variable space exhausted")

                        SYMBOLS[symbol] = next_variable
                        next_variable += 1

                    address = SYMBOLS[symbol]

                if not 0 <= address <= 32767:
                    raise ValueError("Address out of range")

                binary = format(address, "016b")

                machine_code.append(binary)

            # C-INSTRUCTION
            else:

                dest = ""
                jump = ""

                if instruction.count("=") > 1:
                    raise ValueError("Invalid destination")

                if instruction.count(";") > 1:
                    raise ValueError("Invalid jump")

                if "=" in instruction:

                    dest, instruction = instruction.split("=")

                if ";" in instruction:

                    comp, jump = instruction.split(";")

                else:

                    comp = instruction

                if not comp:
                    raise ValueError("Missing computation")

                # Normalize destination order
                if len(set(dest)) != len(dest) or any(
                    c not in "ADM" for c in dest
                ):
                    raise ValueError("Invalid destination")

                dest = "".join(c for c in "ADM" if c in dest)

                if comp not in COMP:
                    raise ValueError("Invalid computation: " + comp)

                if dest not in DEST:
                    raise ValueError("Invalid destination")

                if jump not in JUMP:
                    raise ValueError("Invalid jump: " + jump)

                binary = (
                    "111"
                    + COMP[comp]
                    + DEST[dest]
                    + JUMP[jump]
                )

                machine_code.append(binary)

        except ValueError as error:

            raise ValueError(
                f"Line {line_number}: {error}"
            )

    return machine_code


# ==========================================
# 8. ASSEMBLER FUNCTION
# ==========================================

def assemble(input_file, output_file):

    global SYMBOLS

    # Reset symbols for each assembly run
    SYMBOLS = {
        "SP": 0,
        "LCL": 1,
        "ARG": 2,
        "THIS": 3,
        "THAT": 4,
        "SCREEN": 16384,
        "KBD": 24576
    }

    for i in range(16):
        SYMBOLS["R" + str(i)] = i

    instructions = clean_lines(input_file)

    # First pass
    first_pass(instructions)

    # Second pass
    machine_code = second_pass(instructions)

    # Write output file
    with open(output_file, "w") as file:

        file.write("\n".join(machine_code))

        if machine_code:
            file.write("\n")

    print("\nAssembly Successful!")
    print("Input file:", input_file)
    print("Output file:", output_file)
    print("Total instructions:", len(machine_code))


# ==========================================
# 9. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    if len(sys.argv) != 3:

        print("Usage: python assembler.py input.asm output.hack")

    else:

        try:
            assemble(sys.argv[1], sys.argv[2])

        except (ValueError, OSError) as error:
            print("Assembly Error:", error)

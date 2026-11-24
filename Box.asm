
// Box.asm
// K = 23
// Starting row = 23
// Height = 20 rows
// Width = 64 pixels = 4 words per row
// Starting screen address = 17120

(START)
    // Check whether a key is pressed
    @KBD
    D=M
    @BLACK
    D;JGT

    // No key pressed: set color to white
    @color
    M=0
    @SETUP
    0;JMP

(BLACK)
    // Key pressed: set color to black
    @color
    M=-1

(SETUP)
    // Starting address of row 23
    @17120
    D=A
    @ptr
    M=D

    // Total height = 20 rows
    @20
    D=A
    @rows
    M=D

(ROW_LOOP)
    // Four words = 64 pixels
    @4
    D=A
    @cols
    M=D

(WORD_LOOP)
    // Write the selected color to screen
    @color
    D=M
    @ptr
    A=M
    M=D

    // Move to next screen word
    @ptr
    M=M+1

    // Decrease word counter
    @cols
    M=M-1
    D=M
    @WORD_LOOP
    D;JGT

    // Skip remaining 28 words to next screen row
    @28
    D=A
    @ptr
    M=D+M

    // Decrease row counter
    @rows
    M=M-1
    D=M
    @ROW_LOOP
    D;JGT

    // Check keyboard again
    @START
    0;JMP

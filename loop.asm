@5
D=A
@0
M=D

@1
M=0

(LOOP)
@0
D=M

@END
D;JLE

@1
M=M+1

@0
M=M-1

@LOOP
0;JMP

(END)
@1
D=M

@2
M=D

(END_LOOP)
@END_LOOP
0;JMP

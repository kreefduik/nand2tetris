
            // push constant 3030
            
                @3030
                D=A
                
            @SP
            A=M
            M=D
            @SP
            M=M+1
            
            // pop pointer 0
            @SP
            M=M-1
            A=M
            D=M
            
                @3
                
            M=D
            
            // push constant 3040
            
                @3040
                D=A
                
            @SP
            A=M
            M=D
            @SP
            M=M+1
            
            // pop pointer 1
            @SP
            M=M-1
            A=M
            D=M
            
                @4
                
            M=D
            
            // push constant 32
            
                @32
                D=A
                
            @SP
            A=M
            M=D
            @SP
            M=M+1
            
            // pop this 2
            @SP
            M=M-1
            A=M
            D=M
            
                @R13
                M=D
                @THIS
                D=M
                @2
                D=D+A
                @R14
                M=D
                @R13
                D=M
                @R14
                A=M
                
            M=D
            
            // push constant 46
            
                @46
                D=A
                
            @SP
            A=M
            M=D
            @SP
            M=M+1
            
            // pop that 6
            @SP
            M=M-1
            A=M
            D=M
            
                @R13
                M=D
                @THAT
                D=M
                @6
                D=D+A
                @R14
                M=D
                @R13
                D=M
                @R14
                A=M
                
            M=D
            
            // push pointer 0
            
                @3
                D=M
                
            @SP
            A=M
            M=D
            @SP
            M=M+1
            
            // push pointer 1
            
                @4
                D=M
                
            @SP
            A=M
            M=D
            @SP
            M=M+1
            
                // add
                @SP
                M=M-1
                A=M
                D=M
                @SP
                A=M-1
                M=D+M
                
            // push this 2
            
                @THIS
                D=M
                @2
                A=D+A
                D=M
                
            @SP
            A=M
            M=D
            @SP
            M=M+1
            
                // sub
                @SP
                M=M-1
                A=M
                D=M
                @SP
                A=M-1
                M=M-D
                
            // push that 6
            
                @THAT
                D=M
                @6
                A=D+A
                D=M
                
            @SP
            A=M
            M=D
            @SP
            M=M+1
            
                // add
                @SP
                M=M-1
                A=M
                D=M
                @SP
                A=M-1
                M=D+M
                
        (END)
        @END
        0;JMP
        
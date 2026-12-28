
build/fsm.o:     file format elf64-x86-64


Disassembly of section .text.decimal_table:

0000000000000000 <decimal_table>:
   0:	endbr64
   4:	test   rsi,rsi
   7:	je     50 <decimal_table+0x50>
   9:	add    rsi,rdi
   c:	xor    eax,eax
   e:	lea    r8,[rip+0x0]        # 15 <decimal_table+0x15>	11: R_X86_64_PC32	.rodata.fsm_edges-0x4
  15:	lea    rcx,[rip+0x0]        # 1c <decimal_table+0x1c>	18: R_X86_64_PC32	.rodata.fsm_class-0x4
  1c:	nop    DWORD PTR [rax+0x0]
  20:	movzx  edx,BYTE PTR [rdi]
  23:	lea    rax,[rax+rax*4]
  27:	add    rdi,0x1
  2b:	add    rax,r8
  2e:	movzx  edx,BYTE PTR [rcx+rdx*1]
  32:	movzx  eax,BYTE PTR [rax+rdx*1]
  36:	cmp    rsi,rdi
  39:	jne    20 <decimal_table+0x20>
  3b:	lea    rdx,[rip+0x0]        # 42 <decimal_table+0x42>	3e: R_X86_64_PC32	.rodata.fsm_accept-0x4
  42:	movzx  eax,BYTE PTR [rdx+rax*1]
  46:	ret
  47:	nop    WORD PTR [rax+rax*1+0x0]
  50:	xor    eax,eax
  52:	ret

Disassembly of section .text.decimal_switch:

0000000000000000 <decimal_switch>:
   0:	endbr64
   4:	test   rsi,rsi
   7:	je     70 <decimal_switch+0x70>
   9:	movzx  ecx,BYTE PTR [rdi]
   c:	lea    rax,[rip+0x0]        # 13 <decimal_switch+0x13>	f: R_X86_64_PC32	.rodata.fsm_class-0x4
  13:	mov    rdx,rdi
  16:	lea    r8,[rdi+rsi*1]
  1a:	movzx  r9d,BYTE PTR [rax+rcx*1]
  1f:	cmp    r9d,0x2
  23:	je     30 <decimal_switch+0x30>
  25:	xor    ecx,ecx
  27:	cmp    r9d,0x1
  2b:	je     44 <decimal_switch+0x44>
  2d:	mov    eax,ecx
  2f:	ret
  30:	lea    rdx,[rdi+0x1]
  34:	cmp    rsi,0x1
  38:	je     70 <decimal_switch+0x70>
  3a:	movzx  ecx,BYTE PTR [rdi+0x1]
  3e:	cmp    BYTE PTR [rax+rcx*1],0x1
  42:	jne    70 <decimal_switch+0x70>
  44:	lea    rsi,[rdx+0x1]
  48:	cmp    r8,rsi
  4b:	je     158 <decimal_switch+0x158>
  51:	movzx  ecx,BYTE PTR [rdx+0x1]
  55:	movzx  ecx,BYTE PTR [rax+rcx*1]
  59:	cmp    cl,0x3
  5c:	je     e8 <decimal_switch+0xe8>
  62:	cmp    cl,0x4
  65:	je     80 <decimal_switch+0x80>
  67:	cmp    cl,0x1
  6a:	je     78 <decimal_switch+0x78>
  6c:	nop    DWORD PTR [rax+0x0]
  70:	xor    ecx,ecx
  72:	mov    eax,ecx
  74:	ret
  75:	nop    DWORD PTR [rax]
  78:	mov    rdx,rsi
  7b:	jmp    44 <decimal_switch+0x44>
  7d:	nop    DWORD PTR [rax]
  80:	lea    rsi,[rdx+0x2]
  84:	cmp    r8,rsi
  87:	je     70 <decimal_switch+0x70>
  89:	movzx  edx,BYTE PTR [rdx+0x2]
  8d:	movzx  edx,BYTE PTR [rax+rdx*1]
  91:	cmp    edx,0x2
  94:	je     d8 <decimal_switch+0xd8>
  96:	xor    ecx,ecx
  98:	cmp    edx,0x1
  9b:	jne    2d <decimal_switch+0x2d>
  9d:	lea    rdx,[rsi+0x1]
  a1:	cmp    r8,rdx
  a4:	je     158 <decimal_switch+0x158>
  aa:	movzx  ecx,BYTE PTR [rsi+0x1]
  ae:	movzx  ecx,BYTE PTR [rax+rcx*1]
  b2:	cmp    ecx,0x1
  b5:	jne    70 <decimal_switch+0x70>
  b7:	add    rdx,0x1
  bb:	cmp    r8,rdx
  be:	je     158 <decimal_switch+0x158>
  c4:	movzx  ecx,BYTE PTR [rdx]
  c7:	movzx  ecx,BYTE PTR [rax+rcx*1]
  cb:	cmp    ecx,0x1
  ce:	je     b7 <decimal_switch+0xb7>
  d0:	xor    ecx,ecx
  d2:	jmp    72 <decimal_switch+0x72>
  d4:	nop    DWORD PTR [rax+0x0]
  d8:	lea    rdx,[rsi+0x1]
  dc:	cmp    r8,rdx
  df:	jne    aa <decimal_switch+0xaa>
  e1:	xor    ecx,ecx
  e3:	jmp    72 <decimal_switch+0x72>
  e5:	nop    DWORD PTR [rax]
  e8:	lea    rcx,[rdx+0x2]
  ec:	cmp    r8,rcx
  ef:	je     70 <decimal_switch+0x70>
  f5:	movzx  ecx,BYTE PTR [rdx+0x2]
  f9:	cmp    BYTE PTR [rax+rcx*1],0x1
  fd:	jne    70 <decimal_switch+0x70>
 103:	lea    rcx,[rdx+0x3]
 107:	cmp    r8,rcx
 10a:	je     158 <decimal_switch+0x158>
 10c:	movzx  edx,BYTE PTR [rdx+0x3]
 110:	movzx  edx,BYTE PTR [rax+rdx*1]
 114:	cmp    edx,0x4
 117:	je     137 <decimal_switch+0x137>
 119:	cmp    edx,0x1
 11c:	jne    70 <decimal_switch+0x70>
 122:	add    rcx,0x1
 126:	cmp    r8,rcx
 129:	je     158 <decimal_switch+0x158>
 12b:	movzx  edx,BYTE PTR [rcx]
 12e:	movzx  edx,BYTE PTR [rax+rdx*1]
 132:	cmp    edx,0x4
 135:	jne    119 <decimal_switch+0x119>
 137:	lea    rsi,[rcx+0x1]
 13b:	cmp    r8,rsi
 13e:	je     70 <decimal_switch+0x70>
 144:	movzx  edx,BYTE PTR [rcx+0x1]
 148:	movzx  edx,BYTE PTR [rax+rdx*1]
 14c:	jmp    91 <decimal_switch+0x91>
 151:	nop    DWORD PTR [rax+0x0]
 158:	mov    ecx,0x1
 15d:	jmp    2d <decimal_switch+0x2d>

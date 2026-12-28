
build/filter.o:     file format elf64-x86-64


Disassembly of section .text.box:

0000000000000000 <box>:
   0:	endbr64
   4:	mov    rdx,rdi
   7:	sub    rdx,rsi
   a:	add    rsi,rdi
   d:	movzx  eax,BYTE PTR [rdx-0x1]
  11:	movzx  ecx,BYTE PTR [rdx]
  14:	movzx  edx,BYTE PTR [rdx+0x1]
  18:	add    eax,ecx
  1a:	add    eax,edx
  1c:	movzx  edx,BYTE PTR [rdi-0x1]
  20:	add    eax,edx
  22:	movzx  edx,BYTE PTR [rdi]
  25:	add    eax,edx
  27:	movzx  edx,BYTE PTR [rdi+0x1]
  2b:	add    eax,edx
  2d:	movzx  edx,BYTE PTR [rsi-0x1]
  31:	add    eax,edx
  33:	movzx  edx,BYTE PTR [rsi]
  36:	add    eax,edx
  38:	movzx  edx,BYTE PTR [rsi+0x1]
  3c:	add    eax,edx
  3e:	imul   rax,rax,0x38e38e39
  45:	shr    rax,0x21
  49:	ret

Disassembly of section .text.tent:

0000000000000000 <tent>:
   0:	endbr64
   4:	mov    rdx,rdi
   7:	sub    rdx,rsi
   a:	add    rsi,rdi
   d:	movzx  ecx,BYTE PTR [rdx]
  10:	movzx  eax,BYTE PTR [rdx-0x1]
  14:	movzx  edx,BYTE PTR [rdx+0x1]
  18:	lea    eax,[rax+rcx*2]
  1b:	add    eax,edx
  1d:	movzx  edx,BYTE PTR [rdi-0x1]
  21:	lea    eax,[rax+rdx*2]
  24:	movzx  edx,BYTE PTR [rdi]
  27:	lea    eax,[rax+rdx*4]
  2a:	movzx  edx,BYTE PTR [rdi+0x1]
  2e:	lea    eax,[rax+rdx*2]
  31:	movzx  edx,BYTE PTR [rsi-0x1]
  35:	add    eax,edx
  37:	movzx  edx,BYTE PTR [rsi]
  3a:	lea    eax,[rax+rdx*2]
  3d:	movzx  edx,BYTE PTR [rsi+0x1]
  41:	add    eax,edx
  43:	shr    eax,0x4
  46:	ret

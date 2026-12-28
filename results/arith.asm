
build/arith.o:     file format elf64-x86-64


Disassembly of section .text.quotient10:

0000000000000000 <quotient10>:
   0:	endbr64
   4:	mov    eax,edi
   6:	mov    edx,0xcccccccd
   b:	imul   rax,rdx
   f:	shr    rax,0x23
  13:	ret

Disassembly of section .text.remainder10:

0000000000000000 <remainder10>:
   0:	endbr64
   4:	mov    eax,edi
   6:	mov    edx,0xcccccccd
   b:	imul   rax,rdx
   f:	shr    rax,0x23
  13:	lea    edx,[rax+rax*4]
  16:	mov    eax,edi
  18:	add    edx,edx
  1a:	sub    eax,edx
  1c:	ret

Disassembly of section .text.quotient7:

0000000000000000 <quotient7>:
   0:	endbr64
   4:	mov    eax,edi
   6:	imul   rax,rax,0x24924925
   d:	shr    rax,0x20
  11:	sub    edi,eax
  13:	shr    edi,1
  15:	add    eax,edi
  17:	shr    eax,0x2
  1a:	ret

Disassembly of section .text.remainder7:

0000000000000000 <remainder7>:
   0:	endbr64
   4:	mov    edx,edi
   6:	mov    eax,edi
   8:	imul   rdx,rdx,0x24924925
   f:	shr    rdx,0x20
  13:	sub    eax,edx
  15:	shr    eax,1
  17:	add    eax,edx
  19:	shr    eax,0x2
  1c:	lea    edx,[rax*8+0x0]
  23:	sub    edx,eax
  25:	mov    eax,edi
  27:	sub    eax,edx
  29:	ret

Disassembly of section .text.signed_quotient10:

0000000000000000 <signed_quotient10>:
   0:	endbr64
   4:	movsxd rax,edi
   7:	sar    edi,0x1f
   a:	imul   rax,rax,0x66666667
  11:	sar    rax,0x22
  15:	sub    eax,edi
  17:	ret

Disassembly of section .text.near10:

0000000000000000 <near10>:
   0:	endbr64
   4:	mov    eax,edi
   6:	mov    edx,0xccccccce
   b:	imul   rax,rdx
   f:	shr    rax,0x23
  13:	ret

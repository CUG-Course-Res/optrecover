
build/dot.o:     file format elf64-x86-64


Disassembly of section .text.dot_scalar:

0000000000000000 <dot_scalar>:
   0:	endbr64
   4:	test   rdx,rdx
   7:	je     30 <dot_scalar+0x30>
   9:	xor    eax,eax
   b:	xor    r8d,r8d
   e:	xchg   ax,ax
  10:	mov    ecx,DWORD PTR [rdi+rax*4]
  13:	imul   ecx,DWORD PTR [rsi+rax*4]
  17:	add    rax,0x1
  1b:	add    r8d,ecx
  1e:	cmp    rdx,rax
  21:	jne    10 <dot_scalar+0x10>
  23:	mov    eax,r8d
  26:	ret
  27:	nop    WORD PTR [rax+rax*1+0x0]
  30:	xor    r8d,r8d
  33:	mov    eax,r8d
  36:	ret

Disassembly of section .text.dot_unrolled:

0000000000000000 <dot_unrolled>:
   0:	endbr64
   4:	mov    rcx,rdx
   7:	push   r12
   9:	mov    r8,rsi
   c:	mov    r9,rdx
   f:	push   rbp
  10:	push   rbx
  11:	and    rcx,0xfffffffffffffffc
  15:	je     a0 <dot_unrolled+0xa0>
  1b:	mov    rdx,rsi
  1e:	mov    rax,rdi
  21:	lea    rbp,[rcx-0x1]
  25:	xor    r10d,r10d
  28:	lea    r12,[rdi+rcx*4]
  2c:	xor    r11d,r11d
  2f:	xor    ebx,ebx
  31:	xor    esi,esi
  33:	nop    DWORD PTR [rax+rax*1+0x0]
  38:	mov    ecx,DWORD PTR [rax]
  3a:	imul   ecx,DWORD PTR [rdx]
  3d:	add    rax,0x10
  41:	add    rdx,0x10
  45:	add    esi,ecx
  47:	mov    ecx,DWORD PTR [rax-0xc]
  4a:	imul   ecx,DWORD PTR [rdx-0xc]
  4e:	add    ebx,ecx
  50:	mov    ecx,DWORD PTR [rax-0x8]
  53:	imul   ecx,DWORD PTR [rdx-0x8]
  57:	add    r11d,ecx
  5a:	mov    ecx,DWORD PTR [rax-0x4]
  5d:	imul   ecx,DWORD PTR [rdx-0x4]
  61:	add    r10d,ecx
  64:	cmp    r12,rax
  67:	jne    38 <dot_unrolled+0x38>
  69:	lea    eax,[rsi+rbx*1]
  6c:	and    rbp,0xfffffffffffffffc
  70:	add    eax,r11d
  73:	lea    rcx,[rbp+0x4]
  77:	add    eax,r10d
  7a:	cmp    rcx,r9
  7d:	jae    93 <dot_unrolled+0x93>
  7f:	nop
  80:	mov    edx,DWORD PTR [rdi+rcx*4]
  83:	imul   edx,DWORD PTR [r8+rcx*4]
  88:	add    rcx,0x1
  8c:	add    eax,edx
  8e:	cmp    r9,rcx
  91:	jne    80 <dot_unrolled+0x80>
  93:	pop    rbx
  94:	pop    rbp
  95:	pop    r12
  97:	ret
  98:	nop    DWORD PTR [rax+rax*1+0x0]
  a0:	xor    eax,eax
  a2:	jmp    7a <dot_unrolled+0x7a>

Disassembly of section .text.dot_auto:

0000000000000000 <dot_auto>:
   0:	endbr64
   4:	mov    rcx,rdi
   7:	test   rdx,rdx
   a:	je     e0 <dot_auto+0xe0>
  10:	lea    rax,[rdx-0x1]
  14:	cmp    rax,0x2
  18:	jbe    e3 <dot_auto+0xe3>
  1e:	mov    rdi,rdx
  21:	xor    eax,eax
  23:	pxor   xmm3,xmm3
  27:	shr    rdi,0x2
  2b:	shl    rdi,0x4
  2f:	nop
  30:	movdqu xmm0,XMMWORD PTR [rcx+rax*1]
  35:	movdqu xmm2,XMMWORD PTR [rsi+rax*1]
  3a:	movdqu xmm1,XMMWORD PTR [rcx+rax*1]
  3f:	movdqu xmm4,XMMWORD PTR [rsi+rax*1]
  44:	add    rax,0x10
  48:	psrlq  xmm0,0x20
  4d:	psrlq  xmm2,0x20
  52:	pmuludq xmm1,xmm4
  56:	pmuludq xmm0,xmm2
  5a:	pshufd xmm1,xmm1,0x8
  5f:	pshufd xmm0,xmm0,0x8
  64:	punpckldq xmm1,xmm0
  68:	paddd  xmm3,xmm1
  6c:	cmp    rax,rdi
  6f:	jne    30 <dot_auto+0x30>
  71:	movdqa xmm0,xmm3
  75:	psrldq xmm0,0x8
  7a:	paddd  xmm3,xmm0
  7e:	movdqa xmm0,xmm3
  82:	psrldq xmm0,0x4
  87:	paddd  xmm3,xmm0
  8b:	movd   eax,xmm3
  8f:	test   dl,0x3
  92:	je     e2 <dot_auto+0xe2>
  94:	mov    rdi,rdx
  97:	and    rdi,0xfffffffffffffffc
  9b:	mov    r9d,DWORD PTR [rcx+rdi*4]
  9f:	imul   r9d,DWORD PTR [rsi+rdi*4]
  a4:	lea    r8,[rdi*4+0x0]
  ac:	add    eax,r9d
  af:	lea    r9,[rdi+0x1]
  b3:	cmp    r9,rdx
  b6:	jae    e2 <dot_auto+0xe2>
  b8:	mov    r9d,DWORD PTR [rcx+r8*1+0x4]
  bd:	imul   r9d,DWORD PTR [rsi+r8*1+0x4]
  c3:	add    rdi,0x2
  c7:	add    eax,r9d
  ca:	cmp    rdi,rdx
  cd:	jae    e2 <dot_auto+0xe2>
  cf:	mov    edx,DWORD PTR [rsi+r8*1+0x8]
  d4:	imul   edx,DWORD PTR [rcx+r8*1+0x8]
  da:	add    eax,edx
  dc:	ret
  dd:	nop    DWORD PTR [rax]
  e0:	xor    eax,eax
  e2:	ret
  e3:	xor    edi,edi
  e5:	xor    eax,eax
  e7:	jmp    9b <dot_auto+0x9b>

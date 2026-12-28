"""Check the small instruction subset, including cases outside its domain."""
import unittest

from optrecover.flow import recover


class FlowTests(unittest.TestCase):
    def test_register_allocation(self):
        # Same u32 quotient. Renaming, independent instructions and a stack
        # temporary change the listing, not the value that reaches eax.
        for x in ["ecx", "esi", "edx"]:
            code = ["push rbp", "mov rbp,rsp", "mov DWORD PTR [rbp-0x4],edi",
                    f"mov {x},0xcccccccd", "mov eax,DWORD PTR [rbp-0x4]",
                    f"imul rax,r{x[1:]}", "shr rax,0x20", "shr eax,0x3",
                    "pop rbp", "ret"]
            self.assertEqual(recover(code), ("multiply", 10))

    def test_direct(self):
        code = ["mov eax,edi", "mov ecx,0x13", "xor edx,edx", "div ecx", "ret"]
        self.assertEqual(recover(code), ("div", 19))
        self.assertIsNone(recover(code[:2] + code[3:]))  # edx is not known zero

    def test_counterexample(self):
        code = ["mov eax,edi", "mov edx,0xccccccce", "imul rax,rdx", "shr rax,0x23", "ret"]
        self.assertIsNone(recover(code))

    def test_preshift(self):
        self.assertEqual(recover(["mov eax,edi", "shr eax,0x2",
                                  "imul rax,rax,0x24924925", "shr rax,0x20", "ret"]),
                         ("preshift", 28))

    def test_truncation(self):
        self.assertIsNone(recover(["mov eax,edi", "imul rax,rax,0x38e38e39",
                                   "mov eax,eax", "shr rax,0x21", "ret"]))

    def test_no_implicit_unsigned_assumption(self):
        self.assertIsNone(recover(["mov rax,rdi", "shr rax,0x3", "ret"]))
        self.assertIsNone(recover(["mov eax,edi", "sar eax,0x3", "ret"]))

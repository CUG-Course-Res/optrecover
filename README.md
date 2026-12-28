# 基于二进制分析的 C 语言编译优化机制研究

计算机系统课程设计 2.4。只改变 GCC 优化等级，比较同一函数在 ELF 目标文件中的机器指令。先看最直观的例子：从 1 加到 100，CPU 真的要做 100 次加法吗？

## 复现

在 Linux x86-64 下安装 GCC、GNU binutils 和 Python 3，在 project 目录运行：

```sh
python3 experiments/compare.py
cat experiments/results.csv
```

脚本分别以 -O0、-O1、-O2 编译 src/examples.c，与独立的 src/check.c 链接并执行断言。全部通过且反汇编字节数与 nm 符号大小一致后，写出 experiments/results.csv 和 experiments/disassembly.txt。后者保留工具版本、文件摘要、测试结果和带机器码的汇编。build/ 只存放可再生成的文件。

## 现场演示

先打开 src/examples.c 的 sum100，再依次运行：

```sh
objdump -drw -Mintel -j .text.sum100 build/O0.o
objdump -drw -Mintel -j .text.sum100 build/O1.o
objdump -drw -Mintel -j .text.sum100 build/O2.o
printf '%d\n' 0x13ba
```

找出低优化版本中跳回循环体的指令，再看另一版是否直接把 5050 写入 eax。用下面的函数名替换 sum100 即可切换案例。

| 函数 | 观察问题 |
|---|---|
| constants | 10 和 20 在何时相加？ |
| times10 | 乘 10 是否需要 imul？ |
| unused | 删除无用乘法后还剩什么？ |
| maximum | 有没有条件跳转？ |
| plus1 | 调用 square 是否还需要 call？ |
| sum100 | 哪一版仍有循环？ |

每个函数独立成节。只统计本函数的静态指令与字节，不计调用目标、链接库及函数间对齐填充。不能由此直接推断运行时间。

## 本次实测

Linux x86-64，Ubuntu GCC 13.3.0，GNU binutils 2.42。三个等级均通过测试。最值得展示的是 sum100：-O0 逐项累加；-O1 保留倒计时，但退出后直接返回 5050；-O2 连倒计时也消失了。其余五个函数的 -O1 与 -O2 机器码相同。

报告见 report/main.pdf。重新排版需安装 XeLaTeX、ctex、Noto Serif SC、Noto Sans SC、Times New Roman 和 Helvetica。在 report 下连续执行两次 xelatex main.tex。若改动实验，请先根据新输出更新正文及表格。

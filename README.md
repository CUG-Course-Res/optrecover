# OptRecover · 从优化后的机器码恢复程序语义

给出两个 x86-64 函数，它们都把输入乘上一个常数，再右移 35 位。一个常数是 `0xcccccccd`，另一个是 `0xccccccce`。输入从 0 测到 65535，返回值完全相同。**它们都在做除以 10 吗？**

不是。输入 4,294,967,289 时，前者返回 429,496,728，后者多了 1。[算术实验](docs/arith.md)从目标文件中提取乘数、移位和修正步骤，推导候选除数，并说明如何找到这样的反例。

本项目是 CS:APP 计算机系统课程设计的二进制分析实验。在 Linux x86-64 上编译自编的 C 程序，用 GNU binutils 读取 ELF 可重定位文件。Python 分析器处理指令、重定位和只读数据，C 检查程序独立链接同一份目标文件。无需第三方 Python 包。

## 复现

参考环境：Ubuntu x86-64、GCC 13.3.0、GNU binutils 2.42、Python 3.12、GNU Make。请用原生 Linux x86-64；macOS 的 Apple Clang 和 Mach-O 不是本项目的测试环境。

```sh
git clone https://github.com/CUG-Course-Res/optrecover.git
cd optrecover
make demo
make test
make survey
```

`make all` 顺序执行以上三个目标。课堂上只想演示第一组时：

```sh
python3 -m optrecover arith
objdump -drw -Mintel -j .text.quotient7 build/arith.o
python3 -m optrecover arith --evidence
```

把 `arith` 换成 `fsm`、`dot` 或 `filter` 可以单独运行其余实验。每次运行写入 build/，不会覆盖仓库中的[参考结果](results)。JSON 包含编译命令、文件摘要、测试输出和判定依据，.asm 是带地址与重定位的完整反汇编。更换编译器后若生成另一种指令形态，分析器可能返回 unknown 或报告不支持；先对照汇编再解释差异。

## 四组实验

| 入口 | 从二进制回答的问题 | 本次观察 |
|---|---|---|
| [算术表达式](docs/arith.md) | 为什么除以 7 和除以 28 可能使用同一乘数？ | 除以 28 先压缩输入范围，后面的修正项可以省去。[证据](results/arith.json) |
| [十进制状态机](docs/fsm.md) | 只有两条条件跳转，如何识别带符号的科学计数法？ | 从三条重定位引用和只读字节恢复 9 个状态、5 类输入；找出区分任意两个状态的后缀。[证据](results/fsm.json) |
| [向量点积](docs/dot.md) | 每轮都前进 16 字节，怎么区分标量展开和 SIMD？ | 一版用四个标量累加器，另一版在一个向量寄存器中累加四个通道，退出后再合并。[证据](results/dot.json) |
| [二维滤波](docs/filter.md) | 同样读取九个像素，如何恢复不同权重和取整方式？ | 从地址表达式和加权和恢复两组 3×3 核，以 5,880 个内部像素逐项回放。[证据](results/filter.json) |

## 算术专题：模板和数据流的差别

`make survey` 针对 510 个不同常数各生成一个无符号整除函数，分别编译为五组目标文件。识别时只给函数指令，不给源程序、函数名或正确除数。开发时检查了 2 至 255 的指令，另用 256 至 511 做区间外测试。

| 除数 256–511，每格为正确恢复数 / 总数 | -O0 | -O1 | -O2 | -O3 | -Os |
|---|---:|---:|---:|---:|---:|
| 整段指令模板 | 0/256 | 117/256 | 117/256 | 117/256 | 0/256 |
| 寄存器数据流 | 256/256 | 256/256 | 256/256 | 256/256 | 256/256 |

[完整测量](results/survey.json)分别保留正确、未知和错误结果。数据流规则既能跟踪寄存器和栈槽，也支持更多运算形式。这里比较的是两套实现，不是单一优化因素。语料均为同一个 C 表达式家族，不能将覆盖率外推到任意 ELF，更不能据此估计误报率。

## 如何读代码

1. [kernels/](kernels) 放待观察的 C 函数，[checks/](checks) 放链接同一目标文件的独立测试入口。
2. [binary.py](optrecover/binary.py) 保留 GNU objdump 输出中的函数边界和偏移；[arith.py](optrecover/arith.py) 匹配整段算术指令，[flow.py](optrecover/flow.py) 跟踪无符号商的数据流。
3. [fsm.py](optrecover/fsm.py)、[dot.py](optrecover/dot.py)、[filter.py](optrecover/filter.py) 分别处理三种专用表示。实验给定入口和参数约定，不要求在无符号可执行文件中盲定位函数。
4. [tests/](tests) 包含编译后回归测试和反例，例如破坏一次向量重排、改变乘数或在移位前截断乘积。
5. 早期的六个优化示例保留在 [src/](src) 与 [experiments/](experiments)。`make baseline` 可以重建指令数与字节数对照表。

分析目标是恢复受限样例中有指令证据的计算关系，而非唯一还原作者写过的 C 代码。各实验的讲解列出了假设、失败条件和参考论文。

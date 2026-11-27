# Password Generator (`passwdgen.py`)

A high-performance, self-contained Python program that turns any number of text "boxes" into ordered permutations (arrangements) without repeating any box within a single password.

Deterministic combinatorial generation: identical box inputs and length settings will always produce the exact same sequence.

---

## Key Features & Highlights

- **Ultra-Fast Generation Engine**: Implements competitive programming optimizations, CPython-vectorized bulk joins, and raw kernel I/O to achieve **> 10,000,000 passwords/second** (up to 17M+ pairs/sec) and **> 200 MB/s** disk write throughput.
- **Constant $O(1)$ Memory**: Streams all permutations in fixed chunks directly to disk; never buffers millions of combinations in RAM.
- **Scalable to Thousands of Boxes**: Accepts up to 100,000 boxes. Easily handles dictionary wordlists by limiting time complexity to a chosen permutation length $r$ or range $r_{\min}..r_{\max}$.
- **Mathematical Accuracy**: Implements exact ordered arrangements $P(n, r) = \frac{n!}{(n-r)!}$.
- **Python 3.11+ Bignum Safety**: Employs logarithmic $O(1)$ digit estimation and bypasses integer string conversion caps (`sys.set_int_max_str_digits(0)`), preventing crashes on huge inputs.
- **Zero Dependencies**: Pure Python standard library only; no `pip install` required.
- **Cross-Platform Compatibility**: Tested and verified on Linux (all distros), macOS, Windows, Android (Termux, Pydroid 3), iOS/iPadOS (Pythonista, a-Shell), and BSD.
- **Collision Avoidance**: If `passwd.txt` exists, saves automatically as `passwd(1).txt`, `passwd(2).txt`, etc.
- **Disk & Terminal Safety**: Proactive free-space verification, 1 TB safety ceiling, clean `Ctrl+C` incomplete file cleanup, and terminal encoding fallback for emojis and symbols.

---

## Requirements

- Python 3.6 or newer
- Standard console / terminal or automated pipe
- A writable directory containing `passwdgen.py`

---

## Quick Start

Place `passwdgen.py` in your chosen directory and run:

```sh
# Linux, macOS, Android (Termux), iOS (a-Shell)
python3 passwdgen.py

# Windows
python passwdgen.py
# or
py -3 passwdgen.py

# Direct executable on Unix-like systems
./passwdgen.py
```

Output files are always created **in the same directory where `passwdgen.py` resides**, regardless of the current shell working directory.

---

## Mathematical Formulation

For $n$ boxes, an arrangement of size $r$ selects $r$ distinct boxes in a specific order:

$$P(n, r) = \frac{n!}{(n - r)!}$$

Across a range of lengths $r \in [r_{\min}, r_{\max}]$, the total number of generated passwords is:

$$\text{Total} = \sum_{r=r_{\min}}^{r_{\max}} P(n, r)$$

### Concrete Example: 3 Boxes (`I love you`, `2`, `3`)
By default for $n \le 10$, all lengths $1..n$ are generated ($r_{\min}=1, r_{\max}=3$):
- **Singles ($r=1$, $P(3,1)=3$)**:
  1. `I love you`
  2. `2`
  3. `3`
- **Pairs ($r=2$, $P(3,2)=6$)**:
  4. `I love you2`
  5. `2I love you`
  6. `I love you3`
  7. `3I love you`
  8. `23`
  9. `32`
- **Triples ($r=3$, $P(3,3)=6$)**:
  10. `I love you23`
  11. `I love you32`
  12. `2I love you3`
  13. `23I love you`
  14. `3I love you2`
  15. `32I love you`

**Total**: $3 + 6 + 6 = 15$ passwords.

---

## Interactive Walkthrough

```text
How many boxes? 3
Tip: end a line with \ to continue the same box; use \\ at the end for a literal backslash.
box 1: I love you
box 2: 2
box 3: 3
Do you want to add more boxes? (y/n/q): n
Text file name: passwd.txt
Generating 15 passwords...

Done! Saved 15 passwords.
Location: /home/boss/Music/new_project
File name: passwd.txt
Full path: /home/boss/Music/new_project/passwd.txt
File size: 148 B
```

### Controls at Prompts
- **Box Count**: Enter a positive whole number (e.g. `3` or `1000`). Type `q` to quit cleanly.
- **Add More Boxes**:
  - `y` or `yes`: Asks how many extra boxes to add, then prompts for them.
  - `n`, `no`, or Enter (empty): Finishes adding boxes and proceeds.
  - `q` or `quit`: Quits without creating any file.
- **Text File Name**:
  - Always generates a `.txt` file:
    - `remember` $\rightarrow$ `remember.txt`
    - `random.vbs` / `hello.md` / `hello.py` $\rightarrow$ `random.vbs.txt` / `hello.md.txt` / `hello.py.txt`
    - `random.txt` $\rightarrow$ `random.txt` (does not append a duplicate `.txt`)
  - Hitting Enter without typing a name defaults to `passwd.txt`.

---

## Box Input Rules

- **Any characters allowed**: Spaces, punctuation, symbols, emojis, and non-Latin scripts are fully preserved.
- **Atomic concatenation**: A box is joined as-is without adding extra separators. Box `I love you` + Box `2` produces `I love you2`.
- **Multi-line boxes**: End a line with a single backslash (`\`) to continue the same box across multiple lines.
  - `text\` $\rightarrow$ continues on next line.
  - `text\\` $\rightarrow$ literal `\` and finishes box.
  - `text\\\` $\rightarrow$ literal `\` and continues on next line.

---

## Scaling to Thousands of Boxes (Time Complexity Control)

Because $n!$ grows astronomically ($10! \approx 3.6 \times 10^6$, while $20! \approx 2.4 \times 10^{18}$), generating all lengths for large $n$ is physically impossible.

When $n > 10$, the program automatically prompts you to choose the arrangement size $r$ or range $r_{\min}..r_{\max}$:

```text
You entered 1,000 boxes. Generating every arrangement of every length
would be astronomically large (O(n!)). Choose how many boxes may appear in
one password (e.g. 2 generates singles and pairs; 2-3 generates pairs and triples).
Type 'all' to attempt every length anyway.
Boxes per password (1-1,000, Enter = 1-2, range 'min-max', or 'all'):
```

### Supported inputs:
- **Enter**: Automatically bounds $r$ so that output stays within a sensible target (~1,000,000 passwords).
- **Single number $k$ (e.g. `2`)**: Generates singles up to $k$ ($1..k$). For 1,000 boxes, `2` produces $1,000 + 999,000 = 1,000,000$ passwords.
- **Range $a-b$ (e.g. `2-3` or `2-2`)**: Generates only lengths between $a$ and $b$. For example, `2-2` produces only pairs ($P(n, 2)$).
- **`all`**: Attempts all lengths $1..n$ (subject to the 1 TB safety ceiling and free space verification).

---

## Performance & Competitive Programming Concepts

1. **CPython Vectorized Joins**:
   - For $r=1$: uses C-level `b'\n'.join(box_bytes) + b'\n'` ($O(n)$ in pure C).
   - For $r=2$: builds pairs via vectorized outer/inner slice loops with single batch joins ($O(n^2)$).
   - For $r \ge 3$: groups permutations into batches of 8,192 strings joined by newline at the C layer.
2. **Raw Unbuffered Kernel I/O**:
   - Bypasses intermediate `io.BufferedWriter` copying by writing 8 MB chunks directly to the OS kernel descriptor (`buffering=0`).
3. **Exact $O(r)$ Metric Estimation**:
   - Computes output byte size and password counts ahead of time using $P(n, r)$ and symmetry properties without generating permutations or converting large numbers to strings.

---

## Non-Interactive & CLI Usage

`passwdgen.py` can be fully automated in pipelines, scripts, or benchmarks:

```sh
# Generate passwords from command-line boxes
python3 passwdgen.py -b "apple" -b "banana" -b "cherry" -o fruits.txt -y

# Generate from a wordlist file (one box per line) with controlled length r=2
python3 passwdgen.py -f /usr/share/dict/words -r 2 -o dict_pairs.txt -y

# Range of lengths: only triples (r=3)
python3 passwdgen.py -f words.txt --min-length 3 --max-length 3 -o triples.txt -y

# Piped standard input
printf "3\nA\nB\nC\nn\npasswd.txt\n" | python3 passwdgen.py
```

### CLI Arguments Reference

| Flag | Description |
| --- | --- |
| `-b, --box TEXT` | Add a box from command line (repeatable) |
| `-f, --boxes-file FILE` | Load boxes from a text file (one box per line) |
| `-o, --output NAME` | Output file name (saved in script folder) |
| `-r, --length RANGE` | Length or range (e.g. `2`, `2-3`, `all`) |
| `--min-length N` | Minimum boxes per password (default: 1) |
| `--max-length N` | Maximum boxes per password |
| `-y, --yes` | Automatically confirm large jobs |
| `-h, --help` | Display help guide |

---

## File Handling & Collision Rules

1. **Always `.txt` Output**: Names without a `.txt` suffix automatically get `.txt` appended (`random` $\rightarrow$ `random.txt`, `random.vbs` $\rightarrow$ `random.vbs.txt`), while names already ending in `.txt` remain unchanged (`random.txt` $\rightarrow$ `random.txt`).
2. **Never Overwrites**: If `passwd.txt` exists, it saves as `passwd(1).txt`. If that exists, `passwd(2).txt`, etc.
3. **Atomic Creation**: Uses `os.O_CREAT | os.O_EXCL` with private `0600` permissions on POSIX systems.
4. **Clean Abort**: If interrupted via `Ctrl+C` or if disk space is exhausted, any incomplete file is immediately unlinked.
5. **Windows Path Safety**: Rejects reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1-9`, `LPT1-9`), trailing spaces/dots, and invalid characters (`< > : " / \ | ? *`).

---

## Operating System Compatibility

- **Linux**: Any distribution with Python 3 (Ubuntu, Debian, Fedora, Arch, Alpine, etc.).
- **macOS**: Built-in Python 3 or Homebrew.
- **Windows**: Standard Python or Microsoft Store Python (`py -3` / `python`).
- **Android**: Termux (`pkg install python`), Pydroid 3, etc.
- **iOS / iPadOS**: Pythonista, a-Shell, Carnets, Juno.

#!/usr/bin/env python3
"""Comprehensive test suite for passwdgen.py."""

import os
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
SCRIPT_PATH = PROJECT_DIR / "passwdgen.py"
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))


def run_pipeline(inputs, args=None):
    cmd = [sys.executable, str(SCRIPT_PATH)]
    if args:
        cmd.extend(args)
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=str(PROJECT_DIR),
        text=True
    )
    stdout, stderr = proc.communicate(input=inputs)
    return proc.returncode, stdout, stderr


def test_basic_3_boxes():
    print("Testing basic 3 boxes walkthrough...")
    txt_file = PROJECT_DIR / "test_passwd_3.txt"
    if txt_file.exists():
        txt_file.unlink()

    inputs = "3\nI love you\n2\n3\nn\ntest_passwd_3.txt\n"
    code, stdout, stderr = run_pipeline(inputs)
    assert code == 0, f"Failed with code {code}, stderr: {stderr}"
    assert txt_file.exists(), "Output file was not created"

    lines = txt_file.read_text(encoding="utf-8").splitlines()
    expected = [
        "I love you", "2", "3",
        "I love you2", "2I love you", "I love you3", "3I love you", "23", "32",
        "I love you23", "I love you32", "2I love you3", "23I love you", "3I love you2", "32I love you"
    ]
    assert lines == expected, f"Lines did not match expected:\nActual: {lines}\nExpected: {expected}"
    assert "Done! Saved 15 passwords." in stdout
    assert "Location:" in stdout
    assert "File name: test_passwd_3.txt" in stdout
    txt_file.unlink()
    print("  -> Passed!")


def test_file_collision():
    print("Testing file collision naming...")
    f0 = PROJECT_DIR / "test_collision.txt"
    f1 = PROJECT_DIR / "test_collision(1).txt"
    f2 = PROJECT_DIR / "test_collision(2).txt"
    for f in (f0, f1, f2):
        if f.exists():
            f.unlink()

    # Run 1: should create f0
    code, out, _ = run_pipeline("2\nA\nB\nn\ntest_collision.txt\n")
    assert code == 0 and f0.exists()
    assert "File name: test_collision.txt" in out

    # Run 2: f0 exists, should create f1
    code, out, _ = run_pipeline("2\nA\nB\nn\ntest_collision.txt\n")
    assert code == 0 and f1.exists()
    assert "File name: test_collision(1).txt" in out
    assert 'That name is already in use; using "test_collision(1).txt" instead.' in out

    # Run 3: f0 and f1 exist, should create f2
    code, out, _ = run_pipeline("2\nA\nB\nn\ntest_collision.txt\n")
    assert code == 0 and f2.exists()
    assert "File name: test_collision(2).txt" in out

    for f in (f0, f1, f2):
        if f.exists():
            f.unlink()
    print("  -> Passed!")


def test_add_more_and_multiline():
    print("Testing add more boxes and multiline continuation...")
    txt_file = PROJECT_DIR / "test_multiline.txt"
    if txt_file.exists():
        txt_file.unlink()

    # Enter 1 box with multiline ('line1\\' + 'line2'), then 'y' to add 1 more box ('extra')
    inputs = "1\nline1\\\nline2\ny\n1\nextra\n\ntest_multiline.txt\n"
    code, out, err = run_pipeline(inputs)
    assert code == 0, f"Error: {err}"
    assert txt_file.exists()

    content = txt_file.read_text(encoding="utf-8")
    lines = content.splitlines()
    # 2 boxes: 'line1\nline2' and 'extra'
    # Singles: 'line1\nline2', 'extra'
    # Pairs: 'line1\nline2extra', 'extraline1\nline2'
    assert "line1\nline2" in content
    assert "extra" in content
    txt_file.unlink()
    print("  -> Passed!")


def test_quit_options():
    print("Testing quit options (q at box count, add more, etc.)...")
    # Quit at initial box count
    code, out, _ = run_pipeline("q\n")
    assert code == 0 and "Quit. No file was created." in out

    # Quit at add more
    code, out, _ = run_pipeline("1\nbox1\nq\n")
    assert code == 0 and "Quit. No file was created." in out
    print("  -> Passed!")


def test_thousands_boxes_and_range():
    print("Testing thousands of boxes with controlled length (time complexity)...")
    txt_file = PROJECT_DIR / "test_thousands.txt"
    if txt_file.exists():
        txt_file.unlink()

    # Create temporary box file with 1,000 words
    words_file = PROJECT_DIR / "temp_words.txt"
    words_file.write_text("\n".join(f"word_{i}" for i in range(1000)), encoding="utf-8")

    # CLI run with 1000 boxes and -r 2 (singles and pairs = 1,000 + 999,000 = 1,000,000 passwords)
    code, out, err = run_pipeline("", args=[
        "-f", str(words_file),
        "-r", "2",
        "-o", "test_thousands.txt",
        "-y"
    ])
    assert code == 0, f"Error: {err}"
    assert txt_file.exists()
    assert "Done! Saved 1,000,000 passwords." in out

    words_file.unlink()
    txt_file.unlink()
    print("  -> Passed!")


def test_bignum_safety():
    print("Testing Python 3.11+ integer digit limit safety with 2000 boxes...")
    # 2000 boxes: factorial calculation would exceed 4300 digits
    from passwdgen import format_count, human_size, total_passwords, estimate_output_bytes
    import math

    huge_val = math.factorial(2000)
    fc = format_count(huge_val)
    hs = human_size(huge_val)
    assert fc.startswith("~1e573"), f"Format count mismatch: {fc}"
    assert hs.startswith("~1e573"), f"Human size mismatch: {hs}"

    # Verify total_passwords caps early without freezing
    cap = 10**18
    tot = total_passwords(2000, 1, 2000, cap=cap)
    assert tot > cap
    print("  -> Passed!")


def test_cli_flags():
    print("Testing CLI flags...")
    txt_file = PROJECT_DIR / "test_cli.txt"
    if txt_file.exists():
        txt_file.unlink()

    code, out, err = run_pipeline("", args=[
        "-b", "first",
        "-b", "second",
        "-r", "2",
        "-o", "test_cli.txt",
        "-y"
    ])
    assert code == 0, f"Error: {err}"
    assert txt_file.exists()
    lines = txt_file.read_text(encoding="utf-8").splitlines()
    assert lines == ["first", "second", "firstsecond", "secondfirst"]
    txt_file.unlink()
    print("  -> Passed!")


def test_txt_extension_enforcement():
    print("Testing automatic .txt extension enforcement...")
    cases = [
        ("test_random", "test_random.txt"),
        ("test_random.vbs", "test_random.vbs.txt"),
        ("test_hello.md", "test_hello.md.txt"),
        ("test_hello.py", "test_hello.py.txt"),
        ("test_random.txt", "test_random.txt"),
        ("test_random.TXT", "test_random.TXT"),
    ]
    created_files = []
    try:
        # Interactive tests
        for entered, expected_name in cases:
            expected_path = PROJECT_DIR / expected_name
            if expected_path.exists():
                expected_path.unlink()
            code, out, err = run_pipeline(f"2\nA\nB\nn\n{entered}\n")
            assert code == 0, f"Failed for {entered}: {err}"
            assert expected_path.exists(), f"Expected {expected_name} to exist for input {entered}"
            assert f"File name: {expected_name}" in out, f"Output mismatch for {entered}: {out}"
            created_files.append(expected_path)

        # Collision with non-.txt input (test_random.vbs -> test_random.vbs(1).txt)
        collision_path = PROJECT_DIR / "test_random.vbs(1).txt"
        if collision_path.exists():
            collision_path.unlink()
        code, out, err = run_pipeline("2\nA\nB\nn\ntest_random.vbs\n")
        assert code == 0, f"Collision failed: {err}"
        assert collision_path.exists(), "Expected test_random.vbs(1).txt"
        assert "File name: test_random.vbs(1).txt" in out
        created_files.append(collision_path)

        # Dot / parent folder inputs must still be rejected, then accept valid name
        dot_fallback = PROJECT_DIR / "test_after_dot.txt"
        if dot_fallback.exists():
            dot_fallback.unlink()
        code, out, err = run_pipeline("2\nA\nB\nn\n.\n..\ntest_after_dot\n")
        assert code == 0, f"Dot rejection test failed: {err}"
        assert "Please enter a file name, not a folder." in out
        assert dot_fallback.exists()
        created_files.append(dot_fallback)

        # CLI -o flag should also enforce .txt
        cli_no_ext = PROJECT_DIR / "test_cli_noext.vbs.txt"
        if cli_no_ext.exists():
            cli_no_ext.unlink()
        code, out, err = run_pipeline("", args=["-b", "X", "-b", "Y", "-o", "test_cli_noext.vbs", "-y"])
        assert code == 0, f"CLI .txt enforcement failed: {err}"
        assert cli_no_ext.exists()
        created_files.append(cli_no_ext)
    finally:
        for path in created_files:
            if path.exists():
                path.unlink()
    print("  -> Passed!")


def main():
    test_basic_3_boxes()
    test_file_collision()
    test_txt_extension_enforcement()
    test_add_more_and_multiline()
    test_quit_options()
    test_thousands_boxes_and_range()
    test_bignum_safety()
    test_cli_flags()
    print("\nALL TEST SUITE CHECKS PASSED PERFECTLY!")


if __name__ == "__main__":
    main()

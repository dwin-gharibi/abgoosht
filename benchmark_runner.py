import subprocess
import os
import time
from datetime import datetime
from subprocess import DEVNULL

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
EXAMPLES_DIR = os.path.join(BASE_DIR, "examples")
BENCHMARK_DIR = os.path.join(BASE_DIR, "benchmarks")

ORIGINAL = os.path.join(EXAMPLES_DIR, "example1.mc")
OBFUSCATED = os.path.join(EXAMPLES_DIR, "output1.mc")

def run_code(filepath):
    with open(filepath, "r") as f:
        code = f.read()

    c_code = f"""
#include <stdio.h>
#include <stdlib.h>

{code}
"""

    temp_c = filepath + ".c"
    temp_bin = filepath + ".out"

    with open(temp_c, "w") as f:
        f.write(c_code)

    compile_cmd = ["gcc", temp_c, "-o", temp_bin]
    try:
        subprocess.check_output(compile_cmd, stderr=DEVNULL)
    except subprocess.CalledProcessError as e:
        return f"Compilation failed:\n{e.output.decode()}", 0.0, False

    start = time.time()
    try:
        output = subprocess.check_output([temp_bin], stderr=DEVNULL, timeout=5)
        success = True
    except subprocess.CalledProcessError as e:
        output = e.output
        success = False
    end = time.time()
    return output.decode(), end - start, success

def get_stats(filepath):
    with open(filepath, "r") as f:
        content = f.read()
    lines = content.count('\n') + 1
    chars = len(content)
    size = os.path.getsize(filepath)
    return lines, chars, size

def main():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    benchmark_path = os.path.join(BENCHMARK_DIR, f"{timestamp}_benchmark.txt")

    orig_out, orig_time, orig_ok = run_code(ORIGINAL)
    obf_out, obf_time, obf_ok = run_code(OBFUSCATED)

    orig_stats = get_stats(ORIGINAL)
    obf_stats = get_stats(OBFUSCATED)

    same_output = orig_out.strip() == obf_out.strip()

    print(orig_out.strip(), obf_out.strip())

    with open(benchmark_path, "w") as f:
        f.write(f"# Benchmark: {timestamp}\n")
        f.write(f"Functional Equivalence: {'✅' if same_output else '❌'}\n\n")

        f.write("Original Code Stats:\n")
        f.write(f"  Lines     : {orig_stats[0]}\n")
        f.write(f"  Characters: {orig_stats[1]}\n")
        f.write(f"  File Size : {orig_stats[2]} bytes\n")
        f.write(f"  Run Time  : {orig_time:.4f} sec\n\n")

        f.write("Obfuscated Code Stats:\n")
        f.write(f"  Lines     : {obf_stats[0]}\n")
        f.write(f"  Characters: {obf_stats[1]}\n")
        f.write(f"  File Size : {obf_stats[2]} bytes\n")
        f.write(f"  Run Time  : {obf_time:.4f} sec\n\n")

        if not same_output:
            f.write("⚠️ Outputs differ.\n")

    print(f"Benchmark written to: {benchmark_path}")

if __name__ == "__main__":
    main()

import gradio as gr
import os
import time
import tempfile
from datetime import datetime
from obfuscator.parser import parse_code
from obfuscator.transformer import Transformer
from obfuscator.generators import generate_code
from obfuscator.techniques.rename_vars import VariableRenamer
from obfuscator.techniques.dead_code import DeadCodeInserter
from obfuscator.techniques.irrelevant_logging import IrrelevantLogging
from obfuscator.techniques.misleading_comments import MisleadingComments
from obfuscator.techniques.function_splitter import FunctionSplitter
from obfuscator.techniques.expr_complexifier import ExprComplexifier
from obfuscator.techniques.alias_generator import AliasGenerator
from obfuscator.techniques.constant_folding import ConstantFolding
from obfuscator.techniques.reorder_blocks import ReorderBlocks
from obfuscator.techniques.dummy_control import DummyControl
from obfuscator.techniques.inline_functions import InlineFunctions
from obfuscator.techniques.type_misleading import TypeMisleading
from obfuscator.techniques.control_flattening import ControlFlattener
from obfuscator.techniques.junk_inserter import JunkInserter
from obfuscator.techniques.loop_unroller import LoopUnroller
from obfuscator.techniques.struct_obfuscator import StructObfuscator
from obfuscator.techniques.opaque_predicate import OpaquePredicate
from obfuscator.techniques.fake_recursion import FakeRecursion
from obfuscator.techniques.macro_hell import MacroHell

import subprocess

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
BENCHMARK_DIR = os.path.join(BASE_DIR, "benchmarks")
os.makedirs(BENCHMARK_DIR, exist_ok=True)


def run_code(code):
    with tempfile.NamedTemporaryFile(suffix=".c", delete=False) as c_file:
        temp_c = c_file.name
        c_file.write(f"#include <stdio.h>\n#include <stdlib.h>\n\n{code}".encode())

    temp_bin = temp_c + ".out"
    try:
        subprocess.check_output(["gcc", temp_c, "-o", temp_bin], stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        return "Compilation failed.", 0.0, False

    start = time.time()
    try:
        output = subprocess.check_output([temp_bin], stderr=subprocess.DEVNULL, timeout=5)
        success = True
    except subprocess.CalledProcessError as e:
        output = e.output
        success = False
    except subprocess.TimeoutExpired:
        return "Execution timed out.", 5.0, False
    end = time.time()

    os.remove(temp_c)
    os.remove(temp_bin)
    return output.decode(), end - start, success


def get_stats(code):
    lines = code.count('\n') + 1
    chars = len(code)
    size = len(code.encode("utf-8"))
    return lines, chars, size


def benchmark_files(original_code, obfuscated_code):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    benchmark_path = os.path.join(BENCHMARK_DIR, f"{timestamp}_benchmark.txt")

    orig_out, orig_time, _ = run_code(original_code)
    obf_out, obf_time, _ = run_code(obfuscated_code)

    orig_stats = get_stats(original_code)
    obf_stats = get_stats(obfuscated_code)

    same_output = orig_out.strip() == obf_out.strip()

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

    return f"""
### ✅ Functional Equivalence: {'Yes' if same_output else 'No'}

\n#### 📊 Original Code
- Lines: {orig_stats[0]}
- Characters: {orig_stats[1]}
- Size: {orig_stats[2]} bytes
- Runtime: {orig_time:.4f} sec
- Code output: \n
    {orig_out}
\n#### 🔐 Obfuscated Code
- Lines: {obf_stats[0]}
- Characters: {obf_stats[1]}
- Size: {obf_stats[2]} bytes
- Runtime: {obf_time:.4f} sec
- Code output: \n
    {obf_out}
\n📄 Benchmark saved to: `{benchmark_path}`
"""


def apply_obfuscation(code, selected, dead_prob, log_prob, comment_prob, junk_prob, fake_depth, fake_prob, macro_prob, max_macros, opaque_prob):
    ast = parse_code(code)
    if not ast:
        return "Parsing failed.", ""

    technique_map = {
        "VariableRenamer": VariableRenamer(),
        "MacroHell": MacroHell(max_macros=max_macros, probability=macro_prob),
        "FakeRecursion": FakeRecursion(probability=fake_prob, depth=fake_depth),
        "DeadCodeInserter": DeadCodeInserter(probability=dead_prob),
        "IrrelevantLogging": IrrelevantLogging(probability=log_prob),
        "MisleadingComments": MisleadingComments(probability=comment_prob),
        "FunctionSplitter": FunctionSplitter(),
        "ExprComplexifier": ExprComplexifier(),
        "AliasGenerator": AliasGenerator(),
        "ConstantFolding": ConstantFolding(),
        "ReorderBlocks": ReorderBlocks(),
        "DummyControl": DummyControl(),
        "InlineFunctions": InlineFunctions(),
        "TypeMisleading": TypeMisleading(),
        "ControlFlattener": ControlFlattener(),
        "JunkInserter": JunkInserter(probability=junk_prob),
        "LoopUnroller": LoopUnroller(),
        "StructObfuscator": StructObfuscator(),
        "OpaquePredicate": OpaquePredicate(probability=opaque_prob)
    }

    chosen_techniques = [technique_map[name] for name in selected if name in technique_map]

    transformer = Transformer(chosen_techniques)
    obf_ast = transformer.transform(ast)
    obf_code = generate_code(obf_ast)

    benchmark_result = benchmark_files(code, obf_code)
    return obf_code, benchmark_result


techniques_list = [
    "VariableRenamer", "DeadCodeInserter", "IrrelevantLogging", "MisleadingComments",
    "FunctionSplitter", "ExprComplexifier", "AliasGenerator", "ConstantFolding",
    "ReorderBlocks", "DummyControl", "InlineFunctions", "TypeMisleading",
    "ControlFlattener", "JunkInserter", "LoopUnroller", "StructObfuscator", "OpaquePredicate", "FakeRecursion", "MacroHell"
]

with gr.Blocks(title="MiniC Obfuscator") as demo:
    gr.Markdown("# 🍲 Abgoosht: MiniC Code Obfuscator")
    gr.Markdown("Paste your C code, select obfuscation techniques, and get obfuscated output + benchmark comparison.")

    code_input = gr.Code(label="Input MiniC Code", language="c", value="""
int main(){
    printf("Hello world");
    return 0;
}
""")

    with gr.Accordion("🔧 Obfuscation Settings", open=True):
        selected_techniques = gr.CheckboxGroup(choices=techniques_list, label="Obfuscation Techniques",
                                               value=["VariableRenamer", "DeadCodeInserter"])
        fake_depth = gr.Slider(minimum=0, maximum=10, step=1, value=3, label="Fake Recursion Depth")
        fake_prob = gr.Slider(minimum=0.0, maximum=1.0, step=0.1, value=0.8, label="Fake Recursion Insertion Probability")

        opaque_prob = gr.Slider(minimum=0.0, maximum=1.0, step=0.1, value=0.8, label="Opaque Predicate Insertion Probability")
        
        max_macros = gr.Slider(minimum=0, maximum=10, step=1, value=5, label="Macro Hell Max Macros")
        macro_prob = gr.Slider(minimum=0.0, maximum=1.0, step=0.1, value=0.8, label="Macro Hell Insertion Probability")

        dead_prob = gr.Slider(minimum=0.0, maximum=1.0, step=0.1, value=0.8, label="Dead Code Insertion Probability")
        log_prob = gr.Slider(minimum=0.0, maximum=1.0, step=0.1, value=0.8, label="Irrelevant Logging Probability")
        comment_prob = gr.Slider(minimum=0.0, maximum=1.0, step=0.1, value=0.5, label="Misleading Comment Probability")
        junk_prob = gr.Slider(minimum=0.0, maximum=1.0, step=0.1, value=0.7, label="Junk Inserter Probability")

    run_btn = gr.Button("🚀 Obfuscate & Benchmark")

    with gr.Row():
        code_output = gr.Code(label="🧠 Obfuscated Code", language="c")
        benchmarks = gr.Markdown(label="📈 Benchmark Results")

    run_btn.click(fn=apply_obfuscation,
                  inputs=[code_input, selected_techniques, dead_prob, log_prob, comment_prob, junk_prob, fake_depth, fake_prob, macro_prob, max_macros, opaque_prob],
                  outputs=[code_output, benchmarks])

demo.launch(server_name="0.0.0.0", server_port=80)

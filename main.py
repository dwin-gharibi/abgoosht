import argparse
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


def main():
    parser = argparse.ArgumentParser(description='MiniC Obfuscation Tool')
    parser.add_argument('-i', '--input', help='Input MiniC file', default='input.mc')
    parser.add_argument('-o', '--output', help='Output file', default='output.mc')
    args = parser.parse_args()

    try:
        with open(args.input, 'r') as f:
            code = f.read()
    except Exception as e:
        print(f"Error reading input file: {str(e)}")
        return

    ast = parse_code(code)
    if ast is None:
        print("Error: Failed to parse AST")
        return

    try:
        transformer = Transformer(techniques=[VariableRenamer(), DeadCodeInserter(probability=0.9),
                                              MisleadingComments(probability=0.5),
                                              ExprComplexifier(), AliasGenerator(),
                                              ConstantFolding(), ReorderBlocks(), DummyControl(),
                                              InlineFunctions(), TypeMisleading(), LoopUnroller(),
                                              StructObfuscator(add_dummy_fields=True, rename_fields=True), IrrelevantLogging(probability=0.9),
                                              FunctionSplitter(), ControlFlattener(), JunkInserter(probability=0.9),
                                              OpaquePredicate(), FakeRecursion(), MacroHell()])
        obfuscated_ast = transformer.transform(ast)
        
        if obfuscated_ast is None:
            obfuscated_ast = ast
    except Exception as e:
        print(f"Transformation failed: {str(e)}")
        return

    obfuscated_code = generate_code(obfuscated_ast)
    
    if not obfuscated_code:
        return

    try:
        with open(args.output, 'w') as f:
            f.write(obfuscated_code)
        print(f"Successfully wrote to {args.output}")
    except Exception as e:
        print(f"Error writing output: {str(e)}")

if __name__ == "__main__":
    main()
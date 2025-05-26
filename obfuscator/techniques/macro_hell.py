from abgoosht_parser.c_ast import (
    NodeVisitor, FileAST, FuncDef, Decl, TypeDecl, IdentifierType,
    Compound, Assignment, FuncCall, ExprList, ID, Constant, Pragma
)
import random

class MacroHell(NodeVisitor):
    def __init__(self, max_macros=5, probability=0.4):
        self.max_macros = max_macros
        self.probability = probability
        self.macro_counter = 0
        self.in_func = False
        self.unique_id = 0
        self.used_var_names = set()
        self.generated_macros = {}

    def visit_FileAST(self, node: FileAST):
        macro_pragmas = self._create_macro_pragmas()
        node.ext = macro_pragmas + node.ext
        self.generic_visit(node)
        return node

    def visit_FuncDef(self, node: FuncDef):
        self.in_func = True
        if not node.body.block_items:
            node.body.block_items = []

        new_items = []
        for stmt in node.body.block_items:
            new_items.append(stmt)
            if random.random() < self.probability:
                macro_call = self._create_macro_expansion()
                new_items.extend(macro_call)

        node.body.block_items = new_items
        self.visit(node.body)
        self.in_func = False
        return node

    def visit_Compound(self, node: Compound):
        if not node.block_items or not self.in_func:
            return node

        new_items = []
        for stmt in node.block_items:
            new_items.append(stmt)
            if random.random() < self.probability:
                macro_call = self._create_macro_expansion()
                new_items.extend(macro_call)
        node.block_items = new_items

        return node

    def _create_macro_pragmas(self):
        pragmas = []
        for i in range(self.max_macros):
            macro_name = f"MACRO_{i}"
            init_value = random.randint(0, 100)
            macro_body = f"int macro_var_{i} = {init_value};"
            self.generated_macros[macro_name] = init_value
            pragma = Pragma(f"{macro_name} {macro_body}")
            pragmas.append(pragma)
        return pragmas

    def _create_macro_expansion(self):
        if self.macro_counter >= self.max_macros:
            self.macro_counter = 0

        macro_id = self.macro_counter
        macro_name = f"MACRO_{macro_id}"

        while True:
            var_name = f"macro_var_{macro_id}_{self.unique_id}"
            self.unique_id += 1
            if var_name not in self.used_var_names:
                self.used_var_names.add(var_name)
                break

        value = random.randint(0, 100)

        decl = Decl(
            name=var_name,
            quals=[],
            storage=[],
            funcspec=[],
            align=None,
            bitsize=None,
            type=TypeDecl(
                declname=var_name,
                quals=[],
                align=None,
                type=IdentifierType(names=["int"])
            ),
            init=Constant(type="int", value=str(value)),
            coord=None
        )

        pragma = Pragma(f"expand {macro_name}")
        self.macro_counter += 1
        return [pragma, decl]


from abgoosht_parser.c_ast import NodeVisitor, FuncDef, FuncCall, Compound, ID, Decl
from collections import defaultdict

class SplitFunctionMerger(NodeVisitor):
    def __init__(self):
        self.functions = {}
        self.call_sites = defaultdict(list)

    def visit(self, node):
        super().visit(node)
        return node
    
    def visit_FuncDef(self, node):
        func_name = node.decl.name
        self.functions[func_name] = node
        self.generic_visit(node)
        return node

    def visit_FuncCall(self, node):
        if isinstance(node.name, ID):
            self.call_sites[node.name.name].append(node)
        return node

    def merge(self, ast):
        self.visit(ast)

        merged = set()
        for func_name, func_node in self.functions.items():
            if func_name in self.call_sites and func_name != 'main':
                call_count = len(self.call_sites[func_name])
                stmt_count = len(func_node.body.block_items or [])

                if call_count <= 1 and stmt_count <= 2:
                    for call in self.call_sites[func_name]:
                        parent = self._find_enclosing_compound(ast, call)
                        if parent:
                            idx = parent.block_items.index(call)
                            parent.block_items[idx:idx+1] = func_node.body.block_items
                    merged.add(func_name)

        ast.ext = [f for f in ast.ext if not (
            isinstance(f, FuncDef) and f.decl.name in merged
        )]

        return ast

    def _find_enclosing_compound(self, root, target):
        class CompoundFinder(NodeVisitor):
            def __init__(self):
                self.found = None

            def visit_Compound(self, node):
                if node.block_items and target in node.block_items:
                    self.found = node
                else:
                    self.generic_visit(node)

        finder = CompoundFinder()
        finder.visit(root)
        return finder.found

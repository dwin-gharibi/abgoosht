from abgoosht_parser.c_ast import NodeVisitor, FileAST, FuncCall, FuncDef, Assignment, Constant, Compound

class InlineFunctions(NodeVisitor):
    def __init__(self):
        self.function_definitions = {}

    def visit_FileAST(self, node: FileAST):
        self.generic_visit(node)
        return node

    def visit_FuncDef(self, node: FuncDef):
        self.function_definitions[node.decl.name] = node.body
        self.generic_visit(node)
        return node

    def visit_FuncCall(self, node: FuncCall):
        self.generic_visit(node)

        if node.name in self.function_definitions:
            func_body = self.function_definitions[node.name]

            if len(node.args) == len(func_body.block_items):
                for i, param in enumerate(func_body.block_items):
                    if isinstance(param, Assignment):
                        param.left = node.args[i]

            return func_body

        return node

    def visit_Compound(self, node):
        self.generic_visit(node)
        return node

from abgoosht_parser.c_ast import NodeVisitor, Decl, TypeDecl
import random, string

class VariableRenamer(NodeVisitor):
    def __init__(self):
        super().__init__()
        self.var_map = {}
        self.func_decls = set()

    def visit(self, node):
        super().visit(node)
        return node

    def visit_FuncDef(self, node):
        self.func_decls.add(node.decl.name)
        if node.decl.type.args:
            self.visit(node.decl.type.args)

        self.visit(node.body)
        return node

    def visit_ParamList(self, node):
        for param in node.params:
            if isinstance(param, Decl) and param.name:
                self._rename_decl(param)
        return node

    def visit_Decl(self, node):
        if node.name and node.name not in self.func_decls:
            self._rename_decl(node)

        self.generic_visit(node)
        return node

    def visit_ID(self, node):
        if node.name in self.var_map:
            node.name = self.var_map[node.name]
        return node

    def _rename_decl(self, node: Decl):
        old = node.name
        if old not in self.var_map:
            new = self._generate_name()
            self.var_map[old] = new
        else:
            new = self.var_map[old]

        node.name = new

        if isinstance(node.type, TypeDecl):
            node.type.declname = new

    def _generate_name(self):
        return ''.join(random.choices(string.ascii_letters, k=8))

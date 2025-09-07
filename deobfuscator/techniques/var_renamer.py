from abgoosht_parser.c_ast import NodeVisitor, Decl, TypeDecl, ID

class ReadableVariableRenamer(NodeVisitor):
    def __init__(self):
        self.var_map = {}
        self.counter = 1

    def visit(self, node):
        super().visit(node)
        return node

    def visit(self, node):
        super().visit(node)
        return node
    
    def visit_Decl(self, node):
        if node.name and isinstance(node.type, TypeDecl):
            if node.name not in self.var_map:
                new_name = self._generate_name()
                self.var_map[node.name] = new_name
            node.name = self.var_map[node.name]
            node.type.declname = node.name
        self.generic_visit(node)
        return node

    def visit_ID(self, node):
        if node.name in self.var_map:
            node.name = self.var_map[node.name]
        return node

    def _generate_name(self):
        name = f"var_{self.counter}"
        self.counter += 1
        return name

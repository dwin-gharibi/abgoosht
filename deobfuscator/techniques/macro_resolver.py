from abgoosht_parser.c_ast import NodeVisitor, ID, Constant

class MacroResolver(NodeVisitor):
    def __init__(self):
        self.macros = {}

    def visit(self, node):
        super().visit(node)
        return node
    
    def visit_FuncDef(self, node):
        self.generic_visit(node)
        return node

    def visit_Decl(self, node):
        if hasattr(node, 'init') and node.init and isinstance(node.init, Constant):
            if hasattr(node.type, 'declname'):
                name = node.type.declname
                self.macros[name] = node.init
        self.generic_visit(node)
        return node

    def visit_ID(self, node):
        if node.name in self.macros:
            return self._copy_constant(self.macros[node.name])
        return node

    def _copy_constant(self, const_node):
        return Constant(type=const_node.type, value=const_node.value)

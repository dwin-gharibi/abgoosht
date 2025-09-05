from abgoosht_parser.c_ast import NodeVisitor, If, Constant, Compound

class DeadCodeRemover(NodeVisitor):
    def visit(self, node):
        super().visit(node)
        return node

    def visit_Compound(self, node):
        if not node.block_items:
            return node

        new_items = []
        for stmt in node.block_items:
            if isinstance(stmt, If) and self._is_always_false(stmt):
                continue
            new_items.append(stmt)
        node.block_items = new_items
        self.generic_visit(node)
        return node

    def _is_always_false(self, node):
        return isinstance(node.cond, Constant) and node.cond.value == '0'

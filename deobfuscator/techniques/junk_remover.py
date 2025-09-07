from abgoosht_parser.c_ast import NodeVisitor, Compound, FuncCall, ID, Constant, ExprList

class JunkRemover(NodeVisitor):
    def visit(self, node):
        super().visit(node)
        return node

    def visit_Compound(self, node):
        if not node.block_items:
            return node

        filtered = []
        for stmt in node.block_items:
            if self._is_junk_print(stmt):
                continue
            filtered.append(stmt)
        node.block_items = filtered
        self.generic_visit(node)
        return node

    def _is_junk_print(self, stmt):
        if isinstance(stmt, FuncCall):
            if isinstance(stmt.name, ID) and stmt.name.name in {"printf", "puts"}:
                if stmt.args and isinstance(stmt.args, ExprList):
                    for arg in stmt.args.exprs:
                        if isinstance(arg, Constant) and "junk" in arg.value.lower():
                            return True
        return False

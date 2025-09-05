from abgoosht_parser.c_ast import NodeVisitor, UnaryOp, BinaryOp, Constant, ID, ExprList, Cast

class ExpressionRewriter(NodeVisitor):
    def visit_UnaryOp(self, node):
        if node.op == '!' and isinstance(node.expr, UnaryOp) and node.expr.op == '!':
            inner = node.expr.expr
            node = BinaryOp(op='!=', left=inner, right=Constant(type='int', value='0'))
            return node

        if node.op == '!' and isinstance(node.expr, BinaryOp):
            inner = node.expr
            if inner.op == '==':
                return BinaryOp(op='!=', left=inner.left, right=inner.right)
            if inner.op == '!=':
                return BinaryOp(op='==', left=inner.left, right=inner.right)

        self.generic_visit(node)
        return node

    def visit_BinaryOp(self, node):
        self.generic_visit(node)
        return node

    def visit(self, node):
        super().visit(node)
        return node
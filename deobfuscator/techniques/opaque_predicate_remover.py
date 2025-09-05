from abgoosht_parser.c_ast import NodeVisitor, If, Constant, BinaryOp, Compound

import operator

class OpaquePredicateRemover(NodeVisitor):
    def __init__(self):
        self.op_map = {
            '==': operator.eq,
            '!=': operator.ne,
            '<': operator.lt,
            '<=': operator.le,
            '>': operator.gt,
            '>=': operator.ge,
            '+': operator.add,
            '-': operator.sub,
            '*': operator.mul,
            '/': operator.truediv,
            '%': operator.mod,
            '&&': lambda a, b: a and b,
            '||': lambda a, b: a or b,
        }

    def visit(self, node):
        return super().visit(node)

    def visit_If(self, node):
        cond_val = self._evaluate_condition(node.cond)

        if cond_val is True:
            if isinstance(node.iftrue, Compound):
                return self.visit(node.iftrue)
            else:
                comp = Compound(block_items=[self.visit(node.iftrue)])
                return comp

        elif cond_val is False:
            if node.iffalse:
                if isinstance(node.iffalse, Compound):
                    return self.visit(node.iffalse)
                else:
                    comp = Compound(block_items=[self.visit(node.iffalse)])
                    return comp
            else:
                return None

        else:
            node.cond = self.visit(node.cond)
            if node.iftrue:
                node.iftrue = self.visit(node.iftrue)
            if node.iffalse:
                node.iffalse = self.visit(node.iffalse)
            return node

    def _evaluate_condition(self, cond):
        if isinstance(cond, Constant):
            return cond.value not in ('0', 'false', 'False')

        if isinstance(cond, BinaryOp):
            left = self._evaluate_condition(cond.left)
            right = self._evaluate_condition(cond.right)

            if left is None or right is None:
                return None

            try:
                return self.op_map[cond.op](left, right)
            except Exception:
                return None

        return None

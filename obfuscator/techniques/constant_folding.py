from abgoosht_parser.c_ast import NodeVisitor, BinaryOp, Constant
import operator

class ConstantFolding(NodeVisitor):
    def __init__(self):
        self.operators = {
            '+': operator.add,
            '-': operator.sub,
            '*': operator.mul,
            '/': operator.floordiv,
            '%': operator.mod,
            '<<': operator.lshift,
            '>>': operator.rshift,
            '&': operator.and_,
            '|': operator.or_,
            '^': operator.xor
        }

    def visit_BinaryOp(self, node):
        node.left = self.visit(node.left)
        node.right = self.visit(node.right)

        if isinstance(node.left, Constant) and isinstance(node.right, Constant):
            try:
                op_func = self.operators.get(node.op)
                if op_func:
                    left_val = int(node.left.value)
                    right_val = int(node.right.value)
                    result = op_func(left_val, right_val)

                    node = Constant(type='int', value=str(result), coord=node.coord)
                    return node
            except Exception as e:
                print(f"Error during constant folding: {e}")

        return node

    def visit(self, node):
        result = super().visit(node)

        return result if result is not None else node

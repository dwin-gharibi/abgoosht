from abgoosht_parser.c_ast import NodeVisitor, FileAST, BinaryOp, Constant
import copy

class ExprComplexifier(NodeVisitor):
    def visit_FileAST(self, node: FileAST):
        self.generic_visit(node)
        return node

    def visit_BinaryOp(self, node: BinaryOp):
        self.generic_visit(node)

        if node.op == '+':
            xor = BinaryOp(
                op='^',
                left=copy.deepcopy(node.left),
                right=copy.deepcopy(node.right),
                coord=node.coord
            )
            andp = BinaryOp(
                op='&',
                left=copy.deepcopy(node.left),
                right=copy.deepcopy(node.right),
                coord=node.coord
            )
            shift = BinaryOp(
                op='<<',
                left=andp,
                right=Constant(type='int', value='1'),
                coord=node.coord
            )
            node.op = '+'
            node.left = xor
            node.right = shift
            return node

        if node.op == '*' and (
            (isinstance(node.left, Constant)  and node.left.value == '2') or
            (isinstance(node.right, Constant) and node.right.value == '2')
        ):
            operand = node.right if isinstance(node.left, Constant) else node.left
            node.op = '<<'
            node.left = copy.deepcopy(operand)
            node.right = Constant(type='int', value='1')
            return node

        return node

from abgoosht_parser.c_ast import NodeVisitor, For, Compound, Assignment, Constant, BinaryOp, ID, UnaryOp
import copy

class LoopUnroller(NodeVisitor):
    def __init__(self, max_unroll=5):
        self.max_unroll = max_unroll

    def visit_For(self, node: For):
        self.generic_visit(node)

        init = node.init
        cond = node.cond
        next_ = node.next

        if (not isinstance(init, Assignment) or
            not isinstance(cond, BinaryOp) or
            init.op != '=' or
            cond.op not in ('<', '<=') or
            not isinstance(init.lvalue, ID) or
            not isinstance(cond.left, ID) or
            init.lvalue.name != cond.left.name):
            return node

        if (not isinstance(init.rvalue, Constant) or
            not isinstance(cond.right, Constant)):
            return node

        try:
            start = int(init.rvalue.value)
            end = int(cond.right.value)
        except ValueError:
            return node

        count = (end - start)
        if cond.op == '<=':
            count += 1

        if count <= 0 or count > self.max_unroll:
            return node

        if not ((isinstance(next_, UnaryOp) and next_.op == 'p++' and isinstance(next_.expr, ID) and next_.expr.name == init.lvalue.name)
                or
                (isinstance(next_, Assignment) and next_.op == '+=' and isinstance(next_.lvalue, ID) and next_.lvalue.name == init.lvalue.name and
                 isinstance(next_.rvalue, Constant) and next_.rvalue.value == '1')):
            return node

        unrolled_stmts = []

        if not isinstance(node.stmt, Compound):
            body_stmts = [node.stmt]
        else:
            body_stmts = node.stmt.block_items or []

        for i in range(count):
            for stmt in body_stmts:
                unrolled_stmts.append(copy.deepcopy(stmt))

        return Compound(block_items=unrolled_stmts)

    def visit(self, node):
        result = super().visit(node)
        return result if result is not None else node

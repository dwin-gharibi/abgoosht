from abgoosht_parser.c_ast import NodeVisitor, BinaryOp, Constant

class ArithmeticSimplifier(NodeVisitor):
    def visit(self, node):
        if node is None:
            return None
        method = 'visit_' + node.__class__.__name__
        visitor = getattr(self, method, self.generic_visit)
        return visitor(node)
    
    def generic_visit(self, node):
        for child_name, child in node.children():
            new_child = self.visit(child)
            if new_child is None:
                new_child = child
            setattr(node, child_name, new_child)
        return node

    def visit_BinaryOp(self, node):
        node.left = self.visit(node.left)
        node.right = self.visit(node.right)

        if isinstance(node.left, Constant) and isinstance(node.right, Constant):
            return self._eval_constant_binary_op(node)

        if node.op == '+':
            if isinstance(node.right, Constant) and node.right.value == '0':
                return node.left
            if isinstance(node.left, Constant) and node.left.value == '0':
                return node.right

        elif node.op == '-':
            if isinstance(node.right, Constant) and node.right.value == '0':
                return node.left

        elif node.op == '*':
            if isinstance(node.right, Constant):
                if node.right.value == '1':
                    return node.left
                elif node.right.value == '0':
                    return Constant(type='int', value='0')
            if isinstance(node.left, Constant):
                if node.left.value == '1':
                    return node.right
                elif node.left.value == '0':
                    return Constant(type='int', value='0')

        elif node.op == '/':
            if isinstance(node.right, Constant):
                if node.right.value == '1':
                    return node.left

        return node

    def _eval_constant_binary_op(self, node):
        try:
            left_val = int(node.left.value)
            right_val = int(node.right.value)
            op = node.op

            result = None
            if op == '+':
                result = left_val + right_val
            elif op == '-':
                result = left_val - right_val
            elif op == '*':
                result = left_val * right_val
            elif op == '/':
                if right_val != 0:
                    result = left_val // right_val
            elif op == '%':
                if right_val != 0:
                    result = left_val % right_val

            if result is not None:
                return Constant(type='int', value=str(result))

        except Exception:
            pass

        return node

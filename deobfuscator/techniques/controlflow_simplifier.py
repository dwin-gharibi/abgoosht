from abgoosht_parser.c_ast import NodeVisitor, If, Switch, Case, While, DoWhile, For, Constant, Compound, BinaryOp


class ControlFlowSimplifier(NodeVisitor):
    def visit(self, node):
        super().visit(node)
        return node
    
    def visit_Switch(self, node):
        if not node.stmts:
            return node

        expr = node.cond
        if_chain = None
        current_if = None

        for case_node in node.stmts:
            if isinstance(case_node, Case):
                condition = BinaryOp(op=='==', left=expr, right=case_node.expr)
                if_node = If(cond=condition, iftrue=Compound(case_node.stmts), iffalse=None)
            else:
                if_node = Compound(case_node.stmts)

            if if_chain is None:
                if_chain = if_node
                current_if = if_chain
            else:
                if isinstance(current_if, If):
                    if current_if.iffalse is None:
                        current_if.iffalse = if_node
                        if isinstance(if_node, If):
                            current_if = if_node

        return if_chain

    def visit_While(self, node):
        cond_value = self._evaluate_condition(node.cond)
        if cond_value is True:
            pass
        elif cond_value is False:
            return None

        self.generic_visit(node)
        return node

    def visit_DoWhile(self, node):
        body = node.stmt
        cond = node.cond

        new_while = While(cond=cond, stmt=body)
        new_compound = Compound([body, new_while])
        return new_compound

    def visit_For(self, node):
        if node.init is None and node.cond is not None and node.next is None:
            new_while = While(cond=node.cond, stmt=node.stmt)
            return self.visit(new_while)
        
        self.generic_visit(node)
        return node

    def visit_If(self, node):
        cond_value = self._evaluate_condition(node.cond)
        if cond_value is True:
            return self.visit(node.iftrue)
        elif cond_value is False:
            return self.visit(node.iffalse) if node.iffalse else None

        if isinstance(node.iffalse, If):
            inv_cond = self._negate_condition(node.cond)
            if inv_cond and inv_cond == node.iffalse.cond:
                new_if = If(
                    cond=node.cond,
                    iftrue=node.iftrue,
                    iffalse=node.iffalse.iffalse
                )
                return self.visit(new_if)

        self.generic_visit(node)
        return node

    def _evaluate_condition(self, cond):
        if cond is None:
            return None
        if isinstance(cond, Constant):
            if cond.value in ['0', 'false', 'False']:
                return False
            if cond.value in ['1', 'true', 'True']:
                return True
        if isinstance(cond, BinaryOp):
            left = self._evaluate_condition(cond.left)
            right = self._evaluate_condition(cond.right)
            if left is None or right is None:
                return None

            try:
                if cond.op == '==':
                    return left == right
                elif cond.op == '!=':
                    return left != right
                elif cond.op == '<':
                    return left < right
                elif cond.op == '<=':
                    return left <= right
                elif cond.op == '>':
                    return left > right
                elif cond.op == '>=':
                    return left >= right
                elif cond.op == '&&':
                    return left and right
                elif cond.op == '||':
                    return left or right
            except Exception:
                return None

        return None

    def _negate_condition(self, cond):
        if cond is None:
            return None
        if isinstance(cond, BinaryOp):
            neg_map = {
                '==': '!=',
                '!=': '==',
                '<': '>=',
                '<=': '>',
                '>': '<=',
                '>=': '<',
                '&&': '||',
                '||': '&&'
            }
            op = cond.op
            if op in neg_map:
                return BinaryOp(op=neg_map[op], left=cond.left, right=cond.right)
        return None

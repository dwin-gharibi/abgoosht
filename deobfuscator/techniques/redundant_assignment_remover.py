from abgoosht_parser.c_ast import NodeVisitor, Assignment, Compound, ID

class RedundantAssignmentRemover(NodeVisitor):
    def visit(self, node):
        super().visit(node)
        return node
    
    def visit_Compound(self, node):
        if not node.block_items:
            return node

        new_block = []
        last_assignment = {}

        for stmt in node.block_items:
            if isinstance(stmt, Assignment) and isinstance(stmt.lvalue, ID):
                var_name = stmt.lvalue.name

                if var_name in last_assignment:
                    new_block = [s for s in new_block if s is not last_assignment[var_name]]

                last_assignment[var_name] = stmt
                new_block.append(stmt)
            else:
                last_assignment.clear()
                new_block.append(stmt)

        node.block_items = new_block
        self.generic_visit(node)
        return node

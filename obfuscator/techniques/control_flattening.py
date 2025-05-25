from abgoosht_parser.c_ast import *
import random

class ControlFlattener(NodeVisitor):
    def __init__(self):
        self.in_main = False

    def visit_FuncDef(self, node: FuncDef):
        if node.decl.name == "main" and isinstance(node.body, Compound):
            self.in_main = True
            new_body = self.flatten_control_flow(node.body.block_items)
            node.body.block_items = new_body
            self.in_main = False
        return node

    def flatten_control_flow(self, statements):
        if not statements:
            return statements

        blocks = []
        num_blocks = len(statements)

        control_var = Decl(
            name='__cf_state',
            quals=[],
            align=None,
            storage=[],
            funcspec=[],
            type=TypeDecl(
                declname='__cf_state',
                quals=[],
                align=None,
                type=IdentifierType(names=['int'])
            ),
            init=Constant(type='int', value='0'),
            bitsize=None
        )

        for i, stmt in enumerate(statements):
            block_items = [stmt]

            if i + 1 < num_blocks:
                block_items.append(
                    Assignment(
                        op='=',
                        lvalue=ID('__cf_state'),
                        rvalue=Constant(type='int', value=str(i + 1))
                    )
                )
            else:
                block_items.append(Break())

            case_stmt = Case(
                expr=Constant(type='int', value=str(i)),
                stmts=block_items
            )

            blocks.append(case_stmt)

        switch = Switch(
            ID('__cf_state'),
            Compound(blocks)
        )

        loop = While(
            cond=Constant(type='int', value='1'),
            stmt=Compound([switch])
        )

        return [control_var, loop]

    def visit(self, node):
        result = super().visit(node)
        return result if result is not None else node

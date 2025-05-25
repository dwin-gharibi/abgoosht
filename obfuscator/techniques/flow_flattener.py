from abgoosht_parser.c_ast import NodeVisitor, Compound, Switch, Case, Constant, ID, BinaryOp, Assignment, While, If, Return, Break, ExprList
from abgoosht_parser.c_ast import Decl, TypeDecl, IdentifierType, FuncDef, FuncDecl
from abgoosht_parser import c_ast

class ControlFlowFlattener(NodeVisitor):
    def visit_FuncDef(self, node):
        if node.decl.name != "main":
            return node

        original_body = node.body
        statements = original_body.block_items

        new_body = []
        case_blocks = []

        state_var = Decl(
            name="__cf_state",
            quals=[],
            storage=[],
            funcspec=[],
            type=TypeDecl(
                declname="__cf_state",
                quals=[],
                type=IdentifierType(["int"])
            ),
            init=Constant(type="int", value="0"),
            bitsize=None
        )

        new_body.append(state_var)

        for i, stmt in enumerate(statements):
            case = Case(Constant(type="int", value=str(i)))
            if not isinstance(stmt, Return):
                next_state = i + 1
                assign = Assignment(
                    op="=",
                    lvalue=ID("__cf_state"),
                    rvalue=Constant(type="int", value=str(next_state))
                )
                case.stmts = [stmt, assign, Break()]
            else:
                case.stmts = [stmt]
            case_blocks.append(case)

        switch_stmt = Switch(
            cond=ID("__cf_state"),
            stmt=Compound(case_blocks)
        )

        loop = While(
            cond=Constant(type="int", value="1"),
            stmt=Compound([switch_stmt])
        )

        new_body.append(loop)
        node.body.block_items = new_body
        return node

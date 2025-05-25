from abgoosht_parser.c_ast import (
    NodeVisitor, FileAST, FuncDef, Compound, Decl,
    TypeDecl, IdentifierType, ID, Constant, Assignment,
    Case, Switch, While, Break, ParamList
)
import copy

class ControlFlattener(NodeVisitor):
    def visit_FileAST(self, node: FileAST):
        self.generic_visit(node)
        return node

    def visit_FuncDef(self, node: FuncDef):
        if node.decl.name == "main" and isinstance(node.body, Compound):
            orig_stmts = node.body.block_items or []
            hoisted = []
            for stmt in orig_stmts:
                if isinstance(stmt, Decl) and stmt.name:
                    decl_copy = copy.deepcopy(stmt)
                    decl_copy.init = None
                    hoisted.append(decl_copy)

            control_var = Decl(
                name='__cf_state', quals=[], storage=[], funcspec=[],
                type=TypeDecl(declname='__cf_state', quals=[], align=None,
                              type=IdentifierType(names=['int']), coord=None),
                init=Constant(type='int', value='0'), bitsize=None,
                align=None, coord=node.body.coord
            )

            flat = self._build_loop(orig_stmts)
            node.body.block_items = hoisted + [control_var] + flat
        return node

    def _build_loop(self, statements):
        cases = []
        num = len(statements)
        for idx, stmt in enumerate(statements):
            block_items = []
            if isinstance(stmt, Decl) and stmt.init:
                assign = Assignment(
                    op='=',
                    lvalue=ID(name=stmt.name, coord=None),
                    rvalue=stmt.init
                )
                block_items.append(assign)
            elif not isinstance(stmt, Decl):
                block_items.append(stmt)

            block_items.append(
                Assignment(
                    op='=',
                    lvalue=ID(name='__cf_state', coord=None),
                    rvalue=Constant(type='int', value=str((idx+1) % num))
                )
            )

            block_items.append(Break())
            cases.append(Case(Constant(type='int', value=str(idx)), block_items))

        switch = Switch(
            ID(name='__cf_state', coord=None),
            Compound(cases)
        )
        loop = While(
            cond=Constant(type='int', value='1'),
            stmt=Compound([switch])
        )
        return [loop]

    def generic_visit(self, node):
        for _, child in node.children():
            self.visit(child)
        return node

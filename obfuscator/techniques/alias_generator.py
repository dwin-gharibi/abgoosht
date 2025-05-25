from abgoosht_parser.c_ast import NodeVisitor, Decl, ID, TypeDecl, Assignment, Constant, FuncDef, Compound
import copy
import random

class AliasGenerator(NodeVisitor):
    def __init__(self):
        self.declared_vars = []

    def visit_FuncDef(self, node: FuncDef):
        if isinstance(node.body, Compound):
            node.body = self.visit(node.body)
        return node

    def visit_Compound(self, node: Compound):
        if not node.block_items:
            return node

        new_items = []
        for stmt in node.block_items:
            new_items.append(stmt)

            if isinstance(stmt, Decl) and isinstance(stmt.type, TypeDecl):
                var_name = stmt.name
                self.declared_vars.append(var_name)

                if random.random() < 0.5:
                    alias_name = f"{var_name}_alias"

                    alias_decl = Decl(
                        name=alias_name,
                        quals=[],
                        storage=[],
                        funcspec=[],
                        align=None,
                        bitsize=None,
                        type=TypeDecl(
                            declname=alias_name,
                            quals=[],
                            align=None,
                            type=copy.deepcopy(stmt.type.type)
                        ),
                        init=ID(name=var_name)
                    )
                    new_items.append(alias_decl)

        node.block_items = new_items
        return node

    def visit(self, node):
        result = super().visit(node)
        return result if result is not None else node

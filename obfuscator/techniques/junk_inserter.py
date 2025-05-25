from abgoosht_parser.c_ast import NodeVisitor, Compound, Decl, Constant, Assignment, ID, BinaryOp, TypeDecl, IdentifierType
import random
import copy

class JunkInserter(NodeVisitor):
    def __init__(self, probability=0.3):
        self.probability = probability

    def visit_Compound(self, node: Compound):
        self.generic_visit(node)

        if not node.block_items:
            return node

        new_block_items = []
        for stmt in node.block_items:
            new_block_items.append(stmt)

            if random.random() < self.probability:
                junk_stmt = self._generate_junk()
                if junk_stmt:
                    new_block_items.append(junk_stmt)

        node.block_items = new_block_items
        return node

    def _generate_junk(self):
        choice = random.choice(['decl', 'assign', 'nop'])

        if choice == 'decl':
            var_name = f"junk_var_{random.randint(1000, 9999)}"
            const_value = random.randint(0, 100)
            return Decl(
                name=var_name,
                quals=[],
                storage=[],
                funcspec=[],
                type=self._make_typeint(),
                init=Constant(type='int', value=str(const_value)),
                bitsize=None,
                align=None
            )

        elif choice == 'assign':
            var_name = f"junk_var_{random.randint(1000, 9999)}"
            decl = Decl(
                name=var_name,
                quals=[],
                storage=[],
                funcspec=[],
                type=self._make_typeint(),
                init=None,
                bitsize=None,
                align=None
            )
            assign = Assignment(
                op='=',
                lvalue=ID(var_name),
                rvalue=BinaryOp(
                    op='+',
                    left=ID(var_name),
                    right=Constant(type='int', value='0')
                )
            )
            return Compound(block_items=[decl, assign])

        elif choice == 'nop':
            return Constant(type='int', value='0')

    def _make_typeint(self):
        return TypeDecl(
            declname='',
            quals=[],
            align=None,
            type=IdentifierType(names=['int'])
        )

    def visit(self, node):
        result = super().visit(node)
        return result if result is not None else node

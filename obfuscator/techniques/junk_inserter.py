from abgoosht_parser.c_ast import NodeVisitor, Compound, Decl, Constant, Assignment, ID, BinaryOp, TypeDecl, IdentifierType, EmptyStatement
import random
import copy

class JunkInserter(NodeVisitor):
    def __init__(self, probability=0.3):
        self.probability = probability

    def visit_Compound(self, node: Compound):
        self.generic_visit(node)

        if not node.block_items:
            return node

        new_items = []
        for stmt in node.block_items:
            new_items.append(stmt)
            if random.random() < self.probability:
                junk = self._generate_junk_stmt()
                if junk:
                    new_items.extend(junk if isinstance(junk, list) else [junk])
        node.block_items = new_items
        return node

    def _generate_junk_stmt(self):
        choice = random.choice(['decl', 'assign', 'nop'])
        if choice == 'decl':
            var = f"junk_{random.randint(1000,9999)}"
            init_val = Constant(type='int', value=str(random.randint(0,100)))
            decl = Decl(name=var, quals=[], storage=[], funcspec=[],
                        type=TypeDecl(declname=var, quals=[], align=None,
                                      type=IdentifierType(names=['int']), coord=None),
                        init=init_val, bitsize=None, align=None, coord=None)
            return [decl]

        if choice == 'assign':
            var = f"junk_{random.randint(1000,9999)}"
            decl = Decl(name=var, quals=[], storage=[], funcspec=[],
                        type=TypeDecl(declname=var, quals=[], align=None,
                                      type=IdentifierType(names=['int']), coord=None),
                        init=None, bitsize=None, align=None, coord=None)

            assign = Assignment(op='=',
                                lvalue=ID(name=var, coord=None),
                                rvalue=BinaryOp(op='+',
                                                left=ID(name=var, coord=None),
                                                right=Constant(type='int', value='0')))
            return [decl, assign]

        return EmptyStatement()

    def generic_visit(self, node):
        for _, child in node.children():
            self.visit(child)
        return node

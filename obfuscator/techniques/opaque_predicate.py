import random
from abgoosht_parser.c_ast import (
    NodeVisitor, Compound, If, Constant, BinaryOp, ID, Return, Break, Continue, Switch, While
)

class OpaquePredicate(NodeVisitor):
    def __init__(self, probability=0.3):
        self.probability = probability

    def visit_Compound(self, node: Compound):
        self.generic_visit(node)
        if not node.block_items:
            return node

        new_items = []
        for stmt in node.block_items:
            from abgoosht_parser.c_ast import Decl
            if isinstance(stmt, (If, Decl, Return, Break, Continue, Switch, While)):
                new_items.append(stmt)
                continue

            if random.random() < self.probability:
                cond = self._opaque_true_predicate()
                opaque = If(
                    cond=cond,
                    iftrue=Compound(block_items=[stmt]),
                    iffalse=None,
                    coord=stmt.coord
                )
                new_items.append(opaque)
            else:
                new_items.append(stmt)

        node.block_items = new_items
        return node

    def _opaque_true_predicate(self):
        options = [
            Constant(type='int', value='1'),
            BinaryOp(op='==', left=Constant(type='int', value='1'), right=Constant(type='int', value='1')),
            BinaryOp(op='==', left=Constant(type='int', value='2'), right=BinaryOp(op='*', left=Constant(type='int', value='1'), right=Constant(type='int', value='2'))),
            BinaryOp(op='==', left=BinaryOp(op='+', left=Constant(type='int', value='2'), right=Constant(type='int', value='3')), right=Constant(type='int', value='5'))
        ]
        return random.choice(options)

    def generic_visit(self, node):
        for _, child in node.children():
            self.visit(child)
        return node

from abgoosht_parser.c_ast import NodeVisitor, FileAST, Compound, If, Constant, For
import random

class DeadCodeInserter(NodeVisitor):
    def __init__(self, probability=0.5):
        self.counter = 0
        self.probability = probability

    def visit_FileAST(self, node: FileAST):
        self.generic_visit(node)
        return node

    def visit_Compound(self, node: Compound):
        self.generic_visit(node)

        if not getattr(node, 'block_items', None):
            return node

        if random.random() > self.probability:
            return node

        kind = random.choice(['if', 'for'])

        if kind == 'if':
            cond = Constant(type='int', value='0')
            dummy = Constant(type='int', value=str(self.counter))
            dead_block = Compound(block_items=[dummy], coord=node.coord)
            dead = If(cond=cond, iftrue=dead_block, iffalse=None, coord=node.coord)
        else:
            dead = For(
                init=None,
                cond=Constant(type='int', value='0'),
                next=None,
                stmt=Compound(block_items=[], coord=node.coord),
                coord=node.coord
            )

        pos = self.counter % (len(node.block_items) + 1)
        node.block_items.insert(pos, dead)

        self.counter += 1
        return node

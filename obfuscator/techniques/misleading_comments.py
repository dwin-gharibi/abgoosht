from abgoosht_parser.c_ast import NodeVisitor, FileAST, Compound, ID
import random

class MisleadingComments(NodeVisitor):
    def __init__(self, probability=0.3):
        self.probability = probability
        self.counter = 0
        self.templates = [
            "optimization level={}",
            "todo: refactor this loop",
            "warning: potential overflow at line {}",
            "debug: value of x is unknown",
            "temporary hack, remove later"
        ]

    def visit_FileAST(self, node: FileAST):
        self.generic_visit(node)
        return node

    def visit_Compound(self, node: Compound):
        self.generic_visit(node)
        if not getattr(node, 'block_items', None):
            return node

        if random.random() > self.probability:
            return node

        tmpl = random.choice(self.templates)
        message = tmpl.format(self.counter)

        comment_node = ID(name='// ' + message, coord=node.coord)

        pos = random.randint(0, len(node.block_items))
        node.block_items.insert(pos, comment_node)

        self.counter += 1
        return node

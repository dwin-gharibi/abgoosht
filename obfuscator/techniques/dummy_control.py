from abgoosht_parser.c_ast import NodeVisitor, FileAST, Compound, If, Constant
import random

class DummyControl(NodeVisitor):
    def __init__(self):
        self.inserted = 0

    def visit_FileAST(self, node: FileAST):
        self.generic_visit(node)
        return node

    def visit_Compound(self, node: Compound):
        if random.random() < 0.3:
            self.insert_dummy_control(node)

        self.generic_visit(node)
        return node

    def insert_dummy_control(self, node: Compound):
        if self.inserted < 3:
            dummy_if = If(
                cond=Constant(type='int', value='0'),
                iftrue=Compound(block_items=[]),
                iffalse=Compound(block_items=[]),
                coord=node.coord
            )

            dummy_else_if = If(
                cond=Constant(type='int', value='0'),
                iftrue=Compound(block_items=[]),
                iffalse=Compound(block_items=[]),
                coord=node.coord
            )

            dummy_if.iffalse = dummy_else_if
            dummy_else_block = Compound(block_items=[])
            dummy_else_if.iffalse = dummy_else_block

            node.block_items.append(dummy_if)
            node.block_items.append(dummy_else_block)

            self.inserted += 1

    def visit_If(self, node: If):
        self.generic_visit(node)
        return node

    def visit_While(self, node):
        self.generic_visit(node)
        return node

    def visit_For(self, node):
        self.generic_visit(node)
        return node

import random
from abgoosht_parser.c_ast import NodeVisitor, FileAST, Decl, Compound, If, For, While, FuncDecl

class ReorderBlocks(NodeVisitor):
    def __init__(self):
        self.main_block = None

    def visit_FileAST(self, node: FileAST):
        self.generic_visit(node)
        return node

    def visit_Decl(self, node: Decl):
        if isinstance(node.type, FuncDecl) and node.name == "main":
            if hasattr(node, 'body') and isinstance(node.body, Compound):
                self.main_block = node.body
            self.generic_visit(node)
        else:
            self.generic_visit(node)
        return node

    def visit_Compound(self, node: Compound):
        if node == self.main_block:
            basic_blocks = node.block_items

            if basic_blocks:
                independent_blocks = []

                for block in basic_blocks:
                    if isinstance(block, (Decl, If, For, While)):
                        independent_blocks.append(block)
                    else:
                        independent_blocks.append(block)

                independent_blocks = [block for block in basic_blocks if block not in independent_blocks]
                random.shuffle(independent_blocks)

                node.block_items = independent_blocks + [block for block in basic_blocks if block in independent_blocks]

        self.generic_visit(node)
        return node

    def visit_If(self, node: If):
        self.generic_visit(node)
        return node

    def visit_For(self, node: For):
        self.generic_visit(node)
        return node

    def visit_While(self, node: While):
        self.generic_visit(node)
        return node

from abgoosht_parser.c_ast import NodeVisitor, FileAST, Compound, FuncCall, ID, Constant, ExprList
import random

class IrrelevantLogging(NodeVisitor):
    def __init__(self, probability=0.3):
        self.probability = probability
        self.counter = 0

    def visit_FileAST(self, node: FileAST):
        self.generic_visit(node)
        return node

    def visit_Compound(self, node: Compound):
        self.generic_visit(node)

        if not getattr(node, 'block_items', None):
            return node

        if random.random() > self.probability:
            return node

        fmt_str = Constant(type='string', value=f"\"LOG {self.counter}: %d\\n\"")
        rand_val = Constant(type='int', value=str(random.randint(0, 100)))

        args = ExprList(exprs=[
            ID(name='stderr', coord=node.coord),
            fmt_str,
            rand_val
        ], coord=node.coord)

        call = FuncCall(name=ID(name='fprintf', coord=node.coord),
                        args=args,
                        coord=node.coord)

        pos = random.randint(0, len(node.block_items))
        node.block_items.insert(pos, call)

        self.counter += 1
        return node

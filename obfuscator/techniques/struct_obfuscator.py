import random
from abgoosht_parser.c_ast import NodeVisitor, FileAST, Decl, Compound, If, For, While, FuncDecl, Struct, TypeDecl, IdentifierType
import random
import string


class StructObfuscator(NodeVisitor):
    def __init__(self, add_dummy_fields=True, rename_fields=True, max_dummy=3):
        self.add_dummy_fields = add_dummy_fields
        self.rename_fields = rename_fields
        self.max_dummy = max_dummy
        self.alphabet = string.ascii_letters

    def visit_Struct(self, node: Struct):

        if node.decls is None:
            node.decls = []

        if self.rename_fields:
            for decl in node.decls:
                if isinstance(decl, Decl) and decl.name:
                    suffix = ''.join(random.choices(self.alphabet, k=3))
                    old_name = decl.name
                    decl.name = decl.name + '_' + suffix
                    if isinstance(decl.type, TypeDecl):
                        decl.type.declname = decl.name

        if self.add_dummy_fields:
            n_dummy = random.randint(1, self.max_dummy)
            for _ in range(n_dummy):
                dummy_name = "_dummy_" + ''.join(random.choices(self.alphabet, k=5))
                dummy_decl = Decl(
                    name=dummy_name,
                    quals=[],
                    storage=[],
                    funcspec=[],
                    type=TypeDecl(
                        declname=dummy_name,
                        quals=[],
                        align=None,
                        type=IdentifierType(names=['int'])
                    ),
                    init=None,
                    bitsize=None,
                    coord=node.coord,
                    align=None
                )
                node.decls.append(dummy_decl)

        return node

    def visit(self, node):
        result = super().visit(node)
        return result if result is not None else node
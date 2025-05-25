from abgoosht_parser.c_ast import NodeVisitor, FileAST, Assignment, BinaryOp, Constant, Cast, Typename, TypeDecl, IdentifierType
import random
import copy

class TypeMisleading(NodeVisitor):
    def visit_FileAST(self, node: FileAST):
        self.generic_visit(node)
        return node

    def visit_Assignment(self, node: Assignment):
        self.generic_visit(node)

        if isinstance(node.rvalue, (Constant, BinaryOp)) and random.random() < 0.7:
            fake_type = random.choice(["char", "float", "short"])
            node.rvalue = self._wrap_with_cast(node.rvalue, fake_type)

        return node

    def visit_BinaryOp(self, node: BinaryOp):
        self.generic_visit(node)

        if isinstance(node.left, Constant) and random.random() < 0.5:
            node.left = self._wrap_with_cast(node.left, "unsigned int")

        if isinstance(node.right, Constant) and random.random() < 0.5:
            node.right = self._wrap_with_cast(node.right, "signed int")

        return node

    def _wrap_with_cast(self, expr, typename_str):
        return Cast(
            to_type=Typename(
                name='',
                quals=[],
                align=None,
                type=TypeDecl(
                    declname='',
                    quals=[],
                    align=None,
                    type=IdentifierType(names=typename_str.split())
                )
            ),
            expr=copy.deepcopy(expr)
        )

    def visit(self, node):
        result = super().visit(node)
        return result if result is not None else node

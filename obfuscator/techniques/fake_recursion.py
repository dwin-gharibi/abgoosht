from abgoosht_parser.c_ast import (
    NodeVisitor, FileAST, FuncDef, Decl, FuncDecl, ParamList,
    TypeDecl, IdentifierType, Compound, If, Return, Constant,
    ID, BinaryOp, Assignment, FuncCall, ExprList
)
import random

class FakeRecursion(NodeVisitor):
    def __init__(self, depth=3, probability=0.3):
        self.depth = depth
        self.probability = probability
        self.in_func = False
        self.has_declared_unused = set()
        self.current_func_name = None

    def visit_FileAST(self, node: FileAST):
        fake_func = self._create_fake_rec_function()
        node.ext.insert(0, fake_func)
        self.generic_visit(node)
        return node

    def visit_FuncDef(self, node: FuncDef):
        self.in_func = True
        self.current_func_name = node.decl.name

        if not node.body.block_items:
            node.body.block_items = []

        if node.decl.name not in self.has_declared_unused:
            unused_decl = Decl(
                name="unused", quals=[], storage=[], funcspec=[],
                align=None, bitsize=None,
                type=TypeDecl(
                    declname="unused", quals=[], align=None,
                    type=IdentifierType(names=["int"])
                ),
                init=None, coord=node.decl.coord
            )
            node.body.block_items.insert(0, unused_decl)
            self.has_declared_unused.add(node.decl.name)

        self.visit(node.body)
        self.in_func = False
        self.current_func_name = None
        return node

    def visit_Compound(self, node: Compound):
        if not node.block_items:
            return node

        new_items = []
        for stmt in node.block_items:
            new_items.append(stmt)

            if self.in_func and self.current_func_name != "__fake_rec" and random.random() < self.probability:
                fake_call = Assignment(
                    op="=",
                    lvalue=ID(name="unused"),
                    rvalue=FuncCall(
                        name=ID(name="__fake_rec"),
                        args=ExprList(exprs=[
                            Constant(type="int", value=str(self.depth))
                        ])
                    )
                )
                new_items.append(fake_call)

        node.block_items = new_items
        return node

    def _create_fake_rec_function(self):
        param = Decl(
            name="depth", quals=[], storage=[], funcspec=[], align=None, bitsize=None,
            type=TypeDecl(declname="depth", quals=[], align=None, type=IdentifierType(names=["int"])),
            init=None, coord=None
        )
        func_type = FuncDecl(
            args=ParamList(params=[param]),
            type=TypeDecl(declname="__fake_rec", quals=[], align=None, type=IdentifierType(names=["int"]))
        )
        func_decl = Decl(name="__fake_rec", quals=[], storage=[], funcspec=[], align=None, bitsize=None,
                         type=func_type, init=None, coord=None)

        func_body = Compound(block_items=[
            If(
                cond=BinaryOp("==", ID("depth"), Constant(type="int", value="0")),
                iftrue=Compound([Return(Constant(type="int", value="0"))]),
                iffalse=None
            ),
            Return(FuncCall(ID("__fake_rec"), ExprList([
                BinaryOp("-", ID("depth"), Constant(type="int", value="1"))
            ])))
        ])

        return FuncDef(decl=func_decl, param_decls=None, body=func_body, coord=None)

from abgoosht_parser.c_ast import NodeVisitor, FileAST, FuncDef, Compound, FuncDecl, Decl, ID, ExprList, FuncCall
import copy

class FunctionSplitter(NodeVisitor):
    def __init__(self):
        self.counter = 0

    def visit_FileAST(self, node: FileAST):
        new_ext = []
        for ext in node.ext:
            if isinstance(ext, FuncDef):
                new_ext.extend(self._split_function(ext))
            else:
                new_ext.append(ext)
        node.ext = new_ext
        return node

    def _split_function(self, func: FuncDef):
        body = func.body
        stmts = body.block_items or []

        if len(stmts) <= 2:
            return [func]

        idx = len(stmts) // 2

        helper_name = f"{func.decl.name}_split_{self.counter}"
        self.counter += 1

        helper = copy.deepcopy(func)
        helper.decl.name = helper_name

        if isinstance(helper.decl.type, FuncDecl):
            helper.decl.type.type.declname = helper_name

        helper.body.block_items = stmts[idx:]

        call_args = []
        if func.decl.type.args:
            for param in func.decl.type.args.params:
                if isinstance(param, Decl) and param.name:
                    call_args.append(ID(name=param.name, coord=param.coord))
        call = FuncCall(
            name=ID(name=helper_name, coord=func.coord),
            args=ExprList(exprs=call_args, coord=func.coord),
            coord=func.coord
        )
        func.body.block_items = stmts[:idx] + [call]

        return [func, helper]

from abgoosht_parser.c_ast import NodeVisitor, FileAST, FuncDef, FuncDecl, Decl, ID, ExprList, FuncCall, ParamList, TypeDecl, IdentifierType
import copy

class VarUsageVisitor(NodeVisitor):
    def __init__(self):
        self.used = set()
    def visit_ID(self, node):
        self.used.add(node.name)

class VarDeclVisitor(NodeVisitor):
    def __init__(self):
        self.declared = {}
    def visit_Decl(self, node):
        if node.name:
            self.declared[node.name] = node.type

class FunctionSplitter(NodeVisitor):
    def __init__(self):
        self.counter = 0

    def visit_FileAST(self, node: FileAST):
        new_ext = []
        for ext in node.ext:
            if isinstance(ext, FuncDef):
                helper, original = self._split_function(ext)
                if helper:
                    new_ext.append(helper)
                    new_ext.append(original)
                else:
                    new_ext.append(original)
            else:
                new_ext.append(ext)
        node.ext = new_ext
        return node

    def _split_function(self, func: FuncDef):
        stmts = func.body.block_items or []
        if len(stmts) <= 2:
            return None, func

        idx = len(stmts) // 2
        first_half = stmts[:idx]
        second_half = stmts[idx:]

        decl_vis = VarDeclVisitor()
        for stmt in first_half:
            decl_vis.visit(stmt)
        declared = decl_vis.declared

        use_vis = VarUsageVisitor()
        for stmt in second_half:
            use_vis.visit(stmt)
        used = use_vis.used

        to_pass = [name for name in declared if name in used]

        helper_name = f"{func.decl.name}_split_{self.counter}"
        self.counter += 1

        helper = copy.deepcopy(func)

        helper.decl.name = helper_name
        if isinstance(helper.decl.type, FuncDecl):
            helper.decl.type.type.declname = helper_name

        helper.body.block_items = second_half

        orig_params = func.decl.type.args.params if func.decl.type.args else []
        helper_params = []

        for p in orig_params:
            helper_params.append(copy.deepcopy(p))

        for name in to_pass:
            t = declared[name]

            new_param = Decl(
                name=name,
                quals=[],
                storage=[],
                funcspec=[],
                type=copy.deepcopy(t),
                init=None,
                bitsize=None,
                coord=func.coord,
                align=None
            )
            helper_params.append(new_param)
        helper.decl.type.args = ParamList(params=helper_params)

        call_args = []
        for p in orig_params:
            call_args.append(ID(name=p.name, coord=func.coord))
        for name in to_pass:
            call_args.append(ID(name=name, coord=func.coord))
        call = FuncCall(
            name=ID(name=helper_name, coord=func.coord),
            args=ExprList(exprs=call_args, coord=func.coord),
            coord=func.coord
        )

        from abgoosht_parser.c_ast import Return as CReturn
        ret_type = None
        if isinstance(func.decl.type, FuncDecl):
            ret_type = func.decl.type.type

        if hasattr(ret_type, 'declname') and ret_type.declname != 'void':
            stmt = CReturn(expr=call, coord=func.coord)
        else:
            stmt = call

        func.body.block_items = first_half + [stmt]

        return helper, func

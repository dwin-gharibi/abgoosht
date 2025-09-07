from abgoosht_parser.c_ast import NodeVisitor, Struct, ID, StructRef, Decl, TypeDecl
from collections import defaultdict

class StructNormalizer(NodeVisitor):
    def __init__(self):
        self.struct_usage = defaultdict(set)
        self.struct_decls = {}

    def visit_Struct(self, node):
        if node.name and node.decls:
            self.struct_decls[node.name] = node
        self.generic_visit(node)
        return node

    def visit(self, node):
        super().visit(node)
        return node
    
    def visit_StructRef(self, node):
        if isinstance(node.field, ID):
            field_name = node.field.name
            self.struct_usage[node.name.name].add(field_name)
        self.generic_visit(node)
        return node

    def normalize(self, ast):
        self.visit(ast)

        for struct_name, struct_node in self.struct_decls.items():
            used_fields = self.struct_usage.get(struct_name, set())
            normalized_decls = []

            field_counter = 1
            rename_map = {}

            for decl in struct_node.decls:
                if decl.name in used_fields:
                    new_name = f"field_{field_counter}"
                    rename_map[decl.name] = new_name
                    field_counter += 1
                    decl.name = new_name

                    if isinstance(decl.type, TypeDecl):
                        decl.type.declname = new_name

                    normalized_decls.append(decl)

            struct_node.decls = normalized_decls

            self._rename_struct_refs(ast, rename_map)

        return ast

    def _rename_struct_refs(self, ast, rename_map):
        class RefRenamer(NodeVisitor):
            def visit_StructRef(self, node):
                if isinstance(node.field, ID):
                    if node.field.name in rename_map:
                        node.field.name = rename_map[node.field.name]
                self.generic_visit(node)

        RefRenamer().visit(ast)

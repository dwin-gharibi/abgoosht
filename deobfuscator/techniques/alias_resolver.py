from abgoosht_parser.c_ast import NodeVisitor, ID, Decl, Assignment, Compound, TypeDecl

class AliasResolver(NodeVisitor):
    def __init__(self):
        self.alias_map = {}
        self.decls_to_remove = set()
        self.assignments_to_remove = set()

    def visit(self, node):
        super().visit(node)
        return node
    
    def visit_Decl(self, node):
        if node.init and isinstance(node.init, ID) and isinstance(node.type, TypeDecl):
            alias = node.name
            original = node.init.name
            if alias != original:
                self.alias_map[alias] = original
                self.decls_to_remove.add(node)
        self.generic_visit(node)
        return node

    def visit_Assignment(self, node):
        if isinstance(node.lvalue, ID) and isinstance(node.rvalue, ID):
            alias = node.lvalue.name
            original = node.rvalue.name
            if alias != original:
                self.alias_map[alias] = original
                self.assignments_to_remove.add(node)
        self.generic_visit(node)
        return node

    def visit_ID(self, node):
        if node.name in self.alias_map:
            node.name = self._resolve_final(node.name)
        return node

    def _resolve_final(self, name):
        while name in self.alias_map and self.alias_map[name] != name:
            name = self.alias_map[name]
        return name

    def visit_Compound(self, node):
        if not node.block_items:
            return node

        new_block_items = []
        for item in node.block_items:
            visited_item = self.visit(item)
            if visited_item is None:
                continue
            if visited_item in self.decls_to_remove or visited_item in self.assignments_to_remove:
                continue
            new_block_items.append(visited_item)
        node.block_items = new_block_items
        return node

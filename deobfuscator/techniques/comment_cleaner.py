from abgoosht_parser.c_ast import NodeVisitor

class CommentCleaner(NodeVisitor):
    def visit(self, node):
        if hasattr(node, "comment"):
            node.comment = None
        self.generic_visit(node)
        return node

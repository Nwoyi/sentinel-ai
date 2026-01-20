from tree_sitter_language_pack import get_parser

def get_functions_from_code(source_code):
    parser = get_parser("python")
    tree = parser.parse(bytes(source_code, "utf8"))
    root_node = tree.root_node
    
    functions = []
    for child in root_node.children:
        if child.type == "function_definition":
            name_node = child.child_by_field_name("name")
            name = source_code[name_node.start_byte : name_node.end_byte]
            full_body = child.text.decode('utf8')
            
            functions.append({"name": name,
             "content": full_body,
             "start_byte": child.start_byte,
             "end_byte": child.end_byte})
    return functions

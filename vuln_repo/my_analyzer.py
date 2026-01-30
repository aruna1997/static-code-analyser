import libcst.matchers as m
import argparse

# --- CUSTOM RULE DEFINITION ---
# Requirement: "Provide custom rule"
class SubprocessFixer(cst.CSTTransformer):
    """Rule: Find subprocess.call(..., shell=True) and set shell=False."""
    def leave_Call(self, original_node, updated_node):
        # Matcher to find subprocess.call with shell=True
        if m.matches(updated_node, m.Call(
            func=m.Attribute(value=m.Name("subprocess"), attr=m.Name("call")),
            args=[m.ZeroOrMore(), m.Arg(keyword=m.Name("shell"), value=m.Name("True")), m.ZeroOrMore()]
        )):
            # Requirement: "Flag to fix the changes"
            new_args = []
            for arg in updated_node.args:
                if m.matches(arg, m.Arg(keyword=m.Name("shell"))):
                    new_args.append(arg.with_changes(value=cst.Name("False")))
                else:
                    new_args.append(arg)
            return updated_node.with_changes(args=new_args)
        return updated_node

def run_analyzer(file_path, fix=False):
    with open(file_path, "r") as f:
        code = f.read()

    tree = cst.parse_module(code)
    wrapper = cst.MetadataWrapper(tree)

    # Apply our custom fixer
    transformer = SubprocessFixer()
    new_tree = tree.visit(transformer)

    if fix:
        with open(file_path, "w") as f:
            f.write(new_tree.code)
        print(f"✅ Fixed {file_path}")
    else:
        if tree.code != new_tree.code:
            print(f"❌ Issue found in {file_path}: Dangerous subprocess call detected.")
            sys.exit(1) # Exit with error for pre-commit

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+")
    parser.add_argument("--fix", action="store_true")
    args = parser.parse_args()

    for f in args.files:
        run_analyzer(f, fix=args.fix)

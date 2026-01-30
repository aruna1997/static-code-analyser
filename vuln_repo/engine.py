from typing import List

class AnalysisEngine:
    def __init__(self, rules: List[cst.CSTTransformer]):
        self.rules = rules
        self.violations = []

    def analyze_and_fix(self, source_code: str, apply_fix: bool = False):
        wrapper = cst.MetadataWrapper(cst.parse_module(source_code))
        modified_tree = wrapper.module

        # Sequentially apply all rules
        for rule in self.rules:
            modified_tree = modified_tree.visit(rule)
            # In a real tool, rules would log violations to self.violations here

        return modified_tree.code if apply_fix else source_code

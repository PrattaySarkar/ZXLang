# zxlang_interpreter.py v3 - full ZXLang
import sys

variables = {}
functions = {}

def eval_expr(expr):
    """Evaluate math, variables, lists, and strings"""
    expr = expr.strip()
    for var in variables:
        expr = expr.replace(var, str(variables[var]))
    try:
        # allow list creation, e.g., [1,2,3]
        return eval(expr)
    except Exception:
        return expr.strip('"')

def run_block(lines):
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line == "" or line.startswith("#"):
            i += 1
            continue

        # SAY
        if line.startswith("say "):
            content = line[4:].strip()
            print(eval_expr(content))
            i += 1
            continue

        # ASSIGNMENT
        if "=" in line and not line.startswith("func "):
            var, expr = line.split("=", 1)
            variables[var.strip()] = eval_expr(expr.strip())
            i += 1
            continue

        # IF / ELSE
        if line.startswith("if "):
            condition = line[3:].split("then")[0].strip()
            block_lines = []
            i += 1
            while i < len(lines) and lines[i].startswith("    "):
                block_lines.append(lines[i][4:])
                i += 1
            if eval_expr(condition):
                run_block(block_lines)
            continue

        if line.startswith("else"):
            block_lines = []
            i += 1
            while i < len(lines) and lines[i].startswith("    "):
                block_lines.append(lines[i][4:])
                i += 1
            run_block(block_lines)
            continue

        # LOOP (fixed count)
        if line.startswith("loop "):
            parts = line.split(" times do")
            count = int(eval_expr(parts[0][5:].strip()))
            block_lines = []
            i += 1
            while i < len(lines) and lines[i].startswith("    "):
                block_lines.append(lines[i][4:])
                i += 1
            for _ in range(count):
                run_block(block_lines)
            continue

        # WHILE LOOP
        if line.startswith("while "):
            condition = line[6:].split(" do")[0].strip()
            block_lines = []
            i += 1
            while i < len(lines) and lines[i].startswith("    "):
                block_lines.append(lines[i][4:])
                i += 1
            while eval_expr(condition):
                run_block(block_lines)
            continue

        # FUNCTIONS
        if line.startswith("func "):
            name_args = line[5:].split(" do")
            name = name_args[0].split("(")[0].strip()
            args = name_args[0].split("(")[1].strip(") ").split(",")
            args = [a.strip() for a in args if a.strip() != ""]
            block_lines = []
            i += 1
            while i < len(lines) and lines[i].startswith("    "):
                block_lines.append(lines[i][4:])
                i += 1
            functions[name] = (args, block_lines)
            continue

        # CALL FUNCTIONS
        if "(" in line and line.endswith(")"):
            name = line.split("(")[0].strip()
            arg_values = line.split("(")[1].strip(")").split(",")
            arg_values = [eval_expr(a.strip()) for a in arg_values if a.strip() != ""]
            if name in functions:
                args, block = functions[name]
                saved_vars = variables.copy()
                for a, v in zip(args, arg_values):
                    variables[a] = v
                run_block(block)
                variables.update(saved_vars)
            i += 1
            continue

        # LIST OPERATIONS: append, pop
        if ".append(" in line:
            var, rest = line.split(".append(", 1)
            var = var.strip()
            value = eval_expr(rest.rstrip(")"))
            variables[var].append(value)
            i += 1
            continue
        if ".pop()" in line:
            var = line.split(".pop()")[0].strip()
            variables[var].pop()
            i += 1
            continue

        print(f"Unknown command: {line}")
        i += 1

def run_file(filename):
    with open(filename) as f:
        lines = f.readlines()
    run_block(lines)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python zxlang_interpreter.py program.zx")
    else:
        run_file(sys.argv[1])
#!/usr/bin/env python3
# himiko_interp.py
# シンプルな「ヒミコ」擬似インタプリタ（日本語→即時実行）

import sys
import ast

# --- 安全な式評価（AST を辿って許可ノードのみ実行） ---
def eval_expr(expr_str, env):
    """
    安全に式を評価する。env は変数辞書。
    サポート: 数値, 文字列, 変数, + - * / %, 比較, and/or, not, () 
    """
    node = ast.parse(expr_str, mode="eval")
    return _eval_ast(node.body, env)

def _eval_ast(node, env):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        if node.id in env:
            return env[node.id]
        raise NameError(f"未定義の変数: {node.id}")
    if isinstance(node, ast.BinOp):
        left = _eval_ast(node.left, env)
        right = _eval_ast(node.right, env)
        if isinstance(node.op, ast.Add): return left + right
        if isinstance(node.op, ast.Sub): return left - right
        if isinstance(node.op, ast.Mult): return left * right
        if isinstance(node.op, ast.Div): return left / right
        if isinstance(node.op, ast.FloorDiv): return left // right
        if isinstance(node.op, ast.Mod): return left % right
        if isinstance(node.op, ast.Pow): return left ** right
        raise ValueError("未サポートの二項演算")
    if isinstance(node, ast.UnaryOp):
        val = _eval_ast(node.operand, env)
        if isinstance(node.op, ast.USub): return -val
        if isinstance(node.op, ast.UAdd): return +val
        if isinstance(node.op, ast.Not): return not val
        raise ValueError("未サポートの単項演算")
    if isinstance(node, ast.Compare):
        left = _eval_ast(node.left, env)
        results = []
        for op, comparator in zip(node.ops, node.comparators):
            right = _eval_ast(comparator, env)
            if isinstance(op, ast.Eq): results.append(left == right)
            elif isinstance(op, ast.NotEq): results.append(left != right)
            elif isinstance(op, ast.Lt): results.append(left < right)
            elif isinstance(op, ast.LtE): results.append(left <= right)
            elif isinstance(op, ast.Gt): results.append(left > right)
            elif isinstance(op, ast.GtE): results.append(left >= right)
            else: raise ValueError("未サポートの比較演算子")
            left = right
        # チェイン比較はすべて True なら True
        return all(results)
    if isinstance(node, ast.BoolOp):
        if isinstance(node.op, ast.And):
            for valnode in node.values:
                if not _eval_ast(valnode, env):
                    return False
            return True
        if isinstance(node.op, ast.Or):
            for valnode in node.values:
                if _eval_ast(valnode, env):
                    return True
            return False
    # 許可しないノードの場合は例外
    raise ValueError(f"未サポートの式要素: {type(node).__name__}")

# --- インタプリタ ---
def run_program(lines):
    env = {}  # 変数環境
    in_main = False
    # ブロック有効フラグのスタック。各要素は True/False。ネストされた if の状態を保持。
    active_stack = []

    def current_active():
        return all(active_stack) if active_stack else True

    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue

        # 関数 メイン() の開始
        if line.startswith("関数 メイン"):
            in_main = True
            continue
        if not in_main:
            # main の前の行は無視（将来的に複数関数に拡張可）
            continue

        # もし (condition)
        if line.startswith("もし"):
            # もし (x > 3) のような形式を想定
            cond_text = line[len("もし"):].strip()
            if cond_text.startswith("(") and cond_text.endswith(")"):
                cond_text = cond_text[1:-1].strip()
            try:
                cond_val = bool(eval_expr(cond_text, env))
            except Exception as e:
                print(f"条件評価エラー: {e}")
                cond_val = False
            # ブロック内命令の有効/無効は親の状態も考慮
            if active_stack:
                active_stack.append(current_active() and cond_val)
            else:
                active_stack.append(cond_val)
            continue

        # 終わり -> ブロック終了（if / 関数 終わり）
        if line == "終わり":
            if active_stack:
                active_stack.pop()
            else:
                # 関数 メイン の終わりなら終了
                if in_main:
                    break
            continue

        # 表示(...)
        if line.startswith("表示"):
            # 表示("文字列") or 表示(x + 1)
            inside = line[len("表示"):].strip()
            if inside.startswith("(") and inside.endswith(")"):
                expr_text = inside[1:-1].strip()
                if current_active():
                    try:
                        val = eval_expr(expr_text, env)
                        print(val)
                    except Exception as e:
                        print(f"表示評価エラー: {e}")
            else:
                print("表示構文エラー")
            continue

        # 変数 x = expr
        if line.startswith("変数 "):
            # "変数 x = 5" を想定
            rest = line[len("変数 "):].strip()
            if "=" in rest:
                name, expr = rest.split("=", 1)
                name = name.strip()
                expr = expr.strip()
                if current_active():
                    try:
                        val = eval_expr(expr, env)
                        env[name] = val
                    except Exception as e:
                        print(f"変数代入エラー: {e}")
                continue
            else:
                print("変数定義構文エラー")
                continue

        # 代入（省略形: x = expr） を許可する（必要なら）
        if "=" in line:
            name, expr = line.split("=", 1)
            name = name.strip()
            expr = expr.strip()
            if current_active():
                try:
                    val = eval_expr(expr, env)
                    env[name] = val
                except Exception as e:
                    print(f"代入エラー: {e}")
            continue

        # 未知の行は警告
        print(f"警告: 未知の行をスキップ -> {line}")

def main():
    if len(sys.argv) < 2:
        print("使い方: python3 himiko_interp.py program.jp")
        sys.exit(1)
    fname = sys.argv[1]
    with open(fname, "r", encoding="utf-8") as f:
        lines = f.readlines()
    run_program(lines)

if __name__ == "__main__":
    main()


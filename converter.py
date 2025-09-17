def convert_japanese_to_c(jp_code: str) -> str:
    lines = jp_code.splitlines()
    c_code = []
    
    for line in lines:
        line = line.strip()
        if line.startswith("関数 メイン"):
            c_code.append("int main() {")
        elif line.startswith("表示("):
            msg = line.replace("表示(", "").replace(")", "").strip('"')
            c_code.append(f'    printf("{msg}\\n");')
        elif line.startswith("終わり"):
            c_code.append("}")
    
    # 必要なヘッダを追加
    header = "#include <stdio.h>\n\n"
    return header + "\n".join(c_code)


# 動作確認
jp_program = """
関数 メイン()
    表示("こんにちは、世界！")
終わり
"""

c_program = convert_japanese_to_c(jp_program)
print(c_program)


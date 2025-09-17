def convert_japanese_to_c(jp_code: str) -> str:
    lines = jp_code.splitlines()
    c_code = []
    
    for line in lines:
        line = line.strip()
        
        # 関数
        if line.startswith("関数 メイン"):
            c_code.append("int main() {")
        
        # 変数定義
        elif line.startswith("変数 "):
            parts = line.replace("変数", "").split("=")
            name = parts[0].strip()
            value = parts[1].strip()
            c_code.append(f"    int {name} = {value};")
        
        # 条件分岐
        elif line.startswith("もし "):
            cond = line.replace("もし", "").strip("() ")
            c_code.append(f"    if ({cond}) " + "{")
        
        # 表示
        elif line.startswith("表示("):
            msg = line.replace("表示(", "").replace(")", "")
            if msg.startswith('"') and msg.endswith('"'):
                msg = msg.strip('"')
                c_code.append(f'        printf("{msg}\\n");')
            else:
                c_code.append(f'        printf("%d\\n", {msg});')
        
        # 終わり
        elif line == "終わり":
            c_code.append("    }")
    
    header = "#include <stdio.h>\n\n"
    return header + "\n".join(c_code)



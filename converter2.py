def convert_japanese_to_c(jp_code: str) -> str:
    lines = jp_code.splitlines()
    c_code = []
    
    for line in lines:
        line = line.strip()
        
        # 関数
        if line.startswith("関数 メイン"):
            c_code.append("int main() {")
        
        # 表示
        elif line.startswith("表示("):
            msg = line.replace("表示(", "").replace(")", "")
            # 数字や変数ならそのまま, 文字列ならprintfで出力
            if msg.startswith('"') and msg.endswith('"'):
                msg = msg


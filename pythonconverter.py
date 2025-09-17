c_program = convert_japanese_to_c(jp_code)
with open("program.c", "w", encoding="utf-8") as f:
    f.write(c_program)
print("✅ program.c を生成しました")


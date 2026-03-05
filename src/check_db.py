import sqlite3

con = sqlite3.connect("outfit.db")
cur = con.cursor()

# 查看所有表
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cur.fetchall()

print("数据库中的表：")
for table in tables:
    print(f"  - {table[0]}")
    
    # 查看每个表的结构
    cur.execute(f"PRAGMA table_info({table[0]})")
    columns = cur.fetchall()
    print("    列：")
    for col in columns:
        print(f"      {col[1]} ({col[2]})")
    
    # 查看数据数量
    cur.execute(f"SELECT COUNT(*) FROM {table[0]}")
    count = cur.fetchone()[0]
    print(f"    数据量：{count} 行\n")

con.close()
import sqlite3


def create_tables():
    conn = sqlite3.connect('so_list.db')
    c = conn.cursor()

    # 用户表
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE,
                  password TEXT)''')

    # 问答记录表
    c.execute('''CREATE TABLE IF NOT EXISTS history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  question TEXT,
                  answer TEXT,
                  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')

    # 预设问答对
    c.execute('''CREATE TABLE IF NOT EXISTS qa_pairs
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  question TEXT UNIQUE,
                  answer TEXT)''')

    # 示例数据
    c.executemany('INSERT OR IGNORE INTO qa_pairs (question, answer) VALUES (?, ?)',
                  [("提审", "请访问官网退货页面提交申请"),
                   ("查询", "登录后在我的订单查看物流信息"),
                   ("修改", "在个人中心的安全设置中修改")])

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
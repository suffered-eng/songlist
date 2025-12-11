import sqlite3
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox

from volcenginesdkarkruntime import Ark

# 请确保您已将 API Key 存储在环境变量 ARK_API_KEY 中
# 初始化Ark客户端，从环境变量中读取您的API Key
client = Ark(
    # 此为默认路径，您可根据业务所在地域进行配置
    base_url="https://ark.cn-beijing.volces.com/api/v3",
    # 从环境变量中获取您的 API Key。此为默认方式，您可根据需要进行修改
    api_key="d4b21792-4caa-4b2a-92f6-987ef19ab902",
)

#
# stream = client.chat.completions.create(
#     model="deepseek-v3-250324",
#     messages=[
#         {"role": "system", "content": "请介绍一下济南"},
#         {"role": "user", "content": "请介绍一下中国"},
#     ],
#     # 响应内容是否流式返回
#     stream=True,
# )
# for chunk in stream:
#     if not chunk.choices:
#         continue
#     print(chunk.choices[0].delta.content, end="")
# print()

# ------------------ 样式配置 ------------------
def configure_styles():
    """配置全局界面样式"""
    style = ttk.Style()
    style.theme_use('clam')

    # 圆角按钮样式
    style.configure('Rounded.TButton',
                    borderwidth=0,
                    relief="flat",
                    foreground="#ffffff",
                    background="#4CAF50",
                    font=('微软雅黑', 12),
                    padding=10,
                    bordercolor="#4CAF50")
    style.map('Rounded.TButton',
              background=[('active', '#45a049')])

    # 输入框样式
    style.configure('Custom.TEntry',
                    padding=8,
                    relief="flat",
                    bordercolor="#cccccc",
                    lightcolor="#cccccc",
                    darkcolor="#cccccc")

    # 标题标签样式
    style.configure('Header.TLabel',
                    font=('微软雅黑', 16, 'bold'),
                    foreground="#333333")


# ------------------ 数据库操作 ------------------
def create_tables():
    """初始化数据库表结构"""
    conn = sqlite3.connect('so_list.db')
    c = conn.cursor()

    # 用户表
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE,
                  password TEXT)''')

    # 问答表
    c.execute('''CREATE TABLE IF NOT EXISTS qa_pairs
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  question TEXT,
                  answer TEXT)''')

    # 历史记录表
    c.execute('''CREATE TABLE IF NOT EXISTS history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  question TEXT,
                  answer TEXT,
                  timestamp DATETIME)''')

    conn.commit()
    conn.close()


# ------------------ 智能问答逻辑 ------------------
def simple_match(question, qa_list):
    """简单问答匹配算法"""
    question = question.lower().strip()
    for q, a in qa_list:
        if q.lower().strip() == question:
            return a
    return "暂时没有这个问题的答案"


# ------------------ 登录窗口 ------------------
class LoginWindow:
    def __init__(self):
        self.win = tk.Tk()
        self._setup_window()
        self._create_widgets()

        # 添加测试数据


    def _setup_window(self):
        """窗口基础设置"""
        self.win.title("基于NLP的客服智能问答系统")
        self.win.geometry("1080x720")
        self.win.configure(bg="#f5f5f5")
        configure_styles()

    def _create_widgets(self):
        """创建界面组件"""
        main_frame = ttk.Frame(self.win, padding=25)
        main_frame.pack(expand=True, fill='both')

        # 标题
        ttk.Label(main_frame, text="基于NLP的客服智能问答系统", style='Header.TLabel').pack(pady=20)

        # 表单容器
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=15)

        # 用户名输入
        ttk.Label(form_frame, text="用户名：").grid(row=0, column=0, padx=10, pady=12, sticky='e')
        self.username = ttk.Entry(form_frame, style='Custom.TEntry', width=28)
        self.username.grid(row=0, column=1)

        # 密码输入
        ttk.Label(form_frame, text="密　码：").grid(row=1, column=0, padx=10, pady=12, sticky='e')
        self.password = ttk.Entry(form_frame, show="•", style='Custom.TEntry', width=28)
        self.password.grid(row=1, column=1)

        # 登录按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=25)
        ttk.Button(btn_frame, text="登　录", style='Rounded.TButton',
                   command=self.login).pack(ipadx=40)

    def _init_test_data(self):
        """初始化测试数据"""
        conn = sqlite3.connect('so_list.db')
        c = conn.cursor()

        # 添加测试用户
        c.execute("INSERT OR IGNORE INTO users (username, password) VALUES (?, ?)",
                  ("test", "123456"))

        # 添加示例问答
        c.execute("INSERT OR IGNORE INTO qa_pairs (question, answer) VALUES (?, ?)",
                  ("如何重置密码", "请访问用户中心进行密码重置"))
        conn.commit()
        conn.close()

    def login(self):
        """登录验证逻辑"""
        conn = sqlite3.connect('so_list.db')
        c = conn.cursor()

        c.execute("SELECT id FROM users WHERE username=? AND password=?",
                  (self.username.get(), self.password.get()))
        user_id = c.fetchone()

        if user_id:
            self.win.destroy()
            MainWindow(user_id[0])

        else:
            messagebox.showerror("登录失败", "用户名或密码错误")
        conn.close()


# ------------------ 主界面 ------------------
class MainWindow:
    def __init__(self, user_id):
        self.user_id = user_id
        self.win = tk.Tk()
        self._setup_window()
        self._create_widgets()

    def _setup_window(self):
        """窗口基础设置"""
        self.win.title("基于NLP的客服智能问答系统")
        self.win.geometry("1080x720")
        # self.state('zoomed')
        self.win.configure(bg="#f5f5f5")
        configure_styles()

    def _create_widgets(self):
        """创建界面组件"""
        main_frame = ttk.Frame(self.win, padding=25)
        main_frame.pack(expand=True, fill='both')

        # 系统标题
        ttk.Label(main_frame, text="基于NLP的客服智能问答系统", style='Header.TLabel').pack(pady=15)

        # 输入区域
        input_frame = ttk.Frame(main_frame)
        input_frame.pack(pady=20)

        ttk.Label(input_frame, text="用户提问：", font=('微软雅黑', 12)).pack(side='left')
        self.question = ttk.Entry(input_frame, style='Custom.TEntry', width=69)
        self.question.pack(side='left', padx=15)


        # 提交按钮
        ttk.Button(main_frame, text="提　交", style='Rounded.TButton',
                   command=self.get_answer).pack(ipadx=50)

        # 答案显示区域
        # 创建一个带有垂直滚动条的文本组件
        # ttk.title("会话结果")
        # ttk.geometry("1080x760")
        # text_area = scrolledtext.ScrolledText(ttk, wrap=tk.WORD, width=40, height=10)
        # text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        # sample_text = "会话结果将显示在此区域"

        self.answer = ttk.Label(main_frame,
                                text="会话结果将显示在此区域",
                                wraplength=900,
                                font=('微软雅黑', 12),
                                background="#ffffff",
                                padding=20,
                                relief="groove",
                                justify="center",
                                anchor="center")

        self.answer.pack(fill='x', pady=25)
        # text_area.insert(tk.END, sample_text)

        # 禁用文本编辑，使其仅用于显示
        # text_area.config(state=tk.DISABLED)

        # 运行主循环
        # ttk.mainloop()
        # 功能按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=15)

        ttk.Button(btn_frame, text="问答知识库", style='Rounded.TButton',
                   command=self.show_history).pack(side='left', padx=20)
        ttk.Button(btn_frame, text="退出系统", style='Rounded.TButton',
                   command=self.win.destroy).pack(side='left', padx=20)

    def get_answer(self):
        # 更新界面
        self.answer.config(text="问题提交NLP模型，分析处理中,请耐心等待。。")
        """获取答案并保存记录"""
        conn = sqlite3.connect('so_list.db')
        c = conn.cursor()
        # 获取问答数据
        c.execute("SELECT question, answer FROM qa_pairs")
        qa_list = c.fetchall()
        # 处理用户提问
        # response = textwrap.fill(text, width=70)
        user_question = self.question.get().strip()
        # print("获取输入框中的内容")
        # print(user_question)
        if not user_question:
            messagebox.showwarning("输入提示", "请输入有效问题")
            return
        # myans = "圆周率第99位是多少"
        # 更新界面
        self.answer.config(text="NLP模型深度学习思考中,请耐心等待。。")
        completion = client.chat.completions.create(
            # 指定您创建的方舟推理接入点 ID，此处已帮您修改为您的推理接入点 ID
            model="deepseek-v3-250324",
            messages=[
                {"role": "system", "content": "Hello~"},
                {"role": "user", "content": user_question},
            ],
        )
        # 更新界面
        self.answer.config(text="NLP模型学习思考完成,结果即将呈现。。")
        # 获取答案
        response = completion.choices[0].message.content
        # print(response)

        self.answer.config(text="关键词有误，请更换后重新提交。。")
        # 更新界面
        self.answer.config(text=response)

        # 保存历史记录
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT INTO history (user_id, question, answer, timestamp) VALUES (?, ?, ?, ?)",
                  (self.user_id, user_question, response, timestamp))
        conn.commit()
        conn.close()

    def show_history(self):
        """显示历史记录窗口"""
        history_win = tk.Toplevel(self.win)
        history_win.title("问答知识库")
        history_win.geometry("1800x780")
        configure_styles()

        # 容器框架
        main_frame = ttk.Frame(history_win, padding=20)
        main_frame.pack(expand=True, fill='both')

        # 滚动条
        scroll_y = ttk.Scrollbar(main_frame)
        scroll_x = ttk.Scrollbar(main_frame, orient='horizontal')

        # 树状表格
        columns = ('time', 'question', 'answer')
        tree = ttk.Treeview(main_frame,
                            columns=columns,
                            show='headings',
                            yscrollcommand=scroll_y.set,
                            xscrollcommand=scroll_x.set)

        # 配置列
        tree.heading('time', text='时间', anchor='w')
        tree.heading('question', text='问题', anchor='w')
        tree.heading('answer', text='回答', anchor='w')
        tree.column('time', width=150, anchor='w')
        tree.column('question', width=150, anchor='w')
        tree.column('answer', width=990, anchor='w')

        # 布局
        tree.grid(row=0, column=0, sticky='nsew')
        scroll_y.grid(row=0, column=1, sticky='ns')
        scroll_x.grid(row=1, column=0, sticky='ew')

        # 配置滚动条
        scroll_y.config(command=tree.yview)
        scroll_x.config(command=tree.xview)

        # 获取数据
        conn = sqlite3.connect('so_list.db')
        c = conn.cursor()
        c.execute("SELECT timestamp, question, answer FROM history WHERE user_id=? ORDER BY timestamp DESC",
                  (self.user_id,))

        for row in c.fetchall():
            tree.insert('', 'end', values=row)

        conn.close()


# ------------------ 程序入口 ------------------
if __name__ == "__main__":

    LoginWindow().win.mainloop()
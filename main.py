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


# ------------------ 样式配置 ------------------
def configure_styles():
    """配置全局界面样式"""
    style = ttk.Style()
    # 尝试使用 clam 主题，不可用则回退默认主题，避免 TclError 导致程序退出
    try:
        style.theme_use('clam')
    except Exception:
        try:
            style.theme_use('default')
        except Exception:
            pass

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
                  answer TEXT,
                  tag TEXT)''')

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

    def _setup_window(self):
        """窗口基础设置"""
        self.win.title("基于NLP的客服智能问答系统")
        self.win.geometry("1080x720")
        self.win.configure(bg="#f5f5f5")
        configure_styles()
        self._bring_to_front()

    def _bring_to_front(self):
        self.win.update_idletasks()
        self.win.deiconify()
        self.win.lift()
        try:
            self.win.attributes("-topmost", True)
            self.win.after(300, lambda: self.win.attributes("-topmost", False))
        except Exception:
            pass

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

        # 按钮容器
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=20)

        # 登录按钮
        login_btn = ttk.Button(btn_frame, text="登　录", style='Rounded.TButton',
                               command=self.login, width=15)
        login_btn.pack(side='left', padx=20)

        # 注册按钮
        register_btn = ttk.Button(btn_frame, text="注　册", style='Rounded.TButton',
                                  command=self.show_register_window, width=15)
        register_btn.pack(side='left', padx=20)

    def show_register_window(self):
        """显示注册窗口"""
        register_win = tk.Toplevel(self.win)
        register_win.title("用户注册")
        register_win.geometry("400x450")

        # 创建主框架
        main_frame = ttk.Frame(register_win)
        main_frame.pack(expand=True, fill='both')

        # 标题
        ttk.Label(main_frame, text="用户注册", style='Header.TLabel').pack(pady=(10, 15))

        # 用户名输入
        ttk.Label(main_frame, text="用户名：").pack(anchor='w')
        username_entry = ttk.Entry(main_frame, style='Custom.TEntry', width=30)
        username_entry.pack(fill='x', pady=(0, 10))

        # 密码输入
        ttk.Label(main_frame, text="密码：").pack(anchor='w')
        password_entry = ttk.Entry(main_frame, show="•", style='Custom.TEntry', width=30)
        password_entry.pack(fill='x', pady=(0, 10))

        # 确认密码
        ttk.Label(main_frame, text="确认密码：").pack(anchor='w')
        confirm_entry = ttk.Entry(main_frame, show="•", style='Custom.TEntry', width=30)
        confirm_entry.pack(fill='x', pady=(0, 10))

        # 用户名验证规则说明
        rules_frame = ttk.Frame(main_frame)
        rules_frame.pack(fill='x', pady=(0, 10))

        rules_text = """用户名规则：
1. 长度必须在 4-20 个字符之间
2. 只能包含字母、数字和下划线
3. 必须以字母开头
4. 不能包含特殊字符"""

        ttk.Label(rules_frame, text=rules_text, wraplength=300).pack()

        def validate_username(username):
            """验证用户名是否符合规则"""
            if len(username) < 4 or len(username) > 20:
                return False, "用户名长度必须在 4-20 个字符之间"
            if not username[0].isalpha():
                return False, "用户名必须以字母开头"
            if not all(c.isalnum() or c == '_' for c in username):
                return False, "用户名只能包含字母、数字和下划线"
            return True, "用户名格式正确"

        def register():
            """注册新用户"""
            username = username_entry.get().strip()
            password = password_entry.get()
            confirm = confirm_entry.get()

            # 验证用户名
            is_valid, message = validate_username(username)
            if not is_valid:
                messagebox.showerror("注册失败", message)
                return

            # 验证密码
            if not password:
                messagebox.showerror("注册失败", "密码不能为空")
                return
            if password != confirm:
                messagebox.showerror("注册失败", "两次输入的密码不一致")
                return

            # 检查用户名是否已存在
            conn = sqlite3.connect('so_list.db')
            c = conn.cursor()
            c.execute("SELECT id FROM users WHERE username=?", (username,))
            if c.fetchone():
                messagebox.showerror("注册失败", "用户名已存在")
                conn.close()
                return

            # 保存新用户
            try:
                c.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                          (username, password))
                conn.commit()
                messagebox.showinfo("注册成功", "账号注册成功，请返回登录")
                register_win.destroy()
            except Exception as e:
                messagebox.showerror("注册失败", f"注册过程中出现错误：{str(e)}")
            finally:
                conn.close()

        # 注册按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill='x', pady=(5, 0))

        ttk.Button(btn_frame, text="注册", style='Rounded.TButton',
                   command=register, width=20).pack()

    def login(self):
        """登录验证逻辑"""
        conn = sqlite3.connect('so_list.db')
        c = conn.cursor()

        c.execute("SELECT id, username FROM users WHERE username=? AND password=?",
                  (self.username.get(), self.password.get()))
        user_data = c.fetchone()

        if user_data:
            self.win.destroy()
            MainWindow(user_data[0], user_data[1])
        else:
            messagebox.showerror("登录失败", "用户名或密码错误")
        conn.close()


# ------------------ 主界面 ------------------
class MainWindow:
    def __init__(self, user_id, username):
        self.user_id = user_id
        self.username = username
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
        self._bring_to_front()

    def _create_widgets(self):
        """创建界面组件"""
        main_frame = ttk.Frame(self.win, padding=25)
        main_frame.pack(expand=True, fill='both')

        # 系统标题和用户信息
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill='x', pady=15)

        ttk.Label(header_frame, text="基于NLP的客服智能问答系统", style='Header.TLabel').pack(side='left')
        ttk.Label(header_frame, text=f"当前用户：{self.username}",
                  font=('微软雅黑', 12)).pack(side='right')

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

        # 功能按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=15)

        ttk.Button(btn_frame, text="问答记录", style='Rounded.TButton',
                   command=self.show_history).pack(side='left', padx=20)

        # 相似度阈值设置按钮
        ttk.Button(btn_frame, text="相似度阈值设置", style='Rounded.TButton',
                   command=self.show_similarity_threshold_demo).pack(side='left', padx=20)

        # 如果是管理员，添加问答知识库按钮
        if self.username == 'admin':
            ttk.Button(btn_frame, text="问答知识库", style='Rounded.TButton',
                       command=self.show_qa_database).pack(side='left', padx=20)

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
        user_question = self.question.get().strip()

        if not user_question:
            messagebox.showwarning("输入提示", "请输入有效问题")
            return

        # 更新界面
        self.answer.config(text="正在匹配知识库中的答案，请稍候...")

        # 计算相似度并找到最匹配的答案
        best_match = None
        max_similarity = 0

        for q, a in qa_list:
            similarity = self.calculate_similarity(user_question, q)
            if similarity > max_similarity:
                max_similarity = similarity
                best_match = (q, a)

        # 如果找到相似度大于 0.6 的匹配，返回对应的答案
        if best_match and max_similarity > 0.6:
            response = best_match[1]
            self.answer.config(text=response)

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            c.execute("INSERT INTO history (user_id, question, answer, timestamp) VALUES (?, ?, ?, ?)",
                      (self.user_id, user_question, response, timestamp))
            conn.commit()
            conn.close()


        else:
            response = "NLP模型深度学习思考中,请耐心等待。。"
            self.answer.config(text=response)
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
            self.answer.config(text=response)

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            c.execute("INSERT INTO history (user_id, question, answer, timestamp) VALUES (?, ?, ?, ?)",
                      (self.user_id, user_question, response, timestamp))
            conn.commit()
            conn.close()

            self.show_review_dialog(user_question, response)

    """计算两个字符串的相似度"""

    def calculate_similarity(self, str1, str2):
        # 1) 规范化：转小写、去空白、去中英文标点
        import string
        def normalize(s: str) -> str:
            s = s.lower().strip()
            cn_punct = '，。！？；：、“”‘’（）《》〈〉【】—…··-？、！：；（），。'
            tbl = str.maketrans('', '', string.punctuation + cn_punct)
            return s.translate(tbl)

        s1 = normalize(str1)
        s2 = normalize(str2)
        if s1 == s2:
            return 1.0
        if not s1 or not s2:
            return 0.0

        # 2) 字符集合相似度（Jaccard）
        set1, set2 = set(s1), set(s2)
        char_set_jaccard = len(set1 & set2) / (len(set1 | set2) or 1)

        # 3) 字符二元组 Dice 系数（对短句敏感且鲁棒）
        def bigrams(s: str):
            return [s[i:i+2] for i in range(len(s)-1)] if len(s) >= 2 else [s]
        b1, b2 = bigrams(s1), bigrams(s2)
        set_b1, set_b2 = set(b1), set(b2)
        bigram_dice = (2 * len(set_b1 & set_b2)) / ((len(set_b1) + len(set_b2)) or 1)

        # 4) 最长公共子序列（LCS）相似度，对中文未分词情况下效果好
        def lcs_len(a: str, b: str) -> int:
            n, m = len(a), len(b)
            dp = [[0]*(m+1) for _ in range(n+1)]
            for i in range(1, n+1):
                ai = a[i-1]
                row = dp[i]
                prev_row = dp[i-1]
                for j in range(1, m+1):
                    if ai == b[j-1]:
                        row[j] = prev_row[j-1] + 1
                    else:
                        row[j] = row[j-1] if row[j-1] > prev_row[j] else prev_row[j]
            return dp[n][m]
        lcs_ratio = lcs_len(s1, s2) / max(len(s1), len(s2))

        # 5) 综合权重：LCS 0.5 + bigram Dice 0.4 + 字符集合 0.1
        score = 0.5 * lcs_ratio + 0.4 * bigram_dice + 0.1 * char_set_jaccard
        if score < 0:
            score = 0.0
        elif score > 1:
            score = 1.0
        return score

    """显示历史记录窗口"""

    def show_history(self):

        history_win = tk.Toplevel(self.win)
        history_win.title("问答记录")
        history_win.geometry("1080x720")
        configure_styles()

        main_frame = ttk.Frame(history_win, padding=20)
        main_frame.pack(expand=True, fill='both')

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

    """显示问答知识库窗口"""

    def show_qa_database(self):
        qa_win = tk.Toplevel(self.win)
        qa_win.title("问答知识库管理")
        qa_win.geometry("1800x780")
        configure_styles()

        main_frame = ttk.Frame(qa_win, padding=20)
        main_frame.pack(expand=True, fill='both')

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill='x', pady=(0, 10))

        # 添加按钮
        ttk.Button(btn_frame, text="添加问答", style='Rounded.TButton',
                   command=lambda: self.add_qa_pair(qa_win, tree)).pack(side='left', padx=5)

        # 删除按钮
        ttk.Button(btn_frame, text="删除选中", style='Rounded.TButton',
                   command=lambda: self.delete_qa_pair(tree)).pack(side='left', padx=5)

        # 编辑按钮
        ttk.Button(btn_frame, text="编辑选中", style='Rounded.TButton',
                   command=lambda: self.edit_qa_pair(qa_win, tree)).pack(side='left', padx=5)

        # 搜索框架
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill='x', pady=(0, 10))

        ttk.Label(search_frame, text="搜索：").pack(side='left')
        search_entry = ttk.Entry(search_frame, style='Custom.TEntry', width=40)
        search_entry.pack(side='left', padx=5)

        ttk.Button(search_frame, text="搜索", style='Rounded.TButton',
                   command=lambda: self.search_qa_pairs(tree, search_entry.get())).pack(side='left', padx=5)

        ttk.Button(search_frame, text="重置", style='Rounded.TButton',
                   command=lambda: self.refresh_qa_pairs(tree)).pack(side='left', padx=5)

        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill='both', expand=True)

        scroll_y = ttk.Scrollbar(table_frame)
        scroll_x = ttk.Scrollbar(table_frame, orient='horizontal')

        # 树状表格
        columns = ('id', 'question', 'answer', 'tag')
        tree = ttk.Treeview(table_frame,
                            columns=columns,
                            show='headings',
                            yscrollcommand=scroll_y.set,
                            xscrollcommand=scroll_x.set)

        # 配置列
        tree.heading('id', text='ID', anchor='w')
        tree.heading('question', text='问题', anchor='w')
        tree.heading('answer', text='回答', anchor='w')
        tree.heading('tag', text='标签', anchor='w')
        tree.column('id', width=50, anchor='w')
        tree.column('question', width=400, anchor='w')
        tree.column('answer', width=900, anchor='w')
        tree.column('tag', width=100, anchor='w')

        # 布局
        tree.pack(side='left', fill='both', expand=True)
        scroll_y.pack(side='right', fill='y')
        scroll_x.pack(side='bottom', fill='x')

        # 配置滚动条
        scroll_y.config(command=tree.yview)
        scroll_x.config(command=tree.xview)

        # 初始加载数据
        self.refresh_qa_pairs(tree)

    """刷新问答对列表"""

    def refresh_qa_pairs(self, tree):

        # 清空现有数据
        for item in tree.get_children():
            tree.delete(item)

        # 获取数据
        conn = sqlite3.connect('so_list.db')
        c = conn.cursor()

        # 获取所有数据
        c.execute("SELECT id, question, answer, tag FROM qa_pairs ORDER BY id")

        for row in c.fetchall():
            tree.insert('', 'end', values=row)

        conn.close()

    """搜索问答对"""

    def search_qa_pairs(self, tree, search_text):
        for item in tree.get_children():
            tree.delete(item)

        if not search_text:
            self.refresh_qa_pairs(tree)
            return

        conn = sqlite3.connect('so_list.db')
        c = conn.cursor()

        # 搜索问题或答案中包含搜索文本的记录
        search_pattern = f"%{search_text}%"
        c.execute("SELECT id, question, answer, tag FROM qa_pairs WHERE question LIKE ? OR answer LIKE ? ORDER BY id",
                  (search_pattern, search_pattern))

        for row in c.fetchall():
            tree.insert('', 'end', values=row)

        conn.close()

    """添加新的问答对"""

    def add_qa_pair(self, parent_win, tree):
        add_win = tk.Toplevel(parent_win)
        add_win.title("添加问答对")
        add_win.geometry("800x400")

        # 创建表单
        form_frame = ttk.Frame(add_win, padding=20)
        form_frame.pack(expand=True, fill='both')

        ttk.Label(form_frame, text="问题：").pack(anchor='w')
        question_entry = ttk.Entry(form_frame, style='Custom.TEntry', width=80)
        question_entry.pack(fill='x', pady=(0, 10))

        ttk.Label(form_frame, text="回答：").pack(anchor='w')
        answer_text = tk.Text(form_frame, height=10, width=80)
        answer_text.pack(fill='both', expand=True, pady=(0, 10))

        def save_qa():
            question = question_entry.get().strip()
            answer = answer_text.get("1.0", tk.END).strip()

            if not question or not answer:
                messagebox.showwarning("警告", "问题和回答不能为空！")
                return

            conn = sqlite3.connect('so_list.db')
            c = conn.cursor()
            c.execute("INSERT INTO qa_pairs (question, answer, tag) VALUES (?, ?, ?)",
                      (question, answer, '知识库添加'))
            conn.commit()
            conn.close()

            add_win.destroy()
            self.refresh_qa_pairs(tree)

        # 保存按钮
        ttk.Button(form_frame, text="保存", style='Rounded.TButton',
                   command=save_qa).pack(pady=10)

    """编辑选中的问答对"""

    def edit_qa_pair(self, parent_win, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要编辑的问答对！")
            return

        item = tree.item(selected[0])
        qa_id = item['values'][0]

        edit_win = tk.Toplevel(parent_win)
        edit_win.title("编辑问答对")
        edit_win.geometry("800x400")

        # 创建表单
        form_frame = ttk.Frame(edit_win, padding=20)
        form_frame.pack(expand=True, fill='both')

        ttk.Label(form_frame, text="问题：").pack(anchor='w')
        question_entry = ttk.Entry(form_frame, style='Custom.TEntry', width=80)
        question_entry.insert(0, item['values'][1])
        question_entry.pack(fill='x', pady=(0, 10))

        ttk.Label(form_frame, text="回答：").pack(anchor='w')
        answer_text = tk.Text(form_frame, height=10, width=80)
        answer_text.insert("1.0", item['values'][2])
        answer_text.pack(fill='both', expand=True, pady=(0, 10))

        def save_changes():
            question = question_entry.get().strip()
            answer = answer_text.get("1.0", tk.END).strip()

            if not question or not answer:
                messagebox.showwarning("警告", "问题和回答不能为空！")
                return

            conn = sqlite3.connect('so_list.db')
            c = conn.cursor()
            c.execute("UPDATE qa_pairs SET question=?, answer=?, tag=? WHERE id=?",
                      (question, answer, '知识库添加', qa_id))
            conn.commit()
            conn.close()

            edit_win.destroy()
            self.refresh_qa_pairs(tree)

        # 保存按钮
        ttk.Button(form_frame, text="保存", style='Rounded.TButton',
                   command=save_changes).pack(pady=10)

    """删除选中的问答对"""

    def delete_qa_pair(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要删除的问答对！")
            return

        if messagebox.askyesno("确认", "确定要删除选中的问答对吗？"):
            item = tree.item(selected[0])
            qa_id = item['values'][0]

            conn = sqlite3.connect('so_list.db')
            c = conn.cursor()
            c.execute("DELETE FROM qa_pairs WHERE id=?", (qa_id,))
            conn.commit()
            conn.close()

            self.refresh_qa_pairs(tree)

    """显示答案审核对话框"""

    def show_review_dialog(self, question, answer):

        review_win = tk.Toplevel(self.win)
        review_win.title("答案审核")
        review_win.geometry("600x400")

        # 创建主框架
        main_frame = ttk.Frame(review_win, padding=20)
        main_frame.pack(expand=True, fill='both')

        # 显示问题和答案
        ttk.Label(main_frame, text="问题：", font=('微软雅黑', 12, 'bold')).pack(anchor='w')
        ttk.Label(main_frame, text=question, wraplength=500).pack(fill='x', pady=(0, 10))

        ttk.Label(main_frame, text="答案：", font=('微软雅黑', 12, 'bold')).pack(anchor='w')
        ttk.Label(main_frame, text=answer, wraplength=500).pack(fill='x', pady=(0, 20))

        # 审核按钮框架
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=20)

        def approve():
            """审核通过，将问答对添加到知识库"""
            conn = sqlite3.connect('so_list.db')
            c = conn.cursor()
            c.execute("INSERT INTO qa_pairs (question, answer, tag) VALUES (?, ?, ?)",
                      (question, answer, 'AI生成'))
            conn.commit()
            conn.close()
            messagebox.showinfo("提示", "问答对已添加到知识库！")
            review_win.destroy()

        def reject():
            """审核不通过"""
            messagebox.showinfo("提示", "问答对未添加到知识库。")
            review_win.destroy()

        # 审核按钮
        ttk.Button(btn_frame, text="审核通过", style='Rounded.TButton',
                   command=approve).pack(side='left', padx=20)
        ttk.Button(btn_frame, text="审核不通过", style='Rounded.TButton',
                   command=reject).pack(side='left', padx=20)

    """显示相似度阈值设定依据和结果示例"""

    def show_similarity_threshold_demo(self):
        demo_win = tk.Toplevel(self.win)
        demo_win.title("语义相似度阈值设定依据与示例")
        demo_win.geometry("1200x800")
        configure_styles()

        # 创建主框架
        main_frame = ttk.Frame(demo_win, padding=20)
        main_frame.pack(expand=True, fill='both')

        # 标题
        ttk.Label(main_frame, text="语义相似度阈值设定依据与结果示例", 
                  style='Header.TLabel').pack(pady=(0, 20))

        # 创建选项卡控件
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill='both', expand=True)

        # 第一个选项卡：阈值设定依据
        threshold_frame = ttk.Frame(notebook, padding=20)
        notebook.add(threshold_frame, text="阈值设定依据")

        # 阈值设定说明
        threshold_text = """当前系统使用的语义相似度阈值：0.6

设定依据：
1. 字符级相似度权重：70%
   - 计算两个问题中共同字符的比例
   - 适用于处理同义词、近义词和表达变体

2. 词汇级相似度权重：30%
   - 计算两个问题中共同词汇的比例
   - 适用于处理词序变化和语法差异

3. 阈值0.6的合理性：
   - 低于0.6：可能匹配到不相关的问题，降低答案准确性
   - 等于0.6：平衡了召回率和精确率
   - 高于0.6：可能错过相关的问题，降低系统覆盖率

4. 实际应用效果：
   - 阈值0.6能够有效识别语义相近的问题
   - 避免误匹配，提高用户体验
   - 在知识库覆盖范围内提供快速响应"""

        ttk.Label(threshold_frame, text=threshold_text, 
                  wraplength=1000, justify='left', font=('微软雅黑', 11)).pack(anchor='w')

        # 第二个选项卡：相似度计算示例
        example_frame = ttk.Frame(notebook, padding=20)
        notebook.add(example_frame, text="相似度计算示例")

        # 示例数据（动态计算相似度与结论）
        pairs = [
            ("如何重置密码？", "怎么重置密码"),
            ("忘记密码怎么办", "如何重置密码？"),
            ("密码重置步骤", "如何重置密码？"),
            ("系统登录问题", "如何重置密码？"),
            ("网络连接失败", "如何重置密码？"),
            ("软件安装错误", "如何重置密码？")
        ]
        demo_threshold = 0.6

        # 创建示例表格
        columns = ('question1', 'question2', 'similarity', 'result')
        tree = ttk.Treeview(example_frame, columns=columns, show='headings', height=8)

        tree.heading('question1', text='问题1')
        tree.heading('question2', text='问题2')
        tree.heading('similarity', text='相似度')
        tree.heading('result', text='匹配结果')

        tree.column('question1', width=200, anchor='w')
        tree.column('question2', width=200, anchor='w')
        tree.column('similarity', width=100, anchor='center')
        tree.column('result', width=200, anchor='w')

        for q1, q2 in pairs:
            sim = self.calculate_similarity(q1, q2)
            result = "高相似度 - 知识库匹配" if sim >= demo_threshold else "低相似度 - AI生成"
            tree.insert('', 'end', values=(q1, q2, f"{sim:.3f}", result))

        tree.pack(fill='both', expand=True, pady=(10, 0))

        # 第三个选项卡：阈值调整测试
        test_frame = ttk.Frame(notebook, padding=20)
        notebook.add(test_frame, text="阈值调整测试")

        # 测试说明
        test_text = """您可以在这里测试不同阈值下的匹配效果：

1. 输入测试问题
2. 选择不同的相似度阈值
3. 查看匹配结果和相似度分数
4. 理解阈值对匹配结果的影响"""

        ttk.Label(test_frame, text=test_text, 
                  wraplength=1000, justify='left', font=('微软雅黑', 11)).pack(anchor='w', pady=(0, 20))

        # 测试输入区域
        test_input_frame = ttk.Frame(test_frame)
        test_input_frame.pack(fill='x', pady=(0, 20))

        ttk.Label(test_input_frame, text="测试问题：").pack(side='left')
        test_question = ttk.Entry(test_input_frame, style='Custom.TEntry', width=50)
        test_question.pack(side='left', padx=(10, 20))

        ttk.Label(test_input_frame, text="阈值：").pack(side='left')
        threshold_var = tk.DoubleVar(value=0.6)
        threshold_scale = ttk.Scale(test_input_frame, from_=0.1, to=1.0, 
                                   variable=threshold_var, orient='horizontal', length=200)
        threshold_scale.pack(side='left', padx=(10, 10))
        threshold_label = ttk.Label(test_input_frame, text="0.6")
        threshold_label.pack(side='left')

        def update_threshold_label(*args):
            threshold_label.config(text=f"{threshold_var.get():.1f}")

        threshold_var.trace('w', update_threshold_label)

        # 测试按钮
        ttk.Button(test_frame, text="开始测试", style='Rounded.TButton',
                   command=lambda: self.run_threshold_test(test_question.get(), 
                                                        threshold_var.get(), 
                                                        test_result_text)).pack(pady=(0, 20))

        # 测试结果显示
        ttk.Label(test_frame, text="测试结果：", font=('微软雅黑', 12, 'bold')).pack(anchor='w')
        test_result_text = tk.Text(test_frame, height=15, width=100)
        test_result_text.pack(fill='both', expand=True)

    """运行阈值测试"""

    def run_threshold_test(self, test_question, threshold, result_text):
        if not test_question.strip():
            messagebox.showwarning("警告", "请输入测试问题！")
            return

        # 清空结果显示
        result_text.delete("1.0", tk.END)
        result_text.insert("1.0", f"测试问题：{test_question}\n")
        result_text.insert(tk.END, f"设定阈值：{threshold:.1f}\n")
        result_text.insert(tk.END, "="*80 + "\n\n")

        # 获取知识库数据
        conn = sqlite3.connect('so_list.db')
        c = conn.cursor()
        c.execute("SELECT question, answer FROM qa_pairs")
        qa_list = c.fetchall()
        conn.close()

        if not qa_list:
            result_text.insert(tk.END, "知识库中没有问答对，无法进行测试。\n")
            return

        # 计算相似度并排序
        similarities = []
        for q, a in qa_list:
            sim = self.calculate_similarity(test_question, q)
            similarities.append((q, a, sim))

        # 按相似度降序排序
        similarities.sort(key=lambda x: x[2], reverse=True)

        # 显示结果
        result_text.insert(tk.END, "知识库匹配结果（按相似度降序）：\n\n")
        
        matched_count = 0
        for i, (q, a, sim) in enumerate(similarities[:10], 1):  # 显示前10个结果
            status = "✓ 匹配" if sim >= threshold else "✗ 不匹配"
            color_tag = "matched" if sim >= threshold else "unmatched"
            
            result_text.insert(tk.END, f"{i}. 相似度：{sim:.3f} {status}\n")
            result_text.insert(tk.END, f"   问题：{q}\n")
            result_text.insert(tk.END, f"   答案：{a[:100]}{'...' if len(a) > 100 else ''}\n")
            result_text.insert(tk.END, "-"*60 + "\n\n")
            
            if sim >= threshold:
                matched_count += 1

        # 统计信息
        result_text.insert(tk.END, f"\n统计信息：\n")
        result_text.insert(tk.END, f"总问题数：{len(similarities)}\n")
        result_text.insert(tk.END, f"匹配问题数：{matched_count}\n")
        result_text.insert(tk.END, f"匹配率：{matched_count/len(similarities)*100:.1f}%\n")
        
        if matched_count > 0:
            result_text.insert(tk.END, f"\n结论：在阈值{threshold:.1f}下，系统将使用知识库答案。\n")
        else:
            result_text.insert(tk.END, f"\n结论：在阈值{threshold:.1f}下，系统将调用AI模型生成答案。\n")

        # 配置文本标签颜色
        result_text.tag_configure("matched", foreground="green")
        result_text.tag_configure("unmatched", foreground="red")


# ------------------ 程序入口 ------------------
if __name__ == "__main__":
    create_tables()  # 初始化数据库（首次运行会自动建表）
    LoginWindow().win.mainloop()
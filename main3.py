import sqlite3
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import jieba
from elasticsearch import Elasticsearch
from transformers import AutoModel, AutoTokenizer
import faiss
import numpy as np
import torch
import os

# DeepSeek API 配置
DEEPSEEK_API_KEY = "d4b21792-4caa-4b2a-92f6-987ef19ab902"
DEEPSEEK_API_URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"

def call_deepseek_api(prompt, conversation_history=None):
    """调用 DeepSeek API"""
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # 构建消息历史
    messages = [
        {"role": "system", "content": "你是一个专业的客服助手，请用中文回答用户问题。请记住之前的对话内容，保持回答的连贯性。"}
    ]
    
    # 添加历史对话
    if conversation_history:
        for hist in conversation_history:
            messages.append({"role": "user", "content": hist['question']})
            messages.append({"role": "assistant", "content": hist['answer']})
    
    # 添加当前问题
    messages.append({"role": "user", "content": prompt})
    
    data = {
        "model": "deepseek-v3-250324",
        "messages": messages
    }
    
    try:
        response = requests.post(DEEPSEEK_API_URL, headers=headers, json=data)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"调用 API 时出错: {str(e)}")
        return f"抱歉，获取答案时出现错误: {str(e)}"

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


class RetrievalSystem:
    def __init__(self):
        self.es = None
        self.faiss_index = None
        self.qa_pairs = {}
        
        # 首先初始化 BERT 模型，这是最基础的
        try:
            print("正在初始化BERT模型...")
            self.bert_model_name = "bert-base-chinese"
            self.tokenizer = AutoTokenizer.from_pretrained(self.bert_model_name)
            self.model = AutoModel.from_pretrained(self.bert_model_name)
            print("BERT模型初始化成功")
        except Exception as e:
            print(f"BERT模型初始化失败: {str(e)}")
            raise e

        # 初始化 Faiss 索引
        try:
            print("正在初始化Faiss索引...")
            self._init_faiss_index()
            print("Faiss索引初始化成功")
        except Exception as e:
            print(f"Faiss索引初始化失败: {str(e)}")
            raise e

        # 最后尝试初始化 Elasticsearch
        try:
            print("正在初始化Elasticsearch...")
            # 使用简单的配置
            self.es = Elasticsearch(
                hosts=['http://localhost:9200'],
                verify_certs=False,
                timeout=30
            )
            
            # 检查 Elasticsearch 是否正在运行
            if not self.es.ping():
                print("Elasticsearch服务未启动，请确保服务已经启动")
                raise Exception("Elasticsearch服务未响应")
            else:
                print("Elasticsearch服务连接成功")
            
            self._init_elasticsearch()
            print("Elasticsearch初始化成功")
        except Exception as e:
            print(f"Elasticsearch初始化失败: {str(e)}")
            print("将仅使用BERT+Faiss进行检索")
            self.es = None

    def _start_elasticsearch(self):
        """尝试启动 Elasticsearch 服务"""
        import platform
        import subprocess
        
        system = platform.system().lower()
        try:
            if system == 'darwin':  # macOS
                # 使用 brew 服务启动
                subprocess.run(['brew', 'services', 'start', 'elasticsearch'], 
                             check=True, capture_output=True)
            elif system == 'linux':
                # 对于 Linux，尝试使用 systemctl
                subprocess.run(['sudo', 'systemctl', 'start', 'elasticsearch'], 
                             check=True, capture_output=True)
            elif system == 'windows':
                # 对于 Windows，尝试启动服务
                subprocess.run(['net', 'start', 'elasticsearch-service-x64'], 
                             check=True, capture_output=True)
            print("Elasticsearch服务启动命令执行成功")
        except subprocess.CalledProcessError as e:
            print(f"启动Elasticsearch服务失败: {str(e)}")
            raise

    def _init_elasticsearch(self):
        """初始化Elasticsearch索引"""
        if not self.es:
            return

        try:
            # 检查索引是否存在
            if not self.es.indices.exists(index='qa_index'):
                # 创建索引时配置中文分词器
                index_settings = {
                    'settings': {
                        'index': {
                            'number_of_shards': 1,
                            'number_of_replicas': 0
                        },
                        'analysis': {
                            'analyzer': {
                                'my_analyzer': {
                                    'type': 'custom',
                                    'tokenizer': 'standard',
                                    'filter': ['lowercase', 'stop'],
                                    'char_filter': ['html_strip']
                                }
                            }
                        }
                    },
                    'mappings': {
                        'properties': {
                            'question': {
                                'type': 'text',
                                'analyzer': 'my_analyzer',
                                'search_analyzer': 'my_analyzer'
                            },
                            'answer': {'type': 'text'},
                            'tag': {'type': 'keyword'}
                        }
                    }
                }

                self.es.indices.create(index='qa_index', body=index_settings)
                print("Elasticsearch索引创建成功")

                # 从数据库加载数据到ES
                conn = sqlite3.connect('so_list.db')
                c = conn.cursor()
                c.execute("SELECT id, question, answer, tag FROM qa_pairs")

                for row in c.fetchall():
                    doc = {
                        'question': row[1],
                        'answer': row[2],
                        'tag': row[3]
                    }
                    try:
                        self.es.index(index='qa_index', id=row[0], body=doc)
                    except Exception as e:
                        print(f"索引文档失败 (ID: {row[0]}): {str(e)}")

                conn.close()
                print("数据导入Elasticsearch完成")
            else:
                print("Elasticsearch索引已存在")

        except Exception as e:
            print(f"初始化Elasticsearch索引时出错: {str(e)}")
            raise

    def _init_faiss_index(self):
        """初始化Faiss语义索引"""
        print("正在加载问答对数据...")
        conn = sqlite3.connect('so_list.db')
        c = conn.cursor()
        c.execute("SELECT id, question, answer FROM qa_pairs")

        questions = []
        self.qa_pairs = {}  # 清空旧数据
        
        rows = c.fetchall()
        print(f"\n当前知识库中的问题:")
        for row in rows:
            self.qa_pairs[row[0]] = (row[1], row[2])
            questions.append(row[1])
            print(f"ID: {row[0]}, 问题: {row[1]}")

        conn.close()

        if questions:
            print(f"\n找到 {len(questions)} 个问答对，正在生成向量...")
            # 生成BERT嵌入
            self.question_embeddings = self._bert_encode(questions)
            # 构建Faiss索引
            dimension = self.question_embeddings.shape[1]
            # 使用内积索引，因为向量已经归一化，内积等于余弦相似度
            self.faiss_index = faiss.IndexFlatIP(dimension)
            self.faiss_index.add(self.question_embeddings)
            print("Faiss索引构建完成")
        else:
            print("警告：没有找到任何问答对数据")

    def _bert_encode(self, texts):
        """使用BERT模型生成文本嵌入"""
        inputs = self.tokenizer(texts, padding=True, truncation=True,
                              return_tensors="pt", max_length=512)
        with torch.no_grad():
            outputs = self.model(**inputs)
        # 使用[CLS] token的嵌入作为句子表示
        embeddings = outputs.last_hidden_state[:, 0, :].numpy()
        # 对向量进行L2归一化，这样可以直接用点积计算余弦相似度
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        return embeddings / norms

    def elasticsearch_search(self, question, threshold=0.7):  # 提高阈值到0.7
        """Elasticsearch关键词检索"""
        # 使用更严格的查询配置
        query = {
            "query": {
                "bool": {
                    "should": [
                        {
                            "match_phrase": {  # 使用短语匹配作为主要匹配方式
                                "question": {
                                    "query": question,
                                    "slop": 1,  # 减小词语间距，要求更精确的匹配
                                    "boost": 2.0  # 提高短语匹配的权重
                                }
                            }
                        },
                        {
                            "match": {
                                "question": {
                                    "query": question,
                                    "minimum_should_match": "70%",  # 提高最小匹配要求
                                    "operator": "and",  # 使用AND操作符，要求所有词都匹配
                                    "boost": 1.0
                                }
                            }
                        }
                    ],
                    "minimum_should_match": 1
                }
            },
            "_source": ["question", "answer"],
            "size": 3
        }

        try:
            print(f"\nElasticsearch搜索问题: {question}")
            result = self.es.search(index='qa_index', body=query)
            
            if result['hits']['hits']:
                # 打印所有匹配结果的分数和问题
                print("\nElasticsearch匹配结果:")
                for hit in result['hits']['hits']:
                    score = hit['_score']
                    max_score = result['hits']['max_score']
                    normalized_score = score / max_score if max_score else 0
                    
                    # 计算关键词重叠度
                    query_words = set(jieba.cut(question))
                    hit_words = set(jieba.cut(hit['_source']['question']))
                    word_overlap = len(query_words & hit_words) / len(query_words | hit_words)
                    
                    # 综合考虑ES分数和词重叠度
                    combined_score = (normalized_score + word_overlap) / 2
                    
                    print(f"问题: {hit['_source']['question']}")
                    print(f"ES相似度: {normalized_score:.4f}, 词重叠度: {word_overlap:.4f}, 综合分数: {combined_score:.4f}")
                
                # 获取最佳匹配并重新评分
                best_hit = result['hits']['hits'][0]
                score = best_hit['_score']
                max_score = result['hits']['max_score']
                normalized_score = score / max_score if max_score else 0
                
                # 计算最佳匹配的词重叠度
                query_words = set(jieba.cut(question))
                best_words = set(jieba.cut(best_hit['_source']['question']))
                word_overlap = len(query_words & best_words) / len(query_words | best_words)
                
                # 使用综合分数
                combined_score = (normalized_score + word_overlap) / 2
                print(f"\n最佳匹配综合评分: {combined_score:.4f}")

                # 检查核心词是否匹配
                core_words_query = {word for word in query_words if len(word) > 1}  # 过滤掉单字词
                core_words_hit = {word for word in best_words if len(word) > 1}
                core_overlap = len(core_words_query & core_words_hit) / len(core_words_query) if core_words_query else 0
                
                # 只有当综合分数和核心词重叠度都达到阈值时才返回结果
                if combined_score > threshold and core_overlap >= 0.5:  # 要求至少50%的核心词匹配
                    print(f"\n找到可靠匹配! 综合相似度: {combined_score:.4f}, 核心词匹配度: {core_overlap:.4f}")
                    return best_hit
                else:
                    print(f"\n最佳匹配的综合分数 {combined_score:.4f} 或核心词匹配度 {core_overlap:.4f} 不满足要求，尝试其他检索方法")
            else:
                print("Elasticsearch未找到匹配结果")
            return None
        except Exception as e:
            print(f"Elasticsearch检索出错: {str(e)}")
            return None

    def semantic_search(self, question, threshold=0.51):  # 调整阈值到0.51
        """BERT+Faiss语义检索"""
        if not self.faiss_index or self.faiss_index.ntotal == 0:
            print("Faiss索引未初始化或为空")
            return None

        try:
            # 对输入问题进行预处理，保留核心语义
            # 使用结巴分词，但保留原始的词序
            seg_list = jieba.cut(question, cut_all=False)
            processed_question = " ".join(seg_list)
            print(f"\n分词后的问题: {processed_question}")
            
            # 生成问题嵌入并归一化
            question_embedding = self._bert_encode([processed_question])

            # Faiss搜索
            k = 3  # 返回top3结果
            distances, indices = self.faiss_index.search(question_embedding, k)

            print("\nTop 3 匹配结果:")
            best_score = 0
            best_match = None

            for i in range(k):
                idx = indices[0][i]
                if idx < 0:
                    continue

                matched_question = list(self.qa_pairs.values())[idx][0]
                
                # 计算BERT语义相似度
                semantic_similarity = 1 - distances[0][i] / 2
                
                # 计算词重叠度（考虑同义词和近义词）
                query_words = set(jieba.cut(question, cut_all=False))
                matched_words = set(jieba.cut(matched_question, cut_all=False))
                
                # 计算核心词的匹配程度
                core_words_query = {word for word in query_words if len(word) > 1}  # 过滤掉单字词
                core_words_matched = {word for word in matched_words if len(word) > 1}
                
                if core_words_query and core_words_matched:  # 确保有核心词可以比较
                    core_overlap = len(core_words_query & core_words_matched) / len(core_words_query)
                else:
                    core_overlap = 0
                
                # 计算综合分数，给予核心词匹配更高的权重
                combined_score = semantic_similarity * 0.4 + core_overlap * 0.6
                
                print(f"第{i+1}名 - 问题: {matched_question}")
                print(f"语义相似度: {semantic_similarity:.4f}, 核心词匹配度: {core_overlap:.4f}, 综合分数: {combined_score:.4f}")
                
                if combined_score > best_score:
                    best_score = combined_score
                    best_match = (idx, combined_score)

            if best_match and best_score > threshold:
                qa_id = list(self.qa_pairs.keys())[best_match[0]]
                question_text, answer_text = self.qa_pairs[qa_id]
                print(f"\n找到匹配！综合分数: {best_score:.4f}")
                return {
                    'question': question_text,
                    'answer': answer_text,
                    'score': best_score
                }

            print(f"\n最高综合分数 {best_score:.4f} 低于阈值 {threshold}，未找到匹配")
            return None
            
        except Exception as e:
            print(f"BERT+Faiss检索出错: {str(e)}")
            return None

    def _call_api_fallback(self, prompt):
        """当知识库中没有匹配时调用API"""
        try:
            self._update_answer_display("NLP模型深度学习思考中，请耐心等待...")
            # 传递最近的对话历史
            recent_history = self.conversation_history[-2:] if len(self.conversation_history) >= 2 else self.conversation_history
            api_answer = call_deepseek_api(prompt, recent_history)
            
            # 检查这个答案是否已经在知识库中
            conn = sqlite3.connect('so_list.db')
            c = conn.cursor()
            c.execute("SELECT id FROM qa_pairs WHERE question=? OR answer=?", (prompt, api_answer))
            existing = c.fetchone()
            conn.close()

            if existing:
                # 如果答案已经在知识库中，不显示审核按钮
                self._display_and_log_answer(prompt, api_answer, is_api_answer=False)
            else:
                # 如果是新的答案，显示审核按钮
                self._display_and_log_answer(prompt, api_answer, is_api_answer=True)
            
            # 更新对话历史
            self._update_conversation_history(prompt, api_answer)
        except Exception as e:
            error_message = f"获取答案时出错: {str(e)}"
            self._update_answer_display(error_message)
            print(error_message)

    def update_indices(self, question, answer, qa_id):
        """更新Elasticsearch和Faiss索引"""
        try:
            # 首先尝试更新Elasticsearch索引
            if self.es:
                try:
                    doc = {
                        'question': question,
                        'answer': answer,
                        'tag': 'AI生成'
                    }
                    self.es.index(index='qa_index', id=qa_id, body=doc)
                    print("Elasticsearch索引更新成功")
                except Exception as e:
                    print(f"Elasticsearch更新失败，将继续使用Faiss: {str(e)}")
            
            # 更新Faiss索引
            print("正在更新Faiss索引...")
            # 重新加载所有数据并重建索引
            conn = sqlite3.connect('so_list.db')
            c = conn.cursor()
            c.execute("SELECT id, question, answer FROM qa_pairs")
            
            self.qa_pairs = {}
            questions = []
            
            for row in c.fetchall():
                self.qa_pairs[row[0]] = (row[1], row[2])
                questions.append(row[1])
            
            conn.close()

            if questions:
                # 生成新的嵌入
                self.question_embeddings = self._bert_encode(questions)
                # 重建Faiss索引
                dimension = self.question_embeddings.shape[1]
                self.faiss_index = faiss.IndexFlatIP(dimension)
                self.faiss_index.add(self.question_embeddings)
                print("Faiss索引更新成功")
            else:
                print("警告：没有找到任何问答对数据")

        except Exception as e:
            print(f"更新索引时出错: {str(e)}")
            raise e

    def format_answer(self, answer, max_length=100):
        """格式化答案文本，添加换行和长度限制"""
        if len(answer) > max_length:
            # 在适当的位置添加换行符
            formatted_text = ""
            current_length = 0
            words = answer[:max_length].split(' ')
            
            for word in words:
                if current_length + len(word) > 50:  # 每50个字符左右换行
                    formatted_text += '\n'
                    current_length = 0
                formatted_text += word + ' '
                current_length += len(word) + 1
            
            return formatted_text.strip() + "..."
        return answer

    def show_review_dialog(self, question, answer):
        """显示审核对话框"""
        # 清除之前的审核按钮（如果有的话）
        for widget in self.review_btn_frame.winfo_children():
            widget.destroy()

        def approve():
            """审核通过，将问答对添加到知识库"""
            try:
                conn = sqlite3.connect('so_list.db', timeout=20)
                c = conn.cursor()
                
                # 检查问题是否已存在
                c.execute("SELECT id FROM qa_pairs WHERE question=?", (question,))
                existing = c.fetchone()
                
                if existing is None:
                    # 1. 插入新问答对到SQLite
                    c.execute("INSERT INTO qa_pairs (question, answer, tag) VALUES (?, ?, ?)",
                             (question, answer, 'AI生成'))
                    conn.commit()
                    qa_id = c.lastrowid  # 获取新插入记录的ID
                    
                    # 2. 更新Elasticsearch索引
                    if self.es:
                        try:
                            doc = {
                                'question': question,
                                'answer': answer,
                                'tag': 'AI生成'
                            }
                            self.es.index(index='qa_index', id=qa_id, body=doc)
                            print(f"问答对已添加到Elasticsearch索引，ID: {qa_id}")
                        except Exception as e:
                            print(f"更新Elasticsearch索引时出错: {str(e)}")
                    
                    # 3. 更新Faiss索引
                    if self.faiss_index:
                        try:
                            print("正在更新Faiss索引...")
                            # 重新初始化Faiss索引以包含新数据
                            self._init_faiss_index()
                            print("Faiss索引更新成功")
                        except Exception as e:
                            print(f"更新Faiss索引时出错: {str(e)}")
                    
                    messagebox.showinfo("提示", "问答对已添加到知识库！")
                else:
                    messagebox.showinfo("提示", "该问题已存在于知识库中！")
                
                conn.close()
            except Exception as e:
                messagebox.showerror("错误", f"添加到知识库时出错: {str(e)}")
            finally:
                # 隐藏审核按钮
                for widget in self.review_btn_frame.winfo_children():
                    widget.destroy()

        def reject():
            """审核不通过"""
            messagebox.showinfo("提示", "问答对未添加到知识库。")
            
            # 隐藏审核按钮
            for widget in self.review_btn_frame.winfo_children():
                widget.destroy()

        # 显示审核按钮
        ttk.Button(self.review_btn_frame, text="审核通过", style='Rounded.TButton',
                   command=approve).pack(side='left', padx=20)
        ttk.Button(self.review_btn_frame, text="审核不通过", style='Rounded.TButton',
                   command=reject).pack(side='left', padx=20)
        self.review_btn_frame.pack(pady=(10, 15))

# ------------------ 主界面 ------------------
class MainWindow:
    def __init__(self, user_id, username):
        self.user_id = user_id
        self.username = username
        self.win = tk.Tk()
        self._setup_window()
        self._create_widgets()
        
        # 添加对话历史维护
        self.conversation_history = []
        self.max_history_length = 3  # 保留最近3轮对话
        
        try:
            self.retrieval_system = RetrievalSystem()
        except Exception as e:
            print(f"初始化检索系统时出错: {str(e)}")
            self.retrieval_system = None

    def _process_with_context(self, current_question):
        """处理带有上下文的问题"""
        # 如果没有历史记录，直接返回原问题
        if not self.conversation_history:
            return current_question

        # 分析当前问题中的指代词
        reference_words = {"这个", "那个", "它", "他", "她", "这", "那", "其"}
        question_words = set(jieba.cut(current_question))
        
        # 检查是否包含指代词
        has_reference = bool(question_words & reference_words)
        
        if has_reference:
            # 获取最近的对话历史
            recent_history = self.conversation_history[-2:] if len(self.conversation_history) >= 2 else self.conversation_history
            
            # 构建上下文
            context = ""
            for hist in recent_history:
                context += f"问：{hist['question']}\n答：{hist['answer']}\n"
            
            # 使用 DeepSeek API 进行指代消解
            prompt = f"""请根据以下对话历史，理解并重写最新的问题，消除其中的指代词，使其完整表达语义：

对话历史：
{context}

最新问题：{current_question}

请重写这个问题，使其完整且独立（不依赖上下文也能理解）："""
            
            try:
                resolved_question = call_deepseek_api(prompt).strip()
                print(f"原始问题: {current_question}")
                print(f"解析后的问题: {resolved_question}")
                return resolved_question
            except Exception as e:
                print(f"指代消解出错: {str(e)}")
                return current_question
        
        return current_question

    def _update_conversation_history(self, question, answer):
        """更新对话历史"""
        self.conversation_history.append({
            'question': question,
            'answer': answer,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        
        # 保持历史记录在指定长度以内
        if len(self.conversation_history) > self.max_history_length:
            self.conversation_history.pop(0)

    def _display_and_log_answer(self, question, answer, is_api_answer=False):
        """显示答案并记录日志"""
        self._update_answer_display(answer)

        # 记录历史
        try:
            conn = sqlite3.connect('so_list.db', timeout=20)  # 增加超时时间
            c = conn.cursor()
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            c.execute("INSERT INTO history (user_id, question, answer, timestamp) VALUES (?, ?, ?, ?)",
                      (self.user_id, question, answer, timestamp))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"记录历史时出错: {str(e)}")

        # 如果是API生成的答案，显示审核按钮
        if is_api_answer:
            self.show_review_dialog(question, answer)

    def get_answer(self):
        """获取答案并保存记录"""
        user_question = self.question.get().strip()

        if not user_question:
            messagebox.showwarning("输入提示", "请输入有效问题")
            return

        # 更新界面显示"正在处理"
        self._update_answer_display("正在处理问题，请稍候...")

        try:
            # 处理带有上下文的问题
            processed_question = self._process_with_context(user_question)
            
            if self.retrieval_system:
                # 第一步：尝试 Elasticsearch 检索
                if self.retrieval_system.es:
                    print("\n尝试使用Elasticsearch检索...")
                    es_result = self.retrieval_system.elasticsearch_search(processed_question)
                    if es_result:
                        print(f"使用Elasticsearch找到匹配: {es_result['_source']['question']}")
                        answer = es_result['_source']['answer']
                        self._display_and_log_answer(user_question, answer)
                        # 更新对话历史
                        self._update_conversation_history(user_question, answer)
                        return

                # 第二步：如果Elasticsearch没有找到结果，尝试 BERT+Faiss 语义检索
                print("\n使用BERT+Faiss进行语义检索...")
                semantic_result = self.retrieval_system.semantic_search(processed_question)
                if semantic_result:
                    print(f"使用BERT+Faiss找到匹配: {semantic_result['question']}")
                    answer = semantic_result['answer']
                    self._display_and_log_answer(user_question, answer)
                    # 更新对话历史
                    self._update_conversation_history(user_question, answer)
                    return

            # 第三步：如果本地检索都没有合适的答案，调用 DeepSeek API
            print("本地知识库未找到匹配答案，调用API")
            self._call_api_fallback(user_question)  # 直接传递原始问题，历史对话在_call_api_fallback中处理

        except Exception as e:
            error_message = f"检索过程中出错: {str(e)}"
            print(error_message)
            self._update_answer_display(error_message)

    def _update_answer_display(self, message):
        """更新答案显示区域"""
        self.answer.config(state='normal')
        self.answer.delete('1.0', tk.END)
        self.answer.insert('1.0', message)
        self.answer.config(state='disabled')
        self.win.update()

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
        answer_frame = ttk.Frame(main_frame)
        answer_frame.pack(fill='x', pady=25)

        # 创建滚动条
        scrollbar = ttk.Scrollbar(answer_frame)
        scrollbar.pack(side='right', fill='y')

        # 创建文本显示区域
        self.answer = tk.Text(answer_frame,
                            height=10,  # 固定显示10行
                            width=80,
                            font=('微软雅黑', 12),
                            wrap='word',  # 按单词换行
                            yscrollcommand=scrollbar.set)
        self.answer.pack(side='left', fill='both', expand=True)

        # 配置滚动条
        scrollbar.config(command=self.answer.yview)

        # 设置初始文本
        self.answer.insert('1.0', "")
        self.answer.config(state='disabled')  # 设置为只读

        self.review_btn_frame = ttk.Frame(main_frame)
        self.review_btn_frame.pack(pady=(0, 15))

        # 功能按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=15)

        ttk.Button(btn_frame, text="问答记录", style='Rounded.TButton',
                   command=self.show_history).pack(side='left', padx=20)

        # 如果是管理员，添加问答知识库按钮
        if self.username == 'admin':
            ttk.Button(btn_frame, text="问答知识库", style='Rounded.TButton',
                      command=self.show_qa_database).pack(side='left', padx=20)

        ttk.Button(btn_frame, text="退出系统", style='Rounded.TButton',
                   command=self.win.destroy).pack(side='left', padx=20)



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
    def show_qa_database(self)
        qa_win = tk.Toplevel(self.win)
        qa_win.title("问答知识库管理")
        qa_win.geometry("1800x780")
        configure_styles()

        main_frame = ttk.Frame(qa_win, padding=20)
        main_frame.pack(expand=True, fill='both')

        # 配置树状表格的样式
        style = ttk.Style()
        style.configure("Treeview", rowheight=60)  # 增加行高
        style.configure("Treeview.Cell", padding=(5, 5))  # 添加单元格内边距
        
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

        # 查看完整答案按钮
        ttk.Button(btn_frame, text="查看完整答案", style='Rounded.TButton',
                  command=lambda: self.view_full_answer(qa_win, tree)).pack(side='left', padx=5)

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

        # 创建水平和垂直滚动条
        scroll_y = ttk.Scrollbar(table_frame)
        scroll_x = ttk.Scrollbar(table_frame, orient='horizontal')

        # 树状表格
        columns = ('id', 'question', 'answer', 'tag')
        tree = ttk.Treeview(table_frame,
                            columns=columns,
                            show='headings',
                            yscrollcommand=scroll_y.set,
                            xscrollcommand=scroll_x.set,
                            style="Treeview")  # 应用自定义样式

        # 配置列
        tree.heading('id', text='ID', anchor='w')
        tree.heading('question', text='问题', anchor='w')
        tree.heading('answer', text='回答', anchor='w')
        tree.heading('tag', text='标签', anchor='w')
        
        # 设置列宽和对齐方式
        tree.column('id', width=50, anchor='w', stretch=False)
        tree.column('question', width=400, anchor='w', stretch=True)
        tree.column('answer', width=900, anchor='w', stretch=True)
        tree.column('tag', width=100, anchor='w', stretch=False)

        # 启用自动换行显示
        def fixed_map(option):
            return [elm for elm in style.map("Treeview", query_opt=option)
                    if elm[:2] != ("!disabled", "!selected")]
        
        style.map("Treeview",
                 foreground=fixed_map("foreground"),
                 background=fixed_map("background"))

        # 布局
        tree.pack(side='left', fill='both', expand=True)
        scroll_y.pack(side='right', fill='y')
        scroll_x.pack(side='bottom', fill='x')

        # 配置滚动条
        scroll_y.config(command=tree.yview)
        scroll_x.config(command=tree.xview)

        # 初始加载数据
        self.refresh_qa_pairs(tree)

    def refresh_qa_pairs(self, tree):
        """刷新问答对列表"""
        # 清空现有数据
        for item in tree.get_children():
            tree.delete(item)

        # 获取数据
        conn = sqlite3.connect('so_list.db')
        c = conn.cursor()

        # 获取所有数据
        c.execute("SELECT id, question, answer, tag FROM qa_pairs ORDER BY id")

        for row in c.fetchall():
            # 只对答案进行格式化处理
            formatted_row = (
                row[0],
                row[1],
                self.retrieval_system.format_answer(row[2]),  # 格式化答案
                row[3]
            )
            tree.insert('', 'end', values=formatted_row)

        conn.close()

    def search_qa_pairs(self, tree, search_text):
        """搜索问答对"""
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
            # 只对答案进行格式化处理
            formatted_row = (
                row[0],
                row[1],
                self.retrieval_system.format_answer(row[2]),  # 格式化答案
                row[3]
            )
            tree.insert('', 'end', values=formatted_row)

        conn.close()

    def add_qa_pair(self, parent_win, tree):
        """添加新的问答对"""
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

            try:
                # 1. 保存到SQLite数据库
                conn = sqlite3.connect('so_list.db')
                c = conn.cursor()
                c.execute("INSERT INTO qa_pairs (question, answer, tag) VALUES (?, ?, ?)",
                         (question, answer, '知识库添加'))
                qa_id = c.lastrowid  # 获取新插入记录的ID
                conn.commit()
                conn.close()

                # 2. 更新Elasticsearch索引
                if self.retrieval_system and self.retrieval_system.es:
                    try:
                        doc = {
                            'question': question,
                            'answer': answer,
                            'tag': '知识库添加'
                        }
                        self.retrieval_system.es.index(index='qa_index', id=qa_id, body=doc)
                        print(f"问答对已添加到Elasticsearch索引，ID: {qa_id}")
                    except Exception as e:
                        print(f"更新Elasticsearch索引时出错: {str(e)}")

                # 3. 更新Faiss索引
                if self.retrieval_system:
                    try:
                        print("正在更新Faiss索引...")
                        # 重新初始化Faiss索引以包含新数据
                        self.retrieval_system._init_faiss_index()
                        print("Faiss索引更新成功")
                    except Exception as e:
                        print(f"更新Faiss索引时出错: {str(e)}")

                messagebox.showinfo("成功", "问答对添加成功！")
                add_win.destroy()
                self.refresh_qa_pairs(tree)

            except Exception as e:
                messagebox.showerror("错误", f"保存问答对时出错: {str(e)}")

        # 保存按钮
        ttk.Button(form_frame, text="保存", style='Rounded.TButton',
                  command=save_qa).pack(pady=10)

    def delete_qa_pair(self, tree):
        """删除选中的问答对"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要删除的问答对！")
            return

        if messagebox.askyesno("确认", "确定要删除选中的问答对吗？"):
            item = tree.item(selected[0])
            qa_id = item['values'][0]

            try:
                # 1. 从SQLite数据库删除
                conn = sqlite3.connect('so_list.db')
                c = conn.cursor()
                c.execute("DELETE FROM qa_pairs WHERE id=?", (qa_id,))
                conn.commit()
                conn.close()

                # 2. 从Elasticsearch删除
                if self.retrieval_system and self.retrieval_system.es:
                    try:
                        self.retrieval_system.es.delete(index='qa_index', id=qa_id)
                        print(f"从Elasticsearch索引中删除问答对，ID: {qa_id}")
                    except Exception as e:
                        print(f"从Elasticsearch删除时出错: {str(e)}")

                # 3. 更新Faiss索引
                if self.retrieval_system:
                    try:
                        print("正在更新Faiss索引...")
                        # 重新初始化Faiss索引以反映删除的数据
                        self.retrieval_system._init_faiss_index()
                        print("Faiss索引更新成功")
                    except Exception as e:
                        print(f"更新Faiss索引时出错: {str(e)}")

                self.refresh_qa_pairs(tree)
                messagebox.showinfo("成功", "问答对已删除！")

            except Exception as e:
                messagebox.showerror("错误", f"删除问答对时出错: {str(e)}")

    def edit_qa_pair(self, parent_win, tree):
        """编辑选中的问答对"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要编辑的问答对！")
            return

        item = tree.item(selected[0])
        qa_id = item['values'][0]

        edit_win = tk.Toplevel(parent_win)
        edit_win.title("编辑问答对")
        edit_win.geometry("800x600")

        # 创建表单
        form_frame = ttk.Frame(edit_win, padding=20)
        form_frame.pack(expand=True, fill='both')

        # 获取完整的原始数据
        conn = sqlite3.connect('so_list.db')
        c = conn.cursor()
        c.execute("SELECT question, answer FROM qa_pairs WHERE id=?", (qa_id,))
        original_data = c.fetchone()
        conn.close()

        ttk.Label(form_frame, text="问题：").pack(anchor='w')
        question_entry = ttk.Entry(form_frame, style='Custom.TEntry', width=80)
        question_entry.insert(0, original_data[0])
        question_entry.pack(fill='x', pady=(0, 10))

        ttk.Label(form_frame, text="回答：").pack(anchor='w')
        answer_text = tk.Text(form_frame, height=10, width=80, wrap='word')
        answer_text.insert("1.0", original_data[1])
        answer_text.pack(fill='both', expand=True, pady=(0, 10))

        def save_changes():
            question = question_entry.get().strip()
            answer = answer_text.get("1.0", tk.END).strip()

            if not question or not answer:
                messagebox.showwarning("警告", "问题和回答不能为空！")
                return

            try:
                # 1. 更新SQLite数据库
                conn = sqlite3.connect('so_list.db')
                c = conn.cursor()
                c.execute("UPDATE qa_pairs SET question=?, answer=?, tag=? WHERE id=?",
                         (question, answer, '知识库添加', qa_id))
                conn.commit()
                conn.close()

                # 2. 更新Elasticsearch索引
                if self.retrieval_system and self.retrieval_system.es:
                    try:
                        doc = {
                            'question': question,
                            'answer': answer,
                            'tag': '知识库添加'
                        }
                        self.retrieval_system.es.index(index='qa_index', id=qa_id, body=doc)
                        print(f"更新Elasticsearch索引，ID: {qa_id}")
                    except Exception as e:
                        print(f"更新Elasticsearch索引时出错: {str(e)}")

                # 3. 更新Faiss索引
                if self.retrieval_system:
                    try:
                        print("正在更新Faiss索引...")
                        # 重新初始化Faiss索引以包含更新后的数据
                        self.retrieval_system._init_faiss_index()
                        print("Faiss索引更新成功")
                    except Exception as e:
                        print(f"更新Faiss索引时出错: {str(e)}")

                edit_win.destroy()
                self.refresh_qa_pairs(tree)
                messagebox.showinfo("成功", "问答对更新成功！")

            except Exception as e:
                messagebox.showerror("错误", f"更新问答对时出错: {str(e)}")

        # 保存按钮
        ttk.Button(form_frame, text="保存", style='Rounded.TButton',
                  command=save_changes).pack(pady=10)

    def view_full_answer(self, parent_win, tree):
        """查看完整答案内容"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要查看的问答对！")
            return

        # 获取完整的原始数据
        item = tree.item(selected[0])
        qa_id = item['values'][0]

        conn = sqlite3.connect('so_list.db')
        c = conn.cursor()
        c.execute("SELECT question, answer FROM qa_pairs WHERE id=?", (qa_id,))
        original_data = c.fetchone()
        conn.close()

        view_win = tk.Toplevel(parent_win)
        view_win.title("查看完整答案")
        view_win.geometry("800x600")

        main_frame = ttk.Frame(view_win, padding=20)
        main_frame.pack(expand=True, fill='both')

        # 问题显示
        ttk.Label(main_frame, text="问题：", font=('微软雅黑', 12, 'bold')).pack(anchor='w')
        question_text = tk.Text(main_frame, height=3, width=80, wrap='word')
        question_text.insert('1.0', original_data[0])
        question_text.config(state='disabled')
        question_text.pack(fill='x', pady=(0, 10))

        # 答案显示
        ttk.Label(main_frame, text="完整答案：", font=('微软雅黑', 12, 'bold')).pack(anchor='w')
        answer_text = tk.Text(main_frame, height=20, width=80, wrap='word')
        answer_text.insert('1.0', original_data[1])
        answer_text.config(state='disabled')
        answer_text.pack(fill='both', expand=True)

        # 关闭按钮
        ttk.Button(main_frame, text="关闭", style='Rounded.TButton',
                  command=view_win.destroy).pack(pady=10)

    def show_review_dialog(self, question, answer):
        """显示审核对话框"""
        # 清除之前的审核按钮（如果有的话）
        for widget in self.review_btn_frame.winfo_children():
            widget.destroy()

        def approve():
            """审核通过，将问答对添加到知识库"""
            try:
                conn = sqlite3.connect('so_list.db', timeout=20)
                c = conn.cursor()
                
                # 检查问题是否已存在
                c.execute("SELECT id FROM qa_pairs WHERE question=?", (question,))
                existing = c.fetchone()
                
                if existing is None:
                    # 1. 插入新问答对到SQLite
                    c.execute("INSERT INTO qa_pairs (question, answer, tag) VALUES (?, ?, ?)",
                             (question, answer, 'AI生成'))
                    conn.commit()
                    qa_id = c.lastrowid  # 获取新插入记录的ID
                    
                    # 2. 更新Elasticsearch索引
                    if self.retrieval_system and self.retrieval_system.es:
                        try:
                            doc = {
                                'question': question,
                                'answer': answer,
                                'tag': 'AI生成'
                            }
                            self.retrieval_system.es.index(index='qa_index', id=qa_id, body=doc)
                            print(f"问答对已添加到Elasticsearch索引，ID: {qa_id}")
                        except Exception as e:
                            print(f"更新Elasticsearch索引时出错: {str(e)}")
                    
                    # 3. 更新Faiss索引
                    if self.retrieval_system:
                        try:
                            print("正在更新Faiss索引...")
                            # 重新初始化Faiss索引以包含新数据
                            self.retrieval_system._init_faiss_index()
                            print("Faiss索引更新成功")
                        except Exception as e:
                            print(f"更新Faiss索引时出错: {str(e)}")
                    
                    messagebox.showinfo("提示", "问答对已添加到知识库！")
                else:
                    messagebox.showinfo("提示", "该问题已存在于知识库中！")
                
                conn.close()
            except Exception as e:
                messagebox.showerror("错误", f"添加到知识库时出错: {str(e)}")
            finally:
                # 隐藏审核按钮
                for widget in self.review_btn_frame.winfo_children():
                    widget.destroy()

        def reject():
            """审核不通过"""
            messagebox.showinfo("提示", "问答对未添加到知识库。")
            
            # 隐藏审核按钮
            for widget in self.review_btn_frame.winfo_children():
                widget.destroy()

        # 显示审核按钮
        ttk.Button(self.review_btn_frame, text="审核通过", style='Rounded.TButton',
                   command=approve).pack(side='left', padx=20)
        ttk.Button(self.review_btn_frame, text="审核不通过", style='Rounded.TButton',
                   command=reject).pack(side='left', padx=20)
        self.review_btn_frame.pack(pady=(10, 15))

# ------------------ 程序入口 ------------------
if __name__ == "__main__":
    # 测试 BERT+Faiss 功能
    try:
        print("\n=== 测试 BERT+Faiss 检索功能 ===")
        rs = RetrievalSystem()
        test_questions = [
            "淘宝咋退货啊",
            "淘宝怎么退货",
            "怎么在淘宝上退货",
            "原神好玩吗",
            "原神游戏怎么样"
        ]
        
        print("\n正在测试问题匹配...")
        for q in test_questions:
            print(f"\n测试问题: {q}")
            result = rs.semantic_search(q)
            if result:
                print(f"找到匹配! 知识库问题: {result['question']}")
                print(f"答案: {result['answer'][:100]}...")
            else:
                print("未找到匹配")
        print("\n=== 测试完成 ===\n")
    except Exception as e:
        print(f"测试过程中出错: {str(e)}")

    # 启动主程序
    LoginWindow().win.mainloop()
from difflib import SequenceMatcher


def simple_match(question, qa_list):
    """
    使用字符串相似度匹配问题
    :param question: 用户输入的问题
    :param qa_list: 从数据库获取的问答对列表
    :return: 最佳匹配答案
    """
    best_ratio = 0
    best_answer = "抱歉，暂时无法回答这个问题，请尝试其他提问方式"

    for q, a in qa_list:
        ratio = SequenceMatcher(None, question.lower(), q.lower()).ratio()
        if ratio > best_ratio:
            best_ratio = ratio
            best_answer = a if ratio > 0.6 else best_answer  # 相似度阈值设为0.6

    return best_answer
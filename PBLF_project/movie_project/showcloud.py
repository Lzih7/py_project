import jieba
from wordcloud import WordCloud
import json
import matplotlib.pyplot as plt
import os

def plot_comment_wordcloud(id):
    try:
        # 初始化评论字符串
        comment = ""
        
        # 读取书籍JSON文件
        with open("./output/movie.json", "r", encoding="utf-8") as f:
            movie_json = json.load(f)
            
            # 查找对应ID的书籍评论
            for movie in movie_json:
                if movie['movie_id'] == id:
                    for comment_item in movie['comment_list']:
                        comment += comment_item['content']
                    break  # 找到后立即跳出循环
        
        # 检查是否有评论内容
        if not comment:
            print(f"无对应id {id} 或该书籍没有评论")
            return
        
        # 加载停用词
        try:
            with open("stopwords.txt", "r", encoding="utf-8") as f:
                stopwords = set(line.strip() for line in f)
                stopwords.update(['\n', ' ', '\t', '\u3000'])  # 添加常见空白字符
        except FileNotFoundError:
            print("未找到停用词文件，将不使用停用词过滤")
            stopwords = set()
        
        # 分词处理
        word_list = jieba.lcut(comment)
        filtered_words = [word for word in word_list if word not in stopwords and len(word) > 1]
        cut_text = " ".join(filtered_words)
        
        # 创建输出目录（统一使用output目录）
        os.makedirs("public", exist_ok=True)
        
        # 生成词云
        wordcloud = WordCloud(
        stopwords=stopwords,
        font_path='./font/NotoSansCJKsc-Regular.otf', 
        background_color="white",
        width=800,
        height=400,
        max_words=200,
        min_font_size=10,
        max_font_size=100,
        colormap="viridis",
    ).generate(cut_text)
        
        # 显示和保存词云
        plt.figure(figsize=(12, 8))
        plt.imshow(wordcloud, interpolation="bilinear")
        plt.axis("off")
        plt.tight_layout()
        
        # 保存高清图片
        output_path = f"./public/{id}_wordcloud.png"
        plt.savefig(output_path, dpi=300, bbox_inches="tight")
        plt.close()  # 关闭图形，释放内存
        print(f"词云已保存至: {output_path}")
        
    except FileNotFoundError:
        print("未找到电影数据文件")
    except json.JSONDecodeError:
        print("电影数据文件格式错误")
    except Exception as e:
        print(f"生成词云时出错: {str(e)}")

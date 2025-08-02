import csv
import os
import time
from sanic import Sanic, response
from sanic.response import json
import json as ger_json
from showcloud import plot_comment_wordcloud

JSON_DATA_FILE = "./upload/upload.json"

app = Sanic("mySanic")


# 定义路由GET/heLlo, 简单测试用
@app.get("/hello")
async def hello_world(request):
    # 返回文本
    return response.text("Hello, world\n")


# 上传接口
@app.route("/v1/movie/crawled/upload", methods=["POST"])
async def upload(request):
    allow_type = [".json"]
    file = request.files.get("file")
    type = os.path.splitext(file.name)
    print(type)

    # 如果文件没有后缀len(type)就是1,如果哟后缀需要判断是否在允许的类型中
    if len(type) == 1 or type[1] not in allow_type:
        return json({"code": 8, "message": "file's format is error!"})
    os.makedirs("./upload", exist_ok=True)
    path = "./upload"
    file_name = "upload.json"

    dest_json_file = path + "/" + file_name
    with open(dest_json_file, "wb") as f:
        # 写入文件
        f.write(file.body)
        f.close()

        convert_movie_comments(dest_json_file)

    return json({"code": 1, "msg": "upload successfully", "data": None})


def convert_movie_comments(file_name):
    # 打印开始转换文件的信息，显示当前要处理的文件名
    print(f"conver_movie_comments: {file_name}")
    try:
        # 以只读模式打开指定的 JSON 文件，并使用 UTF-8 编码
        with open(file_name, "r", encoding="utf-8") as file:
            body = ger_json.load(file)
    except Exception:
        return -1

    # 准备CSV文件头
    headers = [
        "movie_id",  
        "movie_name",  
        "reviewer",
        "content"
    ]

    # 写入CSV文件
    file_name = "./csv/movies_comments.csv"
    os.makedirs("csv", exist_ok=True)
    with open(file_name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()

        for item in body:
            # 获取书籍信息
            movie_id = item.get("movie_id")
            movie_name = item.get("movie_name")
            comment_list = item.get("comment_list", [])

            # 遍历评论列表
            for comment in comment_list:
                # 创建一个新的字典，将书籍信息和评论信息合并
                row = {
                    "movie_id": movie_id,  # 为每条评论添加冗余的book信息
                    "movie_name": movie_name,  # 为每条评论添加冗余的book信息
                    "reviewer": comment.get("reviewer"),
                    "content": comment.get("content")
                }
                writer.writerow(row)

@app.route("/")
async def index(request):
    # 渲染 HTML 表单页面
    html = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>电影数据分析平台</title>
        <style>
            :root {
                --primary-color: #4285f4;
                --secondary-color: #34a853;
                --accent-color: #ea4335;
                --light-gray: #f5f5f5;
                --dark-gray: #333;
                --border-radius: 8px;
                --box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }
            
            * {
                box-sizing: border-box;
                margin: 0;
                padding: 0;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }
            
            body {
                background-color: #f9f9f9;
                color: var(--dark-gray);
                line-height: 1.6;
                padding: 20px;
            }
        
            .container {
                max-width: 1000px;
                margin: 0 auto;
                padding: 20px;
            }
            
            header {
                text-align: center;
                margin-bottom: 40px;
            }
            
            h1 {
                color: var(--primary-color);
                margin-bottom: 10px;
            }
            
            .card-container {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 30px;
                margin-top: 30px;
            }
        
            .card {
                background: white;
                border-radius: var(--border-radius);
                box-shadow: var(--box-shadow);
                padding: 25px;
                transition: transform 0.3s ease;
            }
            
            .card:hover {
                transform: translateY(-5px);
            }
            
            .card h2 {
                color: var(--secondary-color);
                margin-bottom: 15px;
                padding-bottom: 10px;
                border-bottom: 2px solid var(--light-gray);
            }
            
            .form-group {
                margin-bottom: 20px;
            }
            
            label {
                display: block;
                margin-bottom: 8px;
                font-weight: 600;
            }
            
            input[type="text"] {
                width: 100%;
                padding: 12px;
                border: 1px solid #ddd;
                border-radius: var(--border-radius);
                font-size: 16px;
            }
            
            input[type="submit"] {
                background-color: var(--primary-color);
                color: white;
                border: none;
                padding: 12px 20px;
                border-radius: var(--border-radius);
                cursor: pointer;
                font-size: 16px;
                font-weight: 600;
                transition: background-color 0.3s;
            }
            
            input[type="submit"]:hover {
                background-color: #3367d6;
            }
            
            footer {
                text-align: center;
                margin-top: 50px;
                padding-top: 20px;
                border-top: 1px solid var(--light-gray);
                color: #777;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>电影数据分析平台</h1>
                <p>查询电影信息、生成词云、分析评论情感</p>
            </header>
            
            <div class="card-container">
                <div class="card">
                    <h2>电影信息查询</h2>
                    <form action="/v1/movie/info" method="get">
                        <div class="form-group">
                            <label for="movie_name">输入电影名进行模糊查询：</label>
                            <input type="text" id="movie_name" name="movie_name" required placeholder="例如：肖申克的救赎">
                        </div>
                        <input type="submit" value="查询">
                    </form>
                </div>
                
                <div class="card">
                    <h2>词云显示</h2>
                    <form action="/v1/wordcloud" method="get">
                        <div class="form-group">
                            <label for="movie_id">输入电影ID进行词云查询：</label>
                            <input type="text" id="movie_id" name="movie_id" required placeholder="例如：12345">
                        </div>
                        <input type="submit" value="生成词云">
                    </form>
                </div>
                
                <div class="card">
                    <h2>情感分析</h2>
                    <form action="/v1/comment/emotion" method="get">
                        <div class="form-group">
                            <label>获取书籍评论情感分析：</label>
                            <p class="hint">点击下方按钮展示情感分析数据</p>
                        </div>
                        <input type="submit" value="开始分析">
                    </form>
                </div>
            </div>
            
            <footer>
                <p>© 2023 书籍数据分析平台 | 使用现代Web技术构建</p>
            </footer>
        </div>
    </body>
    </html>
    """
    return response.html(html)


@app.route("/v1/movie/info")
async def get_books_info(request):
    # 获取用户输入的书名
    query_name = request.args.get("movie_name", "")
    # 进行模糊查询
    print(f"movie_name is: {query_name}")

    if os.path.exists(JSON_DATA_FILE):
        with open(JSON_DATA_FILE, "r", encoding="utf-8") as file:
            global page_movies_data
            page_movies_data = ger_json.load(file)

    html = "<table border='0'>"
    for movie in page_movies_data:
        if query_name.lower() in movie.get("movie_name", "").lower():
            movie_name = movie.get("movie_name", "")
            link = f'<a href="/v1/comment/info?movie_name={movie_name}">{movie_name}</a>'
            cloud_link = f'<a href="/v1/wordcloud?movie_id={movie.get("movie_id", "")}">{movie.get("movie_id","")}</a>'
            html += f"<tr><td>{link}</td>"
            html += f"<td>{cloud_link}</td>"
            html += f"<td>{movie.get('导演', '')}</td>"
            html += f"<td>{movie.get('movie_rating', '')}</td></tr>"

    html += "</table>"
    # results.append(movie.get("movie_name", ""))

    return response.html("查询结果：<br>" + html)


@app.route("/v1/comment/info")
async def get_comments_info(request):
    # 获取用户输入的书名
    movie_name = request.args.get("movie_name", "")
    # print(f"movie_name is: {movie_name}")

    html = "<table border='0'>"

    for movie in page_movies_data:
        print(page_movies_data)
        if movie_name.lower() in movie.get("movie_name", "").lower():
            comment_list = movie.get("comment_list", [])
            for comment in comment_list:
                # 处理每个评论
                html += f"<tr><td>{comment.get('reviewer', '')}</td>"
                html += f"<td>{comment.get('content', '')}</td>"

    html += "</table>"

    return response.html("评论查询结果：<br>" + html)

app.static("/static","./public")
@app.route("/v1/comment/emotion")
async def get_emotion_info(request):
    
    return response.html(
        """
            <img src='/static/movies_sentiment_analysis.png' alt='情感分析结果' 
                style='max-width: 100%; height: auto; display: block; margin: 0 auto;'>
            <form action="/v1/comment/emotion/download" method="get">
                <input type="submit" value="下载情感分析结果">
            </form>
        """
    )

@app.route("/v1/comment/emotion/download")
async def download_file(request): 
    return await response.file( 
        "./public/movies_sentiment_analysis.png", 
        filename="movies_sentiment_analysis.png", 
        headers={ 
            "Content-Disposition": "attachment; filename=movies_sentiment_analysis.png"  # 强制下载
        } 
    ) 

@app.route("/v1/wordcloud")
async def get_comment_wordcloud(request):
    # 获取用户输入的书名
    movie_id = request.args.get("movie_id", "")
    print(f"movie_id is: {movie_id}")

    # 调用函数生成词云
    plot_comment_wordcloud(movie_id)

    # 返回生成的词云图片
    return response.html(
        f"""
            <img src='/static/{movie_id}_wordcloud.png' alt='评论词云' 
                style='max-width: 100%; height: auto; display: block; margin: 0 auto;'>
        """
    )
if __name__ == "__main__":
    # 运行服务器
    app.run(host="0.0.0.0", port=8000)


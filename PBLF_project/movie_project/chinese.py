import os
import requests

# 创建字体目录
os.makedirs("./font", exist_ok=True)

# 下载字体
font_url = "https://github.com/googlefonts/noto-cjk/raw/main/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Regular.otf"
response = requests.get(font_url)

# 保存到本地
with open("./font/NotoSansCJKsc-Regular.otf", "wb") as f:
    f.write(response.content)

print("字体下载完成！")
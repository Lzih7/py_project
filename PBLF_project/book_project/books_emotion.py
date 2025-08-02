from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks
import csv
import time
import os
from logger_config import logger

os.makedirs("csv", exist_ok=True)
file_name="csv/comments_emotion.csv"
comments=[]
book_names=[]
book_ids=[]
semantic_cls=pipeline(Tasks.text_classification,'iic/nlp_structbert_sentiment-classification_chinese-tiny')
with open("./csv/books_comments.csv",'r',encoding='utf-8')as file:
    print("开始读取数据")
    mycsv=list(csv.reader(file))
    for i in range(1,len(mycsv)):
        comments.append(mycsv[i][3])
        book_names.append(mycsv[i][1])
        book_ids.append(mycsv[i][0])
result=semantic_cls(input=comments)
fld_name=['book_id','book_name','is_positive','positive_probs','negative_probs']
with open(file_name,'w+',encoding='utf-8')as f_out:
    writer=csv.DictWriter(f_out,fieldnames=fld_name)
    writer.writeheader()
    logger.info(f"数据已保存到 {file_name}")
    i=0
    for info in result:
        sorted_labels_scores=sorted(zip(info['labels'],info['scores']),key=lambda x:x[0]=='正面',reverse=True)
        positive_label,positive_probs=sorted_labels_scores[0]
        negative_label,negative_probs=sorted_labels_scores[1]
        is_positive=1 if positive_probs>negative_probs else 0
        value={'book_id':book_ids[i],'book_name':book_names[i],'is_positive':is_positive,'positive_probs':positive_probs,'negative_probs':negative_probs}
        i+=1
        writer.writerow(value)


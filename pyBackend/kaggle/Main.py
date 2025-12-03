import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer as cv
from nltk.stem.porter import PorterStemmer
from sklearn.metrics.pairwise import cosine_similarity as cos


df = pd.read_csv(r"Data.csv")
print(df['course_name'][0])

vector=cv(max_features=5000,stop_words='english')
vectors=vector.fit_transform(df['tags']).toarray()

similar=cos(vectors)

def recommended(course):
    mindex=df[df['course_name']==course].index[0]
    dist=similar[mindex]
    movie_list=sorted(list(enumerate(dist)),reverse=True,key=lambda x:x[1])[1:6]
    l=[]
    for i in movie_list:
        
        l.append(df.iloc[i[0]].course_name)

    return l

dictionary=df.to_dict()

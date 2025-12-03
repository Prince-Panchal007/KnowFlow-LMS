import Main
import streamlit as st

st.title("Course Recommendation System")
l=[]
for i in Main.dictionary['course_name']:
    l.append(Main.dictionary['course_name'][i])

selected=st.selectbox(
    "Choose Your Favourite Course...",
    l
)
if st.button("Recommend"):
    lis=Main.recommended(selected)  
    st.write("If you liked '"+selected+"' you will also like:")
    x=1
    for i in lis:
        st.write(str(x)+". "+i)
        x+=1
    st.warning('We might not have suggested Courses on our website.', icon="⚠️")
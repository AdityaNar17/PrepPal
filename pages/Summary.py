import streamlit as st
if st.sidebar.button("Home"):
    st.switch_page("App.py")
st.title("Summary Material")
with open(st.session_state.show_material["file"], "r") as f:
    content = f.read()
    st.write(content)
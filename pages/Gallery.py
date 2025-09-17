import streamlit as st

if st.sidebar.button("Home"):
    st.switch_page("App.py")
st.header(st.session_state.gallery_data["type"])
content_dir = st.session_state.gallery_data["content_dir"]
generated_files = []
for file in list((content_dir).glob("*.txt")):
    generated_files.append(file)


row_count = (len(generated_files) + 2) // 3
curr_file_index = 0
for row in range(row_count):
    cols = st.columns(3)
    for col in cols:
        if curr_file_index >= len(generated_files):
            break
        with col:
            st.image("https://images.unsplash.com/photo-1520970014086-2208d157c9e2?w=900&auto=format&fit=crop&q=60&ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8c3VtbWFyeXxlbnwwfHwwfHx8MA%3D%3D", use_container_width=True)
            if st.button(f"{generated_files[curr_file_index].name}"):
                st.session_state.show_material = {"file": generated_files[curr_file_index]}
                st.switch_page(st.session_state.gallery_data["next_page"])
        curr_file_index += 1





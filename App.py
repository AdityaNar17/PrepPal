''' Issues:
1. home button is not working
2. seemingly small file size allowed
3. flashcards get indexed out of range frequently
4. when submitting the quiz the not all answers are entered isn't working properly

requests: to get the website content
trafilatura: parse the html into usable text
or try using beautifulsoup4

'''



#importing packages
import streamlit as st
import pathlib
from pathlib import Path
from openai import OpenAI
import base64

#api key
OPEN_API_KEY=""
OPENAI_CLIENT = OpenAI(api_key=OPEN_API_KEY)

#Generate Summary Function
def Summary(path, files, name):

    summary_prev = ""

    for file in files:
        OPENAI_file = OPENAI_CLIENT.files.create(
        file=open(path/file, "rb"),
        purpose="user_data"
        )
        prompt = ""
        if summary_prev != "":
            prompt = "Here is the summary:" + summary_prev + "\nGiven this summary and the provided file, generate a new summary that adds on the new information. Once complete, check that there is no duplicate information."
        else:
            prompt = "Using the given file, generate a summary for a student to use as a study tool."
        response = OPENAI_CLIENT.responses.create(
    model="gpt-4.1",
    input=[
        {
            "role": "user",
            "content": [{
                    "type": "input_file",
                    "file_id": OPENAI_file.id,
                
                },
                {
                    "type": "input_text",
                    "text": prompt,
                },]
                    
    
           } ],
)
        summary_prev = response.output_text
    summary_file = path/'Summaries'/(name + ".txt")
    with open(summary_file, 'w') as f:
        f.write(summary_prev)
        f.close()

#Generate Flashcards Function
def Flashcards(path, files, name):
    flashcards_prev = ""

    for file in files:
        OPENAI_file = OPENAI_CLIENT.files.create(
        file=open(path/file, "rb"),
        purpose="user_data"
        )
        
        prompt = ""
        if flashcards_prev != "":
            prompt = "Here are the flashcards:" + flashcards_prev + "\nGiven this set of flashcards and the provided file, generate a new set of flashcards that adds on the new information. Once complete, check that there are no duplicate flashcards."
        else:
            prompt = "Using the given file, generate a set of flaschards for a student to use as a study tool."
        response = OPENAI_CLIENT.responses.create(
    model="gpt-4.1",
    input=[
        {
            "role": "user",
            "content": [{
                    "type": "input_file",
                    "file_id": OPENAI_file.id,
                
                },
                {
                    "type": "input_text",
                    "text": """Follow this format for each flashcard and replace the 'Front/Question' with the question and 'Back/Answer' with the Answer:
                    ------------
                    Front/Question
                    ------------
                    Put the real question or the front side here
                    ------------
                    Back/Answer
                    ------------
                    Put the actual answer or back side here""" + prompt + "Only respond with the flaschards and nothing else.",
                },]
                    
    
           } ],
)
        flashcards_prev = response.output_text #TODO: check response.output_text is correct format, if not repeat generation
    
    
    flashcard_file = path/'Flashcards'/(name + ".txt")
    with open(flashcard_file, 'w') as f:
        f.write(flashcards_prev)
        f.close()

#Generate Quizzes Function
def Quizzes(path, files, name):

    quizzes_prev = ""

    for file in files:
        OPENAI_file = OPENAI_CLIENT.files.create(
        file=open(path/file, "rb"),
        purpose="user_data"
        )
        example_qs = """-------------------
        Type: MC
        Question: blah blah
        Options: option 1; option 2; option 3; etc...
        Answer: 2
        -------------------
        Type: MS
        Question: blah blah
        Options: option 1; option 2; option 3; etc...
        Answer: 1, 3
        -------------------
        Type: TF
        Question: blah blah
        Options: True; False
        Answer: False
        -------------------
        Type: Fill
        Question: blah _____ blah
        Answer: blah
        -------------------"""
        prompt = ""
        if quizzes_prev != "":
            prompt = "Here is the quiz:" + quizzes_prev + "\nGiven this quiz and the provided file, generate a new guiz that adds on new questions with the new information. Once complete, check that there are no duplicate questions."
        else:
            prompt = "Using the given file, generate a quiz for a student to use as a study tool."
        response = OPENAI_CLIENT.responses.create(
    model="gpt-4.1",
    input=[
        {
            "role": "user",
            "content": [{
                    "type": "input_file",
                    "file_id": OPENAI_file.id,
                
                },
                {
                    "type": "input_text",
                    "text": f"Generate quiz questions of type multiple choice (MC), multiselect (MS), true/false (TF), and fill in the blank (Fill) in the following format: {example_qs}\n"+prompt+ "Only respond with the quiz questions and nothing else.",
                },]
                    
    
           } ],
)
        quizzes_prev = response.output_text
    
    quizzes_file = path/'Quizzes'/(name + ".txt")
    with open(quizzes_file, 'w') as f:
        f.write(quizzes_prev)
        f.close()

#setting up the storage

#define the home directory
base_dir = Path("./myappstorage")
base_dir.mkdir(exist_ok=True)

folder_names = ["Create New"]

#if "currentsubject" in st.session_state:
#    st.session_state.currentsubject = None

for folder in base_dir.iterdir():
    if folder.is_dir():
        folder_names.append(folder.name)
#creating sidebar

if st.sidebar.button("Home"):
    st.switch_page("App.py")

add_selectbox = st.sidebar.selectbox(
    "Subjects",
    (folder_names)
)

if add_selectbox == "Create New":
    subject_name = st.sidebar.text_input("")
    if st.sidebar.button("Create") and subject_name:
        subject1_dir = base_dir / subject_name
        subject1_dir.mkdir(parents=True, exist_ok=True)
        summary_dir = subject1_dir / "Summaries"
        summary_dir.mkdir(parents=True, exist_ok=True)
        quizzes_dir = subject1_dir / "Quizzes"
        quizzes_dir.mkdir(parents=True, exist_ok=True)
        flashcards_dir = subject1_dir / "Flashcards"
        flashcards_dir.mkdir(parents=True, exist_ok=True)
        st.rerun()
else:
    st.session_state.currentsubject = add_selectbox

#setting up file uploading
if "currentsubject" in st.session_state:
    st.title(st.session_state.currentsubject)

    uploaded_files = st.file_uploader(
        "Choose a file", accept_multiple_files=True, type=["pdf", "txt"], key = st.session_state.currentsubject
    )
    print(st.session_state.currentsubject)
    for uploaded_file in uploaded_files:
        file_path = base_dir / st.session_state.currentsubject / uploaded_file.name
        with open(file_path,"wb") as f:
            f.write(uploaded_file.getbuffer())
    #displaying uploaded file
    #st.write(list((base_dir / st.session_state.currentsubject).glob("*.pdf")))
    existing_files = []
    curr_subject_dir = base_dir / st.session_state.currentsubject
    for file in (list(curr_subject_dir.glob("*.txt")) + list(curr_subject_dir.glob("*.pdf"))):
        st.write(file.name)
        existing_files.append(file.name)
    #file deleter
    while st.button("Delete Files") == True:
        deleted_file = st.selectbox(
        "Files",
        (existing_files))
        if deleted_file is not None:
            deleted_file_path = base_dir / st.session_state.currentsubject / deleted_file
            deleted_file_path.unlink()
            if not deleted_file_path.exists():
                break
    #Generating Study Tools
    st.subheader("Generate Study Tools")
    Tools = ["Summary", "Flashcards", "Quizzes"]
    study_tool = st.selectbox("Tool", Tools)
    file_selector = st.multiselect("File Selector", existing_files + ["All Files"])
    if len(file_selector) == 1 and file_selector[0] == "All Files":
        file_selector = existing_files
        print(file_selector)
    name = st.text_input("Name")
    if name != "Name" or name != "":
        if st.button("Generate"):
            content_status = st.empty()
            content_status.write("Generating Content...")
            if study_tool == "Summary":
                Summary(base_dir / st.session_state.currentsubject, file_selector, name)
            elif study_tool == "Flashcards":
                Flashcards(base_dir / st.session_state.currentsubject, file_selector, name)
            elif study_tool == "Quizzes":
                Quizzes(base_dir / st.session_state.currentsubject, file_selector, name)
            content_status.write("Generation Complete")

    st.subheader("Study Material Gallery")

    content_type_dirs = [curr_subject_dir / "Flashcards", curr_subject_dir / "Quizzes", curr_subject_dir / "Summaries"]
    
    all_generated_files = []

    for content_dir in content_type_dirs:
        for file in list(content_dir.glob("*.txt")):
            all_generated_files.append(file)
    
    cols = st.columns(3)
    with cols[0]:
        st.image("https://images.unsplash.com/photo-1520970014086-2208d157c9e2?w=900&auto=format&fit=crop&q=60&ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8c3VtbWFyeXxlbnwwfHwwfHx8MA%3D%3D", use_container_width=True)
        if st.button("Flashcards"):
            st.session_state.gallery_data = {"type": "Flashcards", "content_dir": curr_subject_dir / "Flashcards", "next_page": "pages/Flashcard.py"}
            st.switch_page("pages/Gallery.py")
    with cols[1]:
        st.image("https://images.unsplash.com/photo-1520970014086-2208d157c9e2?w=900&auto=format&fit=crop&q=60&ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8c3VtbWFyeXxlbnwwfHwwfHx8MA%3D%3D", use_container_width=True)
        if st.button("Quizzes"):
            st.session_state.gallery_data = {"type": "Quizzes", "content_dir": curr_subject_dir / "Quizzes", "next_page": "pages/Quiz.py"}
            st.switch_page("pages/Gallery.py")
    with cols[2]:
        st.image("https://images.unsplash.com/photo-1520970014086-2208d157c9e2?w=900&auto=format&fit=crop&q=60&ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8c3VtbWFyeXxlbnwwfHwwfHx8MA%3D%3D", use_container_width=True)
        if st.button("Summaries"):
            st.session_state.gallery_data = {"type": "Summaries", "content_dir": curr_subject_dir / "Summaries", "next_page": "pages/Summary.py"}
            st.switch_page("pages/Gallery.py")
            
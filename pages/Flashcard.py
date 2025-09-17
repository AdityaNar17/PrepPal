import streamlit as st

def load_flashcards(file_content):
    #[(q1, a1), (q2, a2), ...]
    flashcard_data = []
    entries = file_content.split("\n\n")
    for x in range (len(entries)):
        ques_ans = [x for x in entries[x].split("------------") if x.strip() != ""]
        flashcard_data.append((ques_ans[1], ques_ans[3]))

    return flashcard_data

with open(st.session_state.show_material["file"], "r") as f:
    content = f.read()

flashcards = load_flashcards(content)

# ---------- Session state ----------
if "index" not in st.session_state:
    st.session_state.index = 0
if "flipped" not in st.session_state:
    st.session_state.flipped = False
if "disable_transition" not in st.session_state:
    st.session_state.disable_transition = False

# ---------- Navigation callbacks ----------
def next_card():
    st.session_state.disable_transition = True  # temporarily disable animation
    st.session_state.index = (st.session_state.index + 1) % len(flashcards)
    st.session_state.flipped = False

def prev_card():
    st.session_state.disable_transition = True
    st.session_state.index = (st.session_state.index - 1) % len(flashcards)
    st.session_state.flipped = False

def flip_card():
    st.session_state.flipped = not st.session_state.flipped
    st.session_state.disable_transition = False  # ensure animation enabled for flips

# ---------- Flashcard UI ----------
if st.sidebar.button("Home"):
    st.switch_page("App.py")
st.title("Flashcards 📇")
if flashcards:
    q, a = flashcards[st.session_state.index]

    # HTML + CSS for flip card
    html_card = f"""
    <style>
    .flashcard-container {{
        perspective: 1000px;
        margin: 30px auto;
        width: 600px;
        height: 300px;
    }}
    .flashcard {{
        width: 100%;
        height: 100%;
        text-align: center;
        border-radius: 20px;
        transition: {'none' if st.session_state.disable_transition else 'transform 0.8s'};
        transform-style: preserve-3d;
        box-shadow: 0 8px 20px rgba(0,0,0,0.3);
        cursor: pointer;
    }}
    .flashcard.flipped {{
        transform: rotateY(180deg);
    }}
    .flashcard-front, .flashcard-back {{
        position: absolute;
        width: 100%;
        height: 100%;
        -webkit-backface-visibility: hidden;
        backface-visibility: hidden;
        border-radius: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.6em;
        padding: 20px;
        box-sizing: border-box;
    }}
    .flashcard-front {{
        background-color: #ffffff;
        color: #333333;
    }}
    .flashcard-back {{
        background-color: #90cdf4;
        color: #0c4a6e;
        transform: rotateY(180deg);
    }}
    </style>

    <div class="flashcard-container">
        <div class="flashcard {'flipped' if st.session_state.flipped else ''}" id="flashcard">
            <div class="flashcard-front">{q}</div>
            <div class="flashcard-back">💡 {a}</div>
        </div>
    </div>
    """

    st.html(html_card)

    # Flip button
    st.button("Flip Card 🔄", on_click=flip_card, use_container_width=True)

    # Navigation buttons
    col1, col2 = st.columns(2)
    with col1:
        st.button("⬅️ Previous", on_click=prev_card, use_container_width=True)
    with col2:
        st.button("Next ➡️", on_click=next_card, use_container_width=True)

else:
    st.warning("No flashcards available. Please check your file format.")




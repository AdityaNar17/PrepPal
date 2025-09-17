import streamlit as st

def load_quiz(file_content):

    quiz_data = []
    card_vals = [[y.strip() for y in x.split("\n") if y.strip() != ""] for x in file_content.split("-------------------") if x.strip() != ""]
    for i in range(len(card_vals)):
        quiz_data.append({})
        quiz_data[-1]["type"] = card_vals[i][0][6:]
        quiz_data[-1]["question"] = card_vals[i][1][10:]
        if len(card_vals[i]) == 4:
            quiz_data[-1]["options"] = [x.strip() for x in card_vals[i][2][9:].split(";")]
            quiz_data[-1]["answer"] = [x.strip() for x in card_vals[i][3][8:].split(",")]
        else:
            quiz_data[-1]["answer"] = card_vals[i][2][8:]
    return quiz_data

with open(st.session_state.show_material["file"], "r") as f:
    content = f.read()

questions = load_quiz(content)

st.session_state.responses = {}
if "attempts" not in st.session_state:
    st.session_state.attempts = 0  

if st.sidebar.button("Home"):
    st.switch_page("App.py")
st.title("Quiz! 📝")
for i, question in enumerate(questions):
    st.subheader(f"Q{i+1}: {question['question']}")

    key = f"q{i}"
    if question['type'] == "MC":
        answer = st.radio("Choose one: ", question['options'], key=key)
        correct = question['options'][int(question['answer'][0]) - 1]
    elif question['type'] == "TF":
        answer = st.radio("Choose one: ", question['options'], key=key)
        correct = question['answer'][0]
    elif question['type'] == "MS":
        answer = st.multiselect("Select all that apply: ", question['options'], key=key)
        correct = [question['options'][int(x) - 1] for x in question['answer']]
    elif question['type'] == "Fill":
        answer = st.text_input("Your answer: ", key=key)
        correct = question['answer']
    
    st.session_state.responses[key] = (answer, correct, question['type'])
    

submit = st.button("Submit")
st.write(st.session_state.responses)
if submit == True:
    if st.session_state.attempts == 0 and any([x[0] is not None for i, x in st.session_state.responses.items()]):
        st.error("Are you sure you want to submit with unanswered questions?")
        st.session_state.attempts += 1
        submit = False
    else:
        st.subheader("✅ Results")
        score = 0
        for i, (answer, correct, type) in st.session_state.responses.items():
            if type == "MC":
                is_correct = (answer == correct)
            elif type == "MS":
                is_correct = (set(answer) == set(correct))
            elif type == "Fill" or type == "TF":
                is_correct = answer.strip().lower() == correct.strip().lower()
            else:
                is_correct = False
            if is_correct:
                st.success(f"Question {int(i[1:]) + 1}: Correct ✅")
                score += 1
            else:
                st.error(f"Question {int(i[1:]) + 1}: Wrong ❌ (Correct: {correct})")
        st.write(f"### Your Score: {score}/{len(questions)}")
        
    
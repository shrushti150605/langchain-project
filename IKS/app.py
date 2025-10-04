import streamlit as st
import re, csv, random, io

# ---------- STEP 1: READ NOTES ----------
def read_text(file):
    return file.read().decode("utf-8")

# ---------- STEP 2: EXTRACT FLASHCARDS (Q/A) ----------
def extract_pairs(text):
    lines = text.splitlines()
    pairs = []
    for line in lines:
        # Match "Term: Definition" or "Term - Definition"
        m = re.match(r'^\s*([A-Za-z0-9 \-]+)\s*[:\-]\s*(.+)', line)
        if m:
            term, definition = m.group(1).strip(), m.group(2).strip()
            pairs.append((term, definition))
    return pairs

# ---------- STEP 3: BUILD MCQs ----------
def make_mcqs(pairs, num_options=4):
    mcqs = []
    definitions = [d for _, d in pairs]
    for term, definition in pairs:
        correct = definition
        wrongs = random.sample([d for d in definitions if d != correct],
                               k=min(num_options - 1, len(definitions) - 1))
        options = wrongs + [correct]
        random.shuffle(options)
        mcqs.append({
            "question": f"What is {term}?",
            "options": options,
            "answer": correct
        })
    return mcqs

# ---------- STEP 4: SAVE TO CSV ----------
def save_csv(mcqs):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Question", "Option A", "Option B", "Option C", "Option D", "Correct Answer"])
    for mcq in mcqs:
        row = [mcq["question"]] + mcq["options"]
        while len(row) < 5:
            row.append("")
        row.append(mcq["answer"])
        writer.writerow(row)
    return output.getvalue()

# ---------- STEP 5: QUIZ MODE ----------
def quiz_mode(mcqs):
    st.header("🧠 Quiz Mode")
    score = 0
    total = len(mcqs)
    if "index" not in st.session_state:
        st.session_state.index = 0
        st.session_state.score = 0
        st.session_state.quit = False

    if st.session_state.quit:
        st.warning("🚪 You exited the quiz early.")
        st.write(f"Your score: **{st.session_state.score}/{total}**")
        return

    if st.session_state.index < total:
        mcq = mcqs[st.session_state.index]
        st.subheader(f"Q{st.session_state.index + 1}: {mcq['question']}")
        answer = st.radio("Choose an option:", mcq["options"], index=None)

        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("✅ Submit"):
                if answer:
                    if answer == mcq["answer"]:
                        st.success("Correct!")
                        st.session_state.score += 1
                    else:
                        st.error(f"Wrong! Correct answer: {mcq['answer']}")
                    st.session_state.index += 1
                    st.rerun()
                else:
                    st.warning("Please select an option before submitting.")
        with col2:
            if st.button("🚪 Quit Quiz"):
                st.session_state.quit = True
                st.rerun()
    else:
        st.success("🎉 Quiz Finished!")
        st.write(f"Final Score: **{st.session_state.score}/{total}**")

# ---------- MAIN APP ----------
def main():
    st.title("📘 Offline Exam Quiz Maker (All-in-One)")
    st.write("Upload your `notes.txt` file or paste your notes below. Format each line as `Term: Definition`.")

    uploaded_file = st.file_uploader("Upload notes.txt", type=["txt"])
    manual_input = st.text_area("Or paste your notes here:")

    if uploaded_file or manual_input.strip():
        text = read_text(uploaded_file) if uploaded_file else manual_input
        pairs = extract_pairs(text)

        if not pairs:
            st.error("No valid Q/A pairs found. Make sure lines look like 'Term: Definition'.")
            return

        mcqs = make_mcqs(pairs)
        st.success(f"✅ Generated {len(mcqs)} MCQs!")

        # Save and Download CSV
        csv_data = save_csv(mcqs)
        st.download_button(
            label="💾 Download MCQs as CSV",
            data=csv_data,
            file_name="mcq_quiz.csv",
            mime="text/csv"
        )

        # Quiz Option
        if st.button("🧠 Start Quiz Now"):
            st.session_state.index = 0
            st.session_state.score = 0
            st.session_state.quit = False
            st.session_state.mcqs = mcqs
            st.rerun()

    # If quiz is already started
    if "mcqs" in st.session_state and not st.session_state.quit:
        quiz_mode(st.session_state.mcqs)

def quiz_mode(mcqs):
    st.header("🧠 Quiz Mode")
    total = len(mcqs)

    if "index" not in st.session_state:
        st.session_state.index = 0
        st.session_state.score = 0
        st.session_state.quit = False

    if st.session_state.quit:
        st.warning("🚪 You exited the quiz early.")
        st.write(f"Your score: **{st.session_state.score}/{total}**")
        if st.button("🔁 Take Quiz Again"):
            st.session_state.index = 0
            st.session_state.score = 0
            st.session_state.quit = False
            st.rerun()
        return

    if st.session_state.index < total:
        mcq = mcqs[st.session_state.index]
        st.subheader(f"Q{st.session_state.index + 1}: {mcq['question']}")
        answer = st.radio("Choose an option:", mcq["options"], index=None)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Next ➡️"):
                if answer:
                    if answer == mcq["answer"]:
                        st.session_state.score += 1
                    st.session_state.index += 1
                    st.rerun()
                else:
                    st.warning("Please select an option before continuing.")
        with col2:
            if st.button("🚪 Quit Quiz"):
                st.session_state.quit = True
                st.rerun()

    else:
        st.success("🎉 Quiz Finished!")
        st.write(f"Final Score: **{st.session_state.score}/{total}**")

        if st.button("🔁 Take Quiz Again"):
            st.session_state.index = 0
            st.session_state.score = 0
            st.session_state.quit = False
            st.rerun()

if __name__ == "__main__":
    main()

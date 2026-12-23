from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

# Each question: the text, the choices, and the correct answer
QUESTIONS = [
    {"q": "What does machine learning mostly learn from?",
     "choices": ["Data", "Electricity", "Paint"], "answer": "Data"},
    {"q": "Sorting emails into spam and not spam is called?",
     "choices": ["Clustering", "Classification", "Printing"], "answer": "Classification"},
    {"q": "Predicting the price of a house is called?",
     "choices": ["Regression", "Classification", "Deletion"], "answer": "Regression"},
    {"q": "Grouping similar customers without labels is called?",
     "choices": ["Regression", "Testing", "Clustering"], "answer": "Clustering"},
    {"q": "A model that memorizes the training data but fails on new data is?",
     "choices": ["Overfitting", "Perfect", "Sleeping"], "answer": "Overfitting"},
    {"q": "Which data checks the model after training?",
     "choices": ["Training data", "Test data", "Deleted data"], "answer": "Test data"},
]

PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Machine Learning Quiz</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; min-height: 100vh; display: flex; flex-direction: column;
         align-items: center; justify-content: center; background: #312e81;
         font-family: "Trebuchet MS", sans-serif; padding: 16px; }
  h1 { color: #fff; text-align: center; }
  main { width: min(100%, 520px); background: #fff; border-radius: 14px; padding: 24px; }
  progress { width: 100%; accent-color: #312e81; }
  .choice, #next { display: block; width: 100%; margin-top: 10px; padding: 14px;
         font-size: 1rem; text-align: left; border: 2px solid #c7d2fe;
         border-radius: 8px; background: #fff; cursor: pointer; }
  .choice.right { background: #bbf7d0; border-color: #15803d; }
  .choice.wrong { background: #fecaca; border-color: #b91c1c; }
  #next { text-align: center; background: #312e81; color: #fff; }
  footer { color: #c7d2fe; margin-top: 16px; }
</style>
</head>
<body>
<h1>Machine Learning Quiz</h1>
<main>
  <progress id="bar" value="0"></progress>
  <h2 id="question"></h2>
  <div id="choices"></div>
  <button id="next" hidden></button>
</main>
<footer>Made by M.Shaheryar</footer>
<script>
const questions = {{ questions | tojson }};
const bar = document.getElementById("bar");
const title = document.getElementById("question");
const box = document.getElementById("choices");
const next = document.getElementById("next");
let index = 0, score = 0;

function show() {
  const item = questions[index];
  bar.max = questions.length;
  bar.value = index;
  title.textContent = (index + 1) + ". " + item.q;
  box.innerHTML = "";
  next.hidden = true;
  item.choices.forEach(text => {
    const b = document.createElement("button");
    b.className = "choice";
    b.textContent = text;
    b.onclick = () => check(b, text);
    box.appendChild(b);
  });
}

async function check(button, text) {
  const buttons = [...box.children];
  buttons.forEach(b => b.disabled = true);
  const res = await fetch("/check", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({index: index, choice: text})
  });
  const data = await res.json();
  if (data.correct) score++;
  else button.classList.add("wrong");
  buttons.find(b => b.textContent === data.answer).classList.add("right");
  next.textContent = index < questions.length - 1 ? "Next question" : "See my score";
  next.hidden = false;
}

next.onclick = () => {
  if (index === questions.length) { index = 0; score = 0; show(); return; }
  index++;
  if (index < questions.length) { show(); return; }
  bar.value = index;
  title.textContent = "Your score: " + score + " / " + questions.length;
  box.innerHTML = "";
  next.textContent = "Play again";
};

show();
</script>
</body>
</html>
"""


@app.route("/")
def home():
    # Send the questions without the answers, so players cannot peek
    public = [{"q": x["q"], "choices": x["choices"]} for x in QUESTIONS]
    return render_template_string(PAGE, questions=public)


@app.route("/check", methods=["POST"])
def check():
    data = request.get_json()
    answer = QUESTIONS[data["index"]]["answer"]
    return jsonify(correct=data["choice"] == answer, answer=answer)


if __name__ == "__main__":
    app.run(debug=True)
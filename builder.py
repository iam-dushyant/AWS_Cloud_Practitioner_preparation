import os
import re
import json
import random

# CONFIGURATION
INPUT_DIR = "."  # Folder where your .md files are
OUTPUT_FILE = "aws_exam_random.html"
QUESTIONS_TO_SELECT = 50

def parse_markdown_files():
    all_questions = []
    # Regex to find questions, options, and answers in your specific format
    # Matches: Question text ... A. Opt ... B. Opt ... <details><summary>Answer</summary>D</details>
    q_pattern = re.compile(r"(\d+\..*?)(?=A\.)(.*?)(?=<details>)", re.DOTALL)
    a_pattern = re.compile(r"<details>.*?Answer</summary>\s*([A-E,\s]+)\s*</details>", re.DOTALL)

    for filename in os.listdir(INPUT_DIR):
        if filename.endswith(".md"):
            with open(os.path.join(INPUT_DIR, filename), 'r', encoding='utf-8') as f:
                content = f.read()
                
                # Split by the horizontal rules often used between questions
                raw_chunks = content.split('---')
                
                for chunk in raw_chunks:
                    q_match = q_pattern.search(chunk)
                    a_match = a_pattern.search(chunk)
                    
                    if q_match and a_match:
                        full_text = q_match.group(1).strip()
                        # Clean the leading number (e.g., "1. ")
                        clean_q = re.sub(r"^\d+\.\s*", "", full_text)
                        
                        # Extract Options
                        options_raw = q_match.group(2).strip()
                        options = [opt.strip() for opt in re.split(r"(?=[A-E]\.)", options_raw) if opt.strip()]
                        
                        # Extract Answer (handles "A" or "A, B")
                        ans_str = a_match.group(1).replace(" ", "").split(",")
                        
                        all_questions.append({
                            "q": clean_q,
                            "o": options,
                            "a": ans_str
                        })
    return all_questions

def generate_html(questions):
    # Shuffle and pick 50
    random.shuffle(questions)
    selected = questions[:QUESTIONS_TO_SELECT]
    
    html_template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Dynamic AWS Exam</title>
    <style>
        body {{ font-family: sans-serif; background: #f4f4f9; padding: 20px; display: flex; justify-content: center; }}
        #quiz-container {{ background: white; max-width: 800px; width: 100%; padding: 30px; border-radius: 10px; shadow: 0 4px 10px rgba(0,0,0,0.1); }}
        .stats {{ margin-bottom: 20px; font-weight: bold; color: #232f3e; border-bottom: 2px solid #ff9900; padding-bottom: 5px; }}
        .question {{ font-size: 1.2em; margin-bottom: 15px; }}
        .option-btn {{ display: block; width: 100%; text-align: left; padding: 12px; margin: 8px 0; border: 1px solid #ddd; border-radius: 5px; cursor: pointer; background: white; }}
        .option-btn:hover {{ background: #f9f9f9; }}
        .selected {{ border-color: #ff9900; background: #fffaf0; }}
        .correct {{ background: #d4edda !important; border-color: #28a745 !important; }}
        .incorrect {{ background: #f8d7da !important; border-color: #dc3545 !important; }}
        .hidden {{ display: none; }}
        #result-screen {{ text-align: center; }}
    </style>
</head>
<body>
    <div id="quiz-container">
        <div id="game-ui">
            <div class="stats">Question <span id="q-num">1</span> of {len(selected)} | Score: <span id="score">0</span></div>
            <div id="question-text" class="question"></div>
            <div id="options-container"></div>
            <div style="margin-top: 20px;">
                <button id="check-btn" onclick="checkAnswer()" style="padding: 10px 20px; background: #232f3e; color: white; border: none; cursor: pointer;">Check Answer</button>
                <button id="next-btn" onclick="nextQuestion()" class="hidden" style="padding: 10px 20px; background: #ff9900; color: white; border: none; cursor: pointer;">Next Question</button>
            </div>
        </div>
        <div id="result-screen" class="hidden">
            <h1>Results</h1>
            <h2 id="final-score"></h2>
            <button onclick="location.reload()" style="padding: 10px 20px;">Restart Random Exam</button>
        </div>
    </div>

    <script>
        const quizData = {json.dumps(selected)};
        let currentIdx = 0;
        let score = 0;
        let userChoices = [];

        function loadQuestion() {{
            const data = quizData[currentIdx];
            document.getElementById('q-num').innerText = currentIdx + 1;
            document.getElementById('question-text').innerText = data.q;
            const container = document.getElementById('options-container');
            container.innerHTML = '';
            userChoices = [];
            
            data.o.forEach(opt => {{
                const btn = document.createElement('button');
                btn.className = 'option-btn';
                btn.innerText = opt;
                btn.onclick = () => {{
                    const letter = opt.charAt(0);
                    if(data.a.length === 1) {{
                        Array.from(container.children).forEach(b => b.classList.remove('selected'));
                        userChoices = [letter];
                        btn.classList.add('selected');
                    }} else {{
                        if(userChoices.includes(letter)) {{
                            userChoices = userChoices.filter(l => l !== letter);
                            btn.classList.remove('selected');
                        }} else if(userChoices.length < data.a.length) {{
                            userChoices.push(letter);
                            btn.classList.add('selected');
                        }}
                    }}
                }};
                container.appendChild(btn);
            }});
            document.getElementById('check-btn').classList.remove('hidden');
            document.getElementById('next-btn').classList.add('hidden');
        }}

        function checkAnswer() {{
            const data = quizData[currentIdx];
            if(userChoices.length < data.a.length) return alert("Select " + data.a.length + " options");
            
            const isCorrect = data.a.every(l => userChoices.includes(l));
            if(isCorrect) score++;
            
            document.getElementById('score').innerText = score;
            const btns = document.getElementById('options-container').children;
            Array.from(btns).forEach(btn => {{
                const letter = btn.innerText.charAt(0);
                btn.disabled = true;
                if(data.a.includes(letter)) btn.classList.add('correct');
                else if(userChoices.includes(letter)) btn.classList.add('incorrect');
            }});
            
            document.getElementById('check-btn').classList.add('hidden');
            document.getElementById('next-btn').classList.remove('hidden');
        }}

        function nextQuestion() {{
            currentIdx++;
            if(currentIdx < quizData.length) loadQuestion();
            else {{
                document.getElementById('game-ui').classList.add('hidden');
                document.getElementById('result-screen').classList.remove('hidden');
                const pct = Math.round((score / quizData.length) * 100);
                document.getElementById('final-score').innerText = score + " / " + quizData.length + " (" + pct + "%)";
            }}
        }}

        loadQuestion();
    </script>
</body>
</html>
    """
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(html_template)
    print(f"Success! Created {OUTPUT_FILE} with {len(selected)} random questions.")

if __name__ == "__main__":
    qs = parse_markdown_files()
    if qs:
        generate_html(qs)
    else:
        print("No questions found. Check your .md file formatting.")

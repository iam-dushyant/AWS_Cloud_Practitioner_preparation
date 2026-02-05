import os
import re
import json
import random

# CONFIGURATION
INPUT_DIR = "." 
OUTPUT_FILE = "aws_exam_random.html"
QUESTIONS_TO_SELECT = 50

def parse_markdown_files():
    all_questions = []
    
    # regex 1: Find the question block and the options
    # Matches from a number like "1. " until it sees "<details"
    q_pattern = re.compile(r"(\d+\..*?)(?=\s*-?\s*A\.)(.*?)(?=<details)", re.DOTALL)
    
    # regex 2: Find the correct answer letter(s)
    # Extracts everything after "Correct answer:" but inside the <details> tags
    a_pattern = re.compile(r"Correct answer:\s*([A-E,\s]+)", re.IGNORECASE)

    for filename in os.listdir(INPUT_DIR):
        if filename.endswith(".md"):
            with open(os.path.join(INPUT_DIR, filename), 'r', encoding='utf-8') as f:
                content = f.read()
                
                # Split chunks based on horizontal rules or question numbers
                raw_chunks = re.split(r'\n(?=\d+\.)', content)
                
                for chunk in raw_chunks:
                    q_match = q_pattern.search(chunk)
                    a_match = a_pattern.search(chunk)
                    
                    if q_match and a_match:
                        # 1. Clean Question Text
                        full_q = q_match.group(1).strip()
                        clean_q = re.sub(r"^\d+\.\s*", "", full_q)
                        
                        # 2. Clean Options
                        options_raw = q_match.group(2).strip()
                        # Split by bullet point A., B., C. etc.
                        options = [opt.strip() for opt in re.split(r"\s*-?\s*(?=[A-E]\.)", options_raw) if opt.strip()]
                        
                        # 3. Clean Answers (e.g., "A, B" becomes ["A", "B"])
                        ans_raw = a_match.group(1).strip()
                        ans_list = [x.strip() for x in ans_raw.replace(" ", "").split(",")]
                        
                        all_questions.append({
                            "q": clean_q,
                            "o": options,
                            "a": ans_list
                        })
    return all_questions

def generate_html(questions):
    if not questions: 
        print("No questions found. Check your .md formatting!")
        return
        
    random.shuffle(questions)
    selected = questions[:min(len(questions), QUESTIONS_TO_SELECT)]
    
    html_template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AWS Practice Exam</title>
    <style>
        body {{ font-family: 'Segoe UI', sans-serif; background-color: #f0f2f5; display: flex; justify-content: center; padding: 20px; }}
        #quiz-container {{ background: white; width: 100%; max-width: 750px; padding: 30px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.1); }}
        .stats-bar {{ display: flex; justify-content: space-between; margin-bottom: 20px; font-size: 0.9em; background: #f8f9fa; padding: 12px; border-radius: 8px; border: 1px solid #eee; }}
        .question {{ font-size: 1.2em; font-weight: 600; margin-bottom: 20px; color: #232f3e; }}
        .option-btn {{ display: block; width: 100%; padding: 15px; margin-bottom: 12px; border: 2px solid #eaeded; border-radius: 8px; background: white; cursor: pointer; text-align: left; transition: 0.2s; font-size: 1em; }}
        .option-btn:hover:not(:disabled) {{ background-color: #f3f3f3; }}
        .option-btn.selected {{ border-color: #ff9900; background-color: #fffaf0; }}
        
        /* Feedback Classes */
        .correct-truth {{ background-color: #e7f4e4 !important; border-color: #2e7d32 !important; color: #1b5e20 !important; font-weight: bold; }}
        .wrong-choice {{ background-color: #fdeaea !important; border-color: #c62828 !important; color: #b71c1c !important; }}
        
        .hidden {{ display: none; }}
        .controls {{ margin-top: 20px; display: flex; justify-content: flex-end; }}
        #check-btn {{ background: #232f3e; color: white; padding: 12px 24px; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; }}
        #next-btn {{ background: #ff9900; color: white; padding: 12px 24px; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; }}
    </style>
</head>
<body>
    <div id="quiz-container">
        <div id="game-ui">
            <div class="stats-bar">
                <span>Question: <b id="current-idx">1</b> / {len(selected)}</span>
                <span>Score: <b id="live-score">0</b></span>
            </div>
            <div id="question-text" class="question"></div>
            <div id="options-container"></div>
            <div class="controls">
                <button id="check-btn" onclick="checkAnswer()">Check Answer</button>
                <button id="next-btn" onclick="nextQuestion()" class="hidden">Next Question</button>
            </div>
        </div>
        <div id="result-screen" class="hidden" style="text-align:center;">
            <h1>Exam Complete</h1>
            <div style="font-size: 2em; margin: 20px 0;" id="final-stats"></div>
            <button onclick="location.reload()" style="padding:15px 30px; background:#232f3e; color:white; border:none; border-radius:6px; cursor:pointer;">Restart New Random Set</button>
        </div>
    </div>

    <script>
        const quizData = {json.dumps(selected)};
        let currentIdx = 0, score = 0, userChoices = [];

        function loadQuestion() {{
            const data = quizData[currentIdx];
            document.getElementById('current-idx').innerText = currentIdx + 1;
            document.getElementById('question-text').innerText = data.q;
            const container = document.getElementById('options-container');
            container.innerHTML = '';
            userChoices = [];
            
            data.o.forEach(opt => {{
                const btn = document.createElement('button');
                btn.className = 'option-btn';
                btn.innerText = opt;
                btn.onclick = () => selectOption(btn, opt.trim().charAt(0));
                container.appendChild(btn);
            }});
            document.getElementById('check-btn').classList.remove('hidden');
            document.getElementById('next-btn').classList.add('hidden');
        }}

        function selectOption(btn, letter) {{
            const data = quizData[currentIdx];
            if(data.a.length === 1) {{
                // Single Choice
                Array.from(btn.parentElement.children).forEach(b => b.classList.remove('selected'));
                userChoices = [letter];
                btn.classList.add('selected');
            }} else {{
                // Multiple Choice
                if(userChoices.includes(letter)) {{
                    userChoices = userChoices.filter(l => l !== letter);
                    btn.classList.remove('selected');
                }} else if(userChoices.length < data.a.length) {{
                    userChoices.push(letter);
                    btn.classList.add('selected');
                }}
            }}
        }}

        function checkAnswer() {{
            const data = quizData[currentIdx];
            if(userChoices.length < data.a.length) {{
                alert("Please select " + data.a.length + " answer(s) first.");
                return;
            }}
            
            // Validate: check if user set matches correct set exactly
            const isCorrect = data.a.length === userChoices.length && 
                              data.a.every(val => userChoices.includes(val));
            
            if(isCorrect) score++;
            document.getElementById('live-score').innerText = score;

            Array.from(document.getElementById('options-container').children).forEach(btn => {{
                const letter = btn.innerText.trim().charAt(0);
                btn.disabled = true;
                btn.classList.remove('selected');

                if(data.a.includes(letter)) {{
                    btn.classList.add('correct-truth'); // Show truth in green
                }} else if(userChoices.includes(letter)) {{
                    btn.classList.add('wrong-choice'); // Show user mistake in red
                }}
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
                const pct = Math.round((score/quizData.length)*100);
                document.getElementById('final-stats').innerText = score + " / " + quizData.length + " (" + pct + "%)";
            }}
        }}
        loadQuestion();
    </script>
</body>
</html>
    """
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(html_template)
    print(f"Success! Exam created with {len(selected)} questions.")

if __name__ == "__main__":
    generate_html(parse_markdown_files())
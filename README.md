# TaskFlow Board

A personal productivity task manager built with Flask.
Search, sort, edit, prioritize, schedule, and persist your tasks locally.

## Features
- Add, edit, and delete tasks
- Priority levels: High, Medium, Low
- Due date scheduling with overdue detection
- Search and sort tasks
- Dark / Light mode toggle with localStorage
- Tasks saved to `todos.json` across restarts
- Stats: Total, Active, Completed, High Priority, Due Today
- Focus List grouped by priority
- Mark All Done, Reset Status, and Delete Everything

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/taskflow-board.git
cd taskflow-board
```

### 2. Create virtual environment
```bash
python -m venv venv

# Activate on Windows:
venv\Scripts\activate

# Activate on Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
python app.py
```

### 5. Open in browser
```text
http://127.0.0.1:5000
```

## Project Structure
```text
taskflow-board/
??? app.py
??? requirements.txt
??? .gitignore
??? README.md
??? static/
?   ??? css/style.css
?   ??? js/main.js
??? templates/
    ??? index.html
```

## Tech Stack
- Python 3.10+
- Flask 3.x
- Jinja2 templating
- Vanilla JavaScript
- JSON file persistence

## License
MIT

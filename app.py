import json
from datetime import date
from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

todos = []
next_id = 1
DATA_FILE = Path("todos.json")

VALID_FILTERS = {"all", "active", "done"}
VALID_PRIORITIES = {"low", "medium", "high"}
VALID_SORTS = {"newest", "oldest", "priority", "status"}


def find_todo(todo_id: int):
    for todo in todos:
        if todo["id"] == todo_id:
            return todo
    return None


def normalize_loaded_todo(todo):
    return {
        "id": int(todo.get("id", 0)),
        "task": str(todo.get("task", "")).strip(),
        "done": bool(todo.get("done", False)),
        "created": str(todo.get("created", date.today().isoformat())),
        "priority": todo.get("priority", "medium")
        if todo.get("priority", "medium") in VALID_PRIORITIES
        else "medium",
        "category": str(todo.get("category", "General")).strip() or "General",
        "due_date": str(todo.get("due_date", "")).strip(),
    }


def save_todos():
    payload = {"next_id": next_id, "todos": todos}
    DATA_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load_todos():
    global todos, next_id

    if not DATA_FILE.exists():
        return

    try:
        payload = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return

    loaded = [normalize_loaded_todo(todo) for todo in payload.get("todos", [])]
    todos = [todo for todo in loaded if todo["id"] > 0 and todo["task"]]
    stored_next_id = payload.get("next_id", 1)
    highest_id = max((todo["id"] for todo in todos), default=0)
    next_id = max(int(stored_next_id), highest_id + 1)


def build_stats():
    total = len(todos)
    done = sum(1 for todo in todos if todo["done"])
    active = total - done
    high_priority = sum(1 for todo in todos if todo["priority"] == "high")
    due_today = sum(1 for todo in todos if todo["due_date"] == date.today().isoformat())
    return {
        "total": total,
        "done": done,
        "active": active,
        "completion_rate": int((done / total) * 100) if total else 0,
        "high_priority": high_priority,
        "due_today": due_today,
    }


def normalized_filter(value: str):
    return value if value in VALID_FILTERS else "all"


def normalized_priority(value: str):
    return value if value in VALID_PRIORITIES else "medium"


def normalized_sort(value: str):
    return value if value in VALID_SORTS else "newest"


def normalized_category(value: str):
    return value.strip() or "General"


def priority_rank(priority: str):
    order = {"high": 0, "medium": 1, "low": 2}
    return order.get(priority, 1)


def sort_key_for_status(todo):
    return (todo["done"], priority_rank(todo["priority"]), -todo["id"])


def build_focus_list():
    incomplete = [todo for todo in todos if not todo["done"]]

    def sort_key(todo):
        return (todo.get("due_date") or "9999-99-99", todo["id"])

    high = sorted(
        [todo for todo in incomplete if todo.get("priority", "").lower() == "high"],
        key=sort_key,
    )
    medium = sorted(
        [todo for todo in incomplete if todo.get("priority", "").lower() == "medium"],
        key=sort_key,
    )
    low = sorted(
        [todo for todo in incomplete if todo.get("priority", "").lower() == "low"],
        key=sort_key,
    )

    return {"high": high, "medium": medium, "low": low, "total": len(incomplete)}


def filtered_todos(current_filter: str, search_query: str, sort_by: str):
    if current_filter == "active":
        results = [todo for todo in todos if not todo["done"]]
    elif current_filter == "done":
        results = [todo for todo in todos if todo["done"]]
    else:
        results = list(todos)

    if search_query:
        search = search_query.lower()
        results = [
            todo
            for todo in results
            if search in todo["task"].lower() or search in todo["category"].lower()
        ]

    if sort_by == "oldest":
        return sorted(results, key=lambda todo: todo["id"])
    if sort_by == "priority":
        return sorted(results, key=lambda todo: (priority_rank(todo["priority"]), todo["id"]))
    if sort_by == "status":
        return sorted(results, key=lambda todo: (todo["done"], priority_rank(todo["priority"]), -todo["id"]))
    return sorted(results, key=lambda todo: todo["id"], reverse=True)


def current_state_from_request():
    current_filter = normalized_filter(request.values.get("filter", "all"))
    search_query = request.values.get("q", "").strip()
    sort_by = normalized_sort(request.values.get("sort", "newest"))
    return current_filter, search_query, sort_by


def redirect_with_state(endpoint: str = "index", **extra):
    current_filter, search_query, sort_by = current_state_from_request()
    params = {"filter": current_filter, "q": search_query, "sort": sort_by}
    params.update(extra)
    return redirect(url_for(endpoint, **params))


@app.route("/", methods=["GET"])
def index():
    current_filter = normalized_filter(request.args.get("filter", "all"))
    search_query = request.args.get("q", "").strip()
    sort_by = normalized_sort(request.args.get("sort", "newest"))
    stats = build_stats()
    return render_template(
        "index.html",
        todos=filtered_todos(current_filter, search_query, sort_by),
        focus_list=build_focus_list(),
        filter=current_filter,
        search_query=search_query,
        sort_by=sort_by,
        stats=stats,
        today=date.today().isoformat(),
    )


@app.route("/add", methods=["POST"])
def add_todo():
    global next_id

    task = request.form.get("task", "").strip()
    priority = normalized_priority(request.form.get("priority", "medium"))
    category = normalized_category(request.form.get("category", "General"))
    due_date = request.form.get("due_date", "").strip()

    if task:
        todos.append(
            {
                "id": next_id,
                "task": task,
                "done": False,
                "created": date.today().isoformat(),
                "priority": priority,
                "category": category,
                "due_date": due_date,
            }
        )
        next_id += 1
        save_todos()

    return redirect_with_state()


@app.route("/toggle/<int:id>", methods=["GET"])
def toggle_todo(id: int):
    todo = find_todo(id)
    if todo is not None:
        todo["done"] = not todo["done"]
        save_todos()

    return redirect_with_state()


@app.route("/delete/<int:id>", methods=["GET"])
def delete_todo(id: int):
    global todos

    todos = [todo for todo in todos if todo["id"] != id]
    save_todos()
    return redirect_with_state()


@app.route("/clear-done", methods=["GET"])
def clear_done():
    global todos

    todos = [todo for todo in todos if not todo["done"]]
    save_todos()
    return redirect_with_state()


@app.route("/edit/<int:id>", methods=["POST"])
def edit_todo(id: int):
    todo = find_todo(id)
    if todo is not None:
        updated_task = request.form.get("task", "").strip()
        if updated_task:
            todo["task"] = updated_task
        todo["priority"] = normalized_priority(request.form.get("priority", todo["priority"]))
        todo["category"] = normalized_category(request.form.get("category", todo["category"]))
        todo["due_date"] = request.form.get("due_date", todo["due_date"]).strip()
        save_todos()

    return redirect_with_state()


@app.route("/bulk/<action>", methods=["POST"])
def bulk_action(action: str):
    global todos

    if action == "complete":
        for todo in todos:
            todo["done"] = True
    elif action == "reset":
        for todo in todos:
            todo["done"] = False
    elif action == "delete-all":
        todos = []
    save_todos()

    return redirect_with_state()

load_todos()


if __name__ == "__main__":
    app.run(debug=True)

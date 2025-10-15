import sqlite3
import tkinter as tk
from tkinter import messagebox, simpledialog
from tkinter import ttk

DB_FILE = "tasks.db"

# --- Database helpers ---
def get_connection():
    conn = sqlite3.connect(DB_FILE)
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    conn.commit()
    conn.close()

def fetch_tasks():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, title, done FROM tasks ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows

def add_task_db(title):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO tasks (title, done) VALUES (?, 0)", (title,))
    conn.commit()
    conn.close()

def update_task_db(task_id, new_title):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE tasks SET title = ? WHERE id = ?", (new_title, task_id))
    conn.commit()
    conn.close()

def delete_task_db(task_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

def mark_done_db(task_id, done=1):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE tasks SET done = ? WHERE id = ?", (done, task_id))
    conn.commit()
    conn.close()

# --- GUI App ---
class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📝 To-Do List (SQLite)")
        self.root.geometry("500x500")
        self.root.resizable(False, False)

        # Frame: Input
        input_frame = tk.Frame(root, pady=10)
        input_frame.pack(fill=tk.X)

        self.task_var = tk.StringVar()
        entry = tk.Entry(input_frame, textvariable=self.task_var, font=("Arial", 14))
        entry.pack(side=tk.LEFT, padx=10, expand=True, fill=tk.X)
        entry.bind("<Return>", lambda e: self.add_task())

        add_btn = tk.Button(input_frame, text="Add Task", width=12, command=self.add_task)
        add_btn.pack(side=tk.LEFT, padx=8)

        # Frame: Buttons
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=6)

        update_btn = tk.Button(btn_frame, text="Update Selected", width=14, command=self.update_task)
        update_btn.grid(row=0, column=0, padx=6)

        delete_btn = tk.Button(btn_frame, text="Delete Selected", width=14, command=self.delete_task)
        delete_btn.grid(row=0, column=1, padx=6)

        mark_btn = tk.Button(btn_frame, text="Toggle Done", width=14, command=self.toggle_done)
        mark_btn.grid(row=0, column=2, padx=6)

        # Frame: Treeview (task list with columns)
        list_frame = tk.Frame(root)
        list_frame.pack(pady=8, padx=10, fill=tk.BOTH, expand=True)

        cols = ("ID", "Task", "Status")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=15)
        self.tree.heading("ID", text="ID")
        self.tree.heading("Task", text="Task")
        self.tree.heading("Status", text="Status")
        self.tree.column("ID", width=40, anchor="center")
        self.tree.column("Task", width=330, anchor="w")
        self.tree.column("Status", width=80, anchor="center")
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Load tasks initially
        self.refresh_tasks()

    def refresh_tasks(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        rows = fetch_tasks()
        for r in rows:
            task_id, title, done = r
            status = "✔️ Done" if done else "Pending"
            display_title = title if not done else title  # Keep text same; status column shows done
            self.tree.insert("", tk.END, values=(task_id, display_title, status))

    def get_selected_task(self):
        sel = self.tree.selection()
        if not sel:
            return None
        vals = self.tree.item(sel[0], "values")
        task_id = int(vals[0])
        return task_id

    def add_task(self):
        title = self.task_var.get().strip()
        if not title:
            messagebox.showwarning("Warning", "Please enter a task.")
            return
        add_task_db(title)
        self.task_var.set("")
        self.refresh_tasks()

    def update_task(self):
        task_id = self.get_selected_task()
        if not task_id:
            messagebox.showwarning("Warning", "Select a task to update.")
            return
        # fetch current title
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT title FROM tasks WHERE id = ?", (task_id,))
        row = cur.fetchone()
        conn.close()
        current_title = row[0] if row else ""
        new_title = simpledialog.askstring("Update Task", "Edit task:", initialvalue=current_title, parent=self.root)
        if new_title and new_title.strip():
            update_task_db(task_id, new_title.strip())
            self.refresh_tasks()

    def delete_task(self):
        task_id = self.get_selected_task()
        if not task_id:
            messagebox.showwarning("Warning", "Select a task to delete.")
            return
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete the selected task?")
        if confirm:
            delete_task_db(task_id)
            self.refresh_tasks()

    def toggle_done(self):
        task_id = self.get_selected_task()
        if not task_id:
            messagebox.showwarning("Warning", "Select a task to toggle status.")
            return
        # get current status
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT done FROM tasks WHERE id = ?", (task_id,))
        row = cur.fetchone()
        conn.close()
        if not row:
            return
        current = row[0]
        new_val = 0 if current == 1 else 1
        mark_done_db(task_id, new_val)
        self.refresh_tasks()

if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()

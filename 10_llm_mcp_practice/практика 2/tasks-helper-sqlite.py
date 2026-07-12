from fastmcp import FastMCP
import sqlite3

mcp = FastMCP("Tasks helper server")

connection = sqlite3.connect('tasks.db')
cursor = connection.cursor()

# Создаем таблицу tasks
cursor.execute('''
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL
)
''')
connection.commit()
connection.close()

@mcp.tool
def get_list_tasks() -> list:
    """Получает список задач"""
    connection = sqlite3.connect('tasks.db')
    cursor = connection.cursor()
    cursor.execute('SELECT id, title FROM tasks')
    rows = cursor.fetchall()
    connection.close()
    return [{'id': row[0], 'title': row[1]} for row in rows]

@mcp.tool
def create_tasks(title: str) -> dict:
    """Создает задачу"""
    connection = sqlite3.connect('tasks.db')
    cursor = connection.cursor()
    cursor.execute('INSERT INTO tasks (title) VALUES (?)', (title,))
    connection.commit()
    task = {'id': cursor.lastrowid, 'title': title}
    connection.close()
    return task

@mcp.tool
def delete_tasks(task_id: int) -> str:
    """Удаляет задачу по id"""
    connection = sqlite3.connect('tasks.db')
    cursor = connection.cursor()
    cursor.execute('SELECT id FROM tasks WHERE id = ?', (task_id,))
    task = cursor.fetchone()

    if task is None:
        connection.close()
        return f"Задача {task_id} не найдена"

    cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    connection.commit()
    connection.close()
    return f"Задача {task_id} удалена"

if __name__ == "__main__":
    mcp.run()

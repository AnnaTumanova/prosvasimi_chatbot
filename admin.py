from flask import Flask
from database import Database

app = Flask(__name__)
db = Database()


@app.route("/")
def index():

    users = db.get_all_profiles()

    html = """
    <h2>Анкети користувачів</h2>

    <table border="1" cellpadding="5">
    <tr>
        <th>ID</th>
        <th>Ім'я</th>
        <th>Контакт</th>
        <th>Інвалідність</th>
         th>Робота</th>
        <th>Тип роботи</th>
        <th>Досвід</th>
        <th>Опис досвіду</th>
        <th>Навички</th>
        <th>Умови</th>
        <th>Пріоритет</th>
        <th>Години</th>
        <th>Дата</th>
    </tr>
    """

    for u in users:

        html += f"""
        <tr>
            <td>{u["id"]}</td>
            <td>{u["name"]}</td>
            <td>{u["contact"]}</td>
            <td>{u["disability"]}</td>
            <td>{u["job"]}</td>
            <td>{u["job_type"]}</td>
            <td>{u["experience"]}</td>
            <td>{u.get("experience_text", "")}</td>
            <td>{u["skills"]}</td>
            <td>{u["conditions"]}</td>
            <td>{u["priority"]}</td>
            <td>{u["hours"]}</td>
            <td>{u["created_at"]}</td>
        </tr>
        """

    html += "</table>"

    return html


if __name__ == "__main__":
    app.run(port=5000, debug=True)
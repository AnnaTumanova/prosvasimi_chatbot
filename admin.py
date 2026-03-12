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
        <th>Ім'я</th>
        <th>Контакт</th>
        <th>Тип роботи</th>
        <th>Досвід</th>
        <th>Навички</th>
    </tr>
    """

    for u in users:

        html += f"""
        <tr>
            <td>{u["name"]}</td>
            <td>{u["contact"]}</td>
            <td>{u["job_type"]}</td>
            <td>{u["experience"]}</td>
            <td>{u["skills"]}</td>
        </tr>
        """

    html += "</table>"

    return html


if __name__ == "__main__":
    app.run(port=5000, debug=True)
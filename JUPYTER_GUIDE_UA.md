# Інструкція з використання Jupyter Notebook

## 1. Встановлення Jupyter Notebook

### Через pip (рекомендовано)
```bash
pip install jupyter
```

### Через Anaconda
Якщо у вас встановлена Anaconda, Jupyter Notebook вже включено.

---

## 2. Запуск Jupyter Notebook

```bash
jupyter notebook
```

Після виконання команди автоматично відкриється браузер з інтерфейсом Jupyter.

---

## 3. Основи роботи з Jupyter Notebook

### Створення нового ноутбука
1. Натисніть **New** → **Python 3** у правому верхньому куті
2. Відкриється новий ноутбук з порожньою коміркою

### Типи комірок
- **Code** — для написання та виконання Python коду
- **Markdown** — для форматованого тексту та документації

### Гарячі клавіші
| Клавіша | Дія |
|---------|-----|
| `Shift + Enter` | Виконати комірку та перейти до наступної |
| `Ctrl + Enter` | Виконати комірку без переходу |
| `Esc + A` | Додати комірку вище |
| `Esc + B` | Додати комірку нижче |
| `Esc + M` | Змінити тип комірки на Markdown |
| `Esc + Y` | Змінити тип комірки на Code |
| `Esc + DD` | Видалити комірку |

---

## 4. Встановлення бібліотеки для читання PDF

### Рекомендована бібліотека: PyMuPDF (fitz)

```bash
pip install pymupdf
```

### Приклад використання

```python
import fitz  # PyMuPDF

# Відкриваємо PDF файл
pdf_document = fitz.open("ваш_файл.pdf")

# Отримуємо текст з усіх сторінок
full_text = ""
for page_num in range(len(pdf_document)):
    page = pdf_document[page_num]
    full_text += page.get_text()

print(full_text)

# Закриваємо документ
pdf_document.close()
```

---

## 5. Альтернативні бібліотеки для PDF

### PyPDF2
```bash
pip install pypdf2
```

```python
from PyPDF2 import PdfReader

reader = PdfReader("ваш_файл.pdf")
text = ""
for page in reader.pages:
    text += page.extract_text()

print(text)
```

### pdfplumber (краще для таблиць)
```bash
pip install pdfplumber
```

```python
import pdfplumber

with pdfplumber.open("ваш_файл.pdf") as pdf:
    for page in pdf.pages:
        print(page.extract_text())
```

---

## 6. Встановлення бібліотек прямо в Jupyter

Ви можете встановлювати бібліотеки безпосередньо в комірці ноутбука:

```python
!pip install pymupdf
```

---

## 7. Збереження та експорт

- **Ctrl + S** — зберегти ноутбук
- **File → Download as → PDF** — експорт у PDF
- **File → Download as → Python (.py)** — експорт як Python скрипт

---

## 8. Зупинка Jupyter

Щоб зупинити сервер Jupyter, натисніть `Ctrl + C` у терміналі, де він запущений.

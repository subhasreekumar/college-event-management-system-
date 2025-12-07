from flask import Flask, render_template, request, redirect, send_file
import sqlite3
from fpdf import FPDF

app = Flask(__name__)

# Create database and table if not exists
def init_db():
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            date TEXT NOT NULL,
            description TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Home Page - List Events
@app.route('/')
def index():
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    c.execute('SELECT * FROM events')
    events = c.fetchall()
    conn.close()
    return render_template('index.html', events=events)

# Add Event
@app.route('/add', methods=['GET', 'POST'])
def add_event():
    if request.method == 'POST':
        name = request.form['name']
        date = request.form['date']
        description = request.form['description']
        conn = sqlite3.connect('events.db')
        c = conn.cursor()
        c.execute('INSERT INTO events (name, date, description) VALUES (?, ?, ?)', (name, date, description))
        conn.commit()
        conn.close()
        return redirect('/')
    return render_template('add_event.html')

# Delete Event
@app.route('/delete/<int:event_id>')
def delete_event(event_id):
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    c.execute('DELETE FROM events WHERE id = ?', (event_id,))
    conn.commit()
    conn.close()
    return redirect('/')

# Generate PDF
@app.route('/generate_pdf')
def generate_pdf():
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    c.execute('SELECT * FROM events')
    events = c.fetchall()
    conn.close()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="College Events List", ln=True, align='C')
    pdf.ln(10)

    for event in events:
        pdf.cell(0, 10, txt=f"Event: {event[1]}", ln=True)
        pdf.cell(0, 10, txt=f"Date: {event[2]}", ln=True)
        pdf.cell(0, 10, txt=f"Description: {event[3]}", ln=True)
        pdf.ln(5)

    pdf_file = "events.pdf"
    pdf.output(pdf_file)
    return send_file(pdf_file, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)

from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)


def init_db():

    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL
        )
    ''')

    conn.commit()
    conn.close()



init_db()



@app.route('/')
def home():

    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()


    cursor.execute("SELECT * FROM expenses")
    expenses = cursor.fetchall()


    cursor.execute("SELECT SUM(amount) FROM expenses")
    total = cursor.fetchone()[0] or 0


    # chart data
    cursor.execute(
        "SELECT category, SUM(amount) FROM expenses GROUP BY category"
    )

    chart_data = cursor.fetchall()


    conn.close()


    return render_template(
        "index.html",
        expenses=expenses,
        total=total,
        chart_data=chart_data
    )




@app.route('/add', methods=['POST'])
def add_expense():

    title = request.form['title']
    amount = request.form['amount']
    category = request.form['category']

    date = datetime.now().strftime("%d-%m-%Y")


    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()


    cursor.execute(
        "INSERT INTO expenses(title,amount,category,date) VALUES(?,?,?,?)",
        (title,amount,category,date)
    )


    conn.commit()
    conn.close()


    return redirect('/')





@app.route('/delete/<int:id>')
def delete_expense(id):

    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()


    cursor.execute(
        "DELETE FROM expenses WHERE id=?",
        (id,)
    )


    conn.commit()
    conn.close()


    return redirect('/')






@app.route('/edit/<int:id>', methods=['GET','POST'])
def edit_expense(id):

    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()


    if request.method=="POST":

        title=request.form['title']
        amount=request.form['amount']
        category=request.form['category']


        cursor.execute(
            "UPDATE expenses SET title=?,amount=?,category=? WHERE id=?",
            (title,amount,category,id)
        )


        conn.commit()
        conn.close()

        return redirect('/')



    cursor.execute(
        "SELECT * FROM expenses WHERE id=?",
        (id,)
    )

    expense=cursor.fetchone()

    conn.close()


    return render_template(
        "edit.html",
        expense=expense
    )






@app.route('/search')
def search():

    query=request.args.get('query')


    conn=sqlite3.connect('expenses.db')
    cursor=conn.cursor()


    cursor.execute(
        "SELECT * FROM expenses WHERE title LIKE ? OR category LIKE ?",
        ('%'+query+'%','%'+query+'%')
    )


    expenses=cursor.fetchall()


    cursor.execute(
        "SELECT SUM(amount) FROM expenses WHERE title LIKE ? OR category LIKE ?",
        ('%'+query+'%','%'+query+'%')
    )


    total=cursor.fetchone()[0] or 0



    cursor.execute(
        "SELECT category,SUM(amount) FROM expenses GROUP BY category"
    )


    chart_data=cursor.fetchall()


    conn.close()


    return render_template(
        "index.html",
        expenses=expenses,
        total=total,
        chart_data=chart_data
    )






if __name__=="__main__":
    app.run(debug=True)
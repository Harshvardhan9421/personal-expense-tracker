# Personal Expense Tracker 💰

A Python-based desktop application designed to manage personal income and expenses, maintain transaction records, calculate financial summaries, and generate PDF reports.

## Application Screenshot

![Personal Expense Tracker Dashboard](screenshots/dashboard.png)

## Features

- **Financial Dashboard:** Displays total income, total expenses, and available balance.
- **Income Management:** Add and manage income transactions.
- **Expense Management:** Record and categorize daily expenses.
- **Transaction History:** View all financial transactions in an interactive table.
- **SQLite Database:** Store transaction records persistently.
- **PDF Report Generation:** Export financial summaries and transaction history as PDF reports.
- **Record Management:** Select and delete individual transactions.
- **Input Validation:** Prevent invalid or non-positive transaction amounts.
- **Expense Highlighting:** Highlight expenses above ₹500.

## Technologies Used

- Python 3
- Tkinter and ttk (GUI)
- SQLite3 (Database)
- FPDF2 (PDF Report Generation)

## Project Structure

```text
Personal-Expense-Tracker/
│
├── expense_tracker.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── screenshots/
    └── dashboard.png
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Harshvardhan9421/personal-expense-tracker.git
```

### 2. Navigate to the project directory

```bash
cd personal-expense-tracker
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the application

```bash
python expense_tracker.py
```

## Database

The application uses SQLite3 to store transaction details locally. The database is created automatically when the application runs.

## Learning Outcomes

Through this project, I gained practical experience in:

- Python application development.
- GUI development using Tkinter.
- Database operations using SQLite3.
- SQL CRUD operations.
- Financial calculations and input validation.
- PDF report generation using FPDF2.

## Future Improvements

- Monthly and yearly financial analytics.
- Interactive charts and graphs.
- Budget planning and expense alerts.
- Transaction search and filtering.

## Author

**Harshvardhan N Rajemahadik**

B.Tech Computer Science and Engineering Student

GitHub: [Harshvardhan9421](https://github.com/Harshvardhan9421)
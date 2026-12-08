# Personal Expense Tracker

A full-stack web application built using Python and Django to help users manage their personal finances by tracking income, expenses, budgets and financial activities.

## Project Overview

The Personal Expense Tracker provides a simple and user-friendly platform to record financial transactions, monitor monthly spending and understand personal financial habits through a dashboard and visual reports.

## Features

- **User Authentication:** User registration, login, logout and password management.
- **Expense Management:** Add, edit, delete and view expenses.
- **Income Management:** Record and manage different sources of income.
- **Budget Management:** Set monthly budgets and monitor spending.
- **Dashboard:** View total income, expenses, savings and available balance.
- **Financial Insights:** Analyse spending patterns and savings.
- **Search and Filtering:** Search, filter and sort financial transactions.
- **Charts and Reports:** Visualize monthly financial activities.
- **Export Reports:** Download transaction records in CSV and PDF formats.
- **User-Specific Data:** Keep each user's financial records separate.

## Technologies Used

- Python
- Django
- SQLite
- HTML5
- CSS3
- JavaScript
- Chart.js
- ReportLab

## Project Structure

```text
Personal_Expense_Tracker/
│
├── expense_tracker/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── expenses/
│   ├── migrations/
│   ├── static/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── admin.py
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/agnaljyomi123/Personal-expense-tracker.git
```

### 2. Open the project folder

```bash
cd Personal-expense-tracker
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the location expected by your Django settings and add:

```env
DJANGO_SECRET_KEY=your_own_secret_key
```

Generate your own secret key. Do not use or publish another person's secret key.

### 7. Apply database migrations

```bash
python manage.py migrate
```

### 8. Run the development server

```bash
python manage.py runserver
```

Open your browser and visit:

http://127.0.0.1:8000/

## Future Improvements

- Deploy the application online.
- Integrate a MySQL database.
- Improve the dashboard UI and responsiveness.
- Add more advanced financial analytics.

## Developer

Developed as a personal full-stack web development project using Python and Django.

**GitHub Repository:**  
https://github.com/agnaljyomi123/Personal-expense-tracker
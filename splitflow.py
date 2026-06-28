import sys        #
import sqlite3    
from datetime import datetime  


from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QComboBox,
    QStackedWidget,
    QFrame,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QDialog,
    QDialogButtonBox,
    QTextEdit,
)
from PyQt5.QtCore  import Qt, QTimer
from PyQt5.QtGui   import QFont, QColor




COL_BG       = "#0f1117"
COL_PANEL    = "#1a1d27"
COL_CARD     = "#22263a"
COL_ACCENT   = "#4f8ef7"
COL_ACCENT2  = "#f7634f"
COL_GREEN    = "#43c88a"
COL_YELLOW   = "#f7c94f"
COL_PURPLE   = "#a78bfa"
COL_TEXT     = "#e8eaf0"
COL_SUBTEXT  = "#7b82a0"
COL_BORDER   = "#2e3250"

FONT_BIG     = 18
FONT_MED     = 13
FONT_SMALL   = 11



def init_database():
    """
    Creates the database file and all tables we need.
    Safe to call every run — only creates if missing.

    Tables:
        groups    — group names
        members   — members linked to a group
        expenses  — every expense record
        reminders — payment reminder messages per group
    """
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS groups (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            group_id INTEGER NOT NULL,
            name     TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            group_id    INTEGER NOT NULL,
            description TEXT NOT NULL,
            amount      REAL NOT NULL,
            paid_by     TEXT NOT NULL,
            date        TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            group_id   INTEGER NOT NULL,
            message    TEXT NOT NULL,
            created_at TEXT NOT NULL,
            is_done    INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()



def db_add_group(name):
    """Inserts a new group. Returns the new group's id."""
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    now    = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute("INSERT INTO groups (name, created_at) VALUES (?, ?)", (name, now))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def db_get_all_groups():
    """Returns list of all groups as (id, name, created_at) tuples."""
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, created_at FROM groups ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def db_delete_group(group_id):
    """Deletes a group AND all its members, expenses, reminders."""
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses  WHERE group_id = ?", (group_id,))
    cursor.execute("DELETE FROM members   WHERE group_id = ?", (group_id,))
    cursor.execute("DELETE FROM reminders WHERE group_id = ?", (group_id,))
    cursor.execute("DELETE FROM groups    WHERE id       = ?", (group_id,))
    conn.commit()
    conn.close()


def db_add_member(group_id, name):
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO members (group_id, name) VALUES (?, ?)", (group_id, name))
    conn.commit()
    conn.close()


def db_get_members(group_id):
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM members WHERE group_id = ? ORDER BY id", (group_id,))
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]


def db_delete_member(group_id, name):
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM members WHERE group_id = ? AND name = ?", (group_id, name))
    conn.commit()
    conn.close()


def db_add_expense(group_id, description, amount, paid_by):
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    now    = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute(
        "INSERT INTO expenses (group_id, description, amount, paid_by, date) VALUES (?,?,?,?,?)",
        (group_id, description, amount, paid_by, now)
    )
    conn.commit()
    conn.close()


def db_get_expenses(group_id):
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, description, amount, paid_by, date FROM expenses WHERE group_id = ? ORDER BY id DESC",
        (group_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def db_delete_expense(expense_id):
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()




def db_add_reminder(group_id, message):
    """Saves a new reminder message for a group."""
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    now    = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute(
        "INSERT INTO reminders (group_id, message, created_at, is_done) VALUES (?,?,?,0)",
        (group_id, message, now)
    )
    conn.commit()
    conn.close()


def db_get_reminders(group_id):
    """Returns all reminders for a group as (id, message, created_at, is_done) tuples."""
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, message, created_at, is_done FROM reminders WHERE group_id = ? ORDER BY id DESC",
        (group_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def db_mark_reminder_done(reminder_id):
    """Marks a reminder as completed (is_done = 1)."""
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE reminders SET is_done = 1 WHERE id = ?", (reminder_id,))
    conn.commit()
    conn.close()


def db_delete_reminder(reminder_id):
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
    conn.commit()
    conn.close()


def db_count_pending_reminders(group_id):
    """Returns how many reminders are still pending (not done) for a group."""
    conn   = sqlite3.connect("splitflow.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM reminders WHERE group_id = ? AND is_done = 0",
        (group_id,)
    )
    count = cursor.fetchone()[0]
    conn.close()
    return count



def calculate_balances(group_id):
    """
    Works out how much each person owes or is owed.

    Logic:
        1. Each expense is split EQUALLY among all members.
        2. The payer gets credit for the full amount.
        3. Net balance = total paid - total share owed.
           Positive = others owe YOU.
           Negative = YOU owe others.

    Returns dict:  { "Ali": 150.0, "Sara": -75.0, ... }
    """
    members  = db_get_members(group_id)
    expenses = db_get_expenses(group_id)

    if not members:
        return {}

    balance = {}
    for member in members:
        balance[member] = 0.0

    total_members = len(members)

    for expense in expenses:
        amount  = expense[2]
        paid_by = expense[3]
        share   = amount / total_members

        for member in members:
            balance[member] -= share

        if paid_by in balance:
            balance[paid_by] += amount

    return balance


def generate_monthly_report(group_id):
    """
    Generates a monthly spending report for a group.

    Steps:
        1. Get all expenses.
        2. Group them by  YYYY-MM  (year-month).
        3. For each month calculate total spent and per-member spending.
        4. Return a list of month-report dictionaries.

    Returns list of dicts:
        [
            {
                "month"      : "2026-05",
                "total"      : 4500.0,
                "expenses"   : [ (desc, amount, paid_by, date), ... ],
                "by_member"  : { "Ali": 1500.0, "Sara": 3000.0 }
            },
            ...
        ]
    """
    expenses = db_get_expenses(group_id)

    if not expenses:
        return []

   
    monthly = {}

    for expense in expenses:
        
        date_str = expense[4]         
        month    = date_str[:7]       

        if month not in monthly:
            monthly[month] = []
        monthly[month].append(expense)

   
    report = []

    for month, month_expenses in monthly.items():
        total = 0.0
        by_member = {}   

        for exp in month_expenses:
            amount  = exp[2]
            paid_by = exp[3]
            total  += amount

            if paid_by in by_member:
                by_member[paid_by] += amount
            else:
                by_member[paid_by]  = amount

        report.append({
            "month"    : month,
            "total"    : total,
            "expenses" : month_expenses,
            "by_member": by_member
        })

    
    report.sort(key=lambda x: x["month"], reverse=True)
    return report




def make_button(text, color=COL_ACCENT, text_color="#ffffff", width=None):
    btn = QPushButton(text)
    btn.setFont(QFont("Segoe UI", FONT_SMALL, QFont.Bold))
    btn.setCursor(Qt.PointingHandCursor)
    btn.setStyleSheet(f"""
        QPushButton {{
            background-color: {color};
            color: {text_color};
            border: none;
            border-radius: 8px;
            padding: 8px 18px;
        }}
        QPushButton:hover {{
            background-color: {color}cc;
        }}
        QPushButton:pressed {{
            background-color: {color}99;
        }}
    """)
    if width:
        btn.setFixedWidth(width)
    return btn


def make_input(placeholder=""):
    inp = QLineEdit()
    inp.setPlaceholderText(placeholder)
    inp.setFont(QFont("Segoe UI", FONT_SMALL))
    inp.setStyleSheet(f"""
        QLineEdit {{
            background-color: {COL_CARD};
            color: {COL_TEXT};
            border: 1.5px solid {COL_BORDER};
            border-radius: 8px;
            padding: 8px 12px;
        }}
        QLineEdit:focus {{
            border: 1.5px solid {COL_ACCENT};
        }}
    """)
    inp.setMinimumHeight(38)
    return inp


def make_label(text, size=FONT_SMALL, color=COL_TEXT, bold=False):
    lbl = QLabel(text)
    weight = QFont.Bold if bold else QFont.Normal
    lbl.setFont(QFont("Segoe UI", size, weight))
    lbl.setStyleSheet(f"color: {color}; background: transparent;")
    return lbl


def make_card(layout):
    frame = QFrame()
    frame.setStyleSheet(f"""
        QFrame {{
            background-color: {COL_PANEL};
            border: 1px solid {COL_BORDER};
            border-radius: 12px;
        }}
    """)
    frame.setLayout(layout)
    return frame




class HomeScreen(QWidget):
    """First screen — shows all groups, create/delete groups."""

    def __init__(self, on_open_group):
        super().__init__()
        self.on_open_group = on_open_group
        self.setStyleSheet(f"background-color: {COL_BG};")
        self._build_ui()
        self.refresh()


    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 30, 30, 30)
        root.setSpacing(20)

        
        title_row = QHBoxLayout()
        icon_lbl  = make_label("💸", 28)
        title_lbl = make_label("SplitFlow", FONT_BIG, COL_TEXT, bold=True)
        sub_lbl   = make_label("Split bills. Stay friends.", FONT_SMALL, COL_SUBTEXT)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_col.addWidget(title_lbl)
        title_col.addWidget(sub_lbl)

        title_row.addWidget(icon_lbl)
        title_row.addSpacing(10)
        title_row.addLayout(title_col)
        title_row.addStretch()
        root.addLayout(title_row)

       
        create_layout = QVBoxLayout()
        create_layout.setContentsMargins(20, 20, 20, 20)
        create_layout.setSpacing(10)
        create_layout.addWidget(make_label("Create a New Group", FONT_MED, COL_TEXT, bold=True))

        row = QHBoxLayout()
        self.group_name_input = make_input("e.g.  Lahore Trip,  Hostel Room 4 ...")
        self.create_btn       = make_button("+ Create Group", COL_ACCENT)
        self.create_btn.clicked.connect(self._create_group)
        row.addWidget(self.group_name_input)
        row.addSpacing(10)
        row.addWidget(self.create_btn)
        create_layout.addLayout(row)
        root.addWidget(make_card(create_layout))

        
        root.addWidget(make_label("Your Groups", FONT_MED, COL_TEXT, bold=True))

        self.group_list = QListWidget()
        self.group_list.setStyleSheet(f"""
            QListWidget {{
                background-color: {COL_PANEL};
                border: 1px solid {COL_BORDER};
                border-radius: 12px;
                padding: 5px;
            }}
            QListWidget::item {{
                background-color: {COL_CARD};
                color: {COL_TEXT};
                border-radius: 8px;
                padding: 12px;
                margin: 4px;
            }}
            QListWidget::item:hover {{
                background-color: {COL_ACCENT}33;
                border: 1px solid {COL_ACCENT};
            }}
            QListWidget::item:selected {{
                background-color: {COL_ACCENT}55;
                border: 1px solid {COL_ACCENT};
            }}
        """)
        self.group_list.setFont(QFont("Segoe UI", FONT_MED))
        self.group_list.setSpacing(2)
        self.group_list.doubleClicked.connect(self._open_selected_group)
        root.addWidget(self.group_list)

        
        btn_row = QHBoxLayout()
        self.open_btn   = make_button("Open Group →", COL_ACCENT)
        self.delete_btn = make_button("Delete Group", COL_ACCENT2)
        self.open_btn.clicked.connect(self._open_selected_group)
        self.delete_btn.clicked.connect(self._delete_group)
        btn_row.addWidget(self.open_btn)
        btn_row.addStretch()
        btn_row.addWidget(self.delete_btn)
        root.addLayout(btn_row)

        root.addWidget(make_label(
            "Tip: Double-click a group to open it",
            FONT_SMALL, COL_SUBTEXT
        ))


    def refresh(self):
        self.group_list.clear()
        groups = db_get_all_groups()

        if not groups:
            item = QListWidgetItem("  No groups yet — create one above!")
            item.setForeground(QColor(COL_SUBTEXT))
            item.setFlags(Qt.NoItemFlags)
            self.group_list.addItem(item)
            return

        for group_id, name, created_at in groups:
           
            pending = db_count_pending_reminders(group_id)
            badge   = f"  🔔 {pending} reminder(s)" if pending > 0 else ""
            text    = f"  📁  {name}    |    Created: {created_at}{badge}"
            item    = QListWidgetItem(text)
            item.setData(Qt.UserRole,     group_id)
            item.setData(Qt.UserRole + 1, name)
            if pending > 0:
                item.setForeground(QColor(COL_YELLOW))
            self.group_list.addItem(item)


    def _create_group(self):
        name = self.group_name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Oops!", "Please enter a group name.")
            return
        db_add_group(name)
        self.group_name_input.clear()
        self.refresh()


    def _get_selected(self):
        item = self.group_list.currentItem()
        if item is None or item.flags() == Qt.NoItemFlags:
            QMessageBox.information(self, "Select a Group", "Please click on a group first.")
            return None, None
        return item.data(Qt.UserRole), item.data(Qt.UserRole + 1)


    def _open_selected_group(self):
        group_id, name = self._get_selected()
        if group_id:
            self.on_open_group(group_id, name)


    def _delete_group(self):
        group_id, name = self._get_selected()
        if not group_id:
            return
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete group \"{name}\"?\nThis removes all members, expenses and reminders.",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            db_delete_group(group_id)
            self.refresh()




class GroupScreen(QWidget):
    """
    Shown when user opens a group.
    Five tabs:
        1. Members   — add / remove people
        2. Expenses  — add / delete expense entries
        3. Balances  — see who owes whom + settlement plan
        4. Reminders — add payment reminders, mark as done
        5. Report    — monthly spending report
    """

    def __init__(self, group_id, group_name, on_back):
        super().__init__()
        self.group_id   = group_id
        self.group_name = group_name
        self.on_back    = on_back
        self.setStyleSheet(f"background-color: {COL_BG};")
        self._build_ui()
        self._refresh_all()


    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 20, 30, 20)
        root.setSpacing(15)

        
        header = QHBoxLayout()
        back_btn = make_button("← Back", COL_CARD, COL_TEXT)
        back_btn.clicked.connect(self.on_back)
        header.addWidget(back_btn)
        header.addSpacing(15)
        header.addWidget(make_label(f"📁  {self.group_name}", FONT_BIG, COL_TEXT, bold=True))
        header.addStretch()
        root.addLayout(header)

        
        tab_row = QHBoxLayout()
        self.tab_btns = []
        tab_labels = [
            "👥  Members",
            "💳  Expenses",
            "⚖️  Balances",
            "🔔  Reminders",
            "📊  Report",
        ]
        for i, label in enumerate(tab_labels):
            btn = make_button(label, COL_ACCENT if i == 0 else COL_CARD,
                              "#ffffff" if i == 0 else COL_TEXT)
            btn.clicked.connect(lambda checked, idx=i: self._switch_tab(idx))
            tab_row.addWidget(btn)
            self.tab_btns.append(btn)
        tab_row.addStretch()
        root.addLayout(tab_row)

        
        self.pages = QStackedWidget()
        self.pages.addWidget(self._build_members_page())   # 0
        self.pages.addWidget(self._build_expenses_page())  # 1
        self.pages.addWidget(self._build_balances_page())  # 2
        self.pages.addWidget(self._build_reminders_page()) # 3
        self.pages.addWidget(self._build_report_page())    # 4
        root.addWidget(self.pages)


    def _switch_tab(self, index):
        self.pages.setCurrentIndex(index)
        for i, btn in enumerate(self.tab_btns):
            if i == index:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {COL_ACCENT};
                        color: #ffffff;
                        border: none;
                        border-radius: 8px;
                        padding: 8px 18px;
                        font-weight: bold;
                    }}
                """)
            else:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {COL_CARD};
                        color: {COL_TEXT};
                        border: none;
                        border-radius: 8px;
                        padding: 8px 18px;
                        font-weight: bold;
                    }}
                    QPushButton:hover {{
                        background-color: {COL_ACCENT}33;
                    }}
                """)
      
        if index == 2:
            self._refresh_balances()
        elif index == 3:
            self._refresh_reminders()
        elif index == 4:
            self._refresh_report()


   
    def _build_members_page(self):
        page   = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(15)

        add_layout = QVBoxLayout()
        add_layout.setContentsMargins(20, 20, 20, 20)
        add_layout.setSpacing(10)
        add_layout.addWidget(make_label("Add a Member", FONT_MED, COL_TEXT, bold=True))

        row = QHBoxLayout()
        self.member_input = make_input("Member name  e.g.  Ali, Sara ...")
        add_btn = make_button("+ Add Member", COL_GREEN, "#0f1117")
        add_btn.clicked.connect(self._add_member)
        row.addWidget(self.member_input)
        row.addSpacing(10)
        row.addWidget(add_btn)
        add_layout.addLayout(row)
        layout.addWidget(make_card(add_layout))

        layout.addWidget(make_label("Members in this Group", FONT_MED, COL_TEXT, bold=True))

        self.member_list = QListWidget()
        self.member_list.setStyleSheet(f"""
            QListWidget {{
                background-color: {COL_PANEL};
                border: 1px solid {COL_BORDER};
                border-radius: 10px;
                padding: 5px;
            }}
            QListWidget::item {{
                background-color: {COL_CARD};
                color: {COL_TEXT};
                border-radius: 6px;
                padding: 10px;
                margin: 3px;
                font-size: 13px;
            }}
            QListWidget::item:hover {{ background-color: {COL_ACCENT}22; }}
            QListWidget::item:selected {{ background-color: {COL_ACCENT}44; }}
        """)
        layout.addWidget(self.member_list)

        del_btn = make_button("Remove Selected Member", COL_ACCENT2)
        del_btn.clicked.connect(self._delete_member)
        layout.addWidget(del_btn)
        return page


    def _add_member(self):
        name = self.member_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Oops!", "Please enter a member name.")
            return
        if name in db_get_members(self.group_id):
            QMessageBox.warning(self, "Duplicate", f'"{name}" is already in this group.')
            return
        db_add_member(self.group_id, name)
        self.member_input.clear()
        self._refresh_members()
        self._refresh_expense_dropdown()
        self._refresh_reminder_dropdown()


    def _delete_member(self):
        item = self.member_list.currentItem()
        if not item:
            QMessageBox.information(self, "Select", "Please select a member to remove.")
            return
        name  = item.text().strip().replace("👤  ", "")
        reply = QMessageBox.question(self, "Confirm",
            f'Remove "{name}" from this group?', QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            db_delete_member(self.group_id, name)
            self._refresh_members()
            self._refresh_expense_dropdown()
            self._refresh_reminder_dropdown()


    def _refresh_members(self):
        self.member_list.clear()
        members = db_get_members(self.group_id)
        if not members:
            item = QListWidgetItem("  No members yet — add one above")
            item.setForeground(QColor(COL_SUBTEXT))
            item.setFlags(Qt.NoItemFlags)
            self.member_list.addItem(item)
            return
        for name in members:
            self.member_list.addItem(f"  👤  {name}")


   

    def _build_expenses_page(self):
        page   = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(15)

        add_layout = QVBoxLayout()
        add_layout.setContentsMargins(20, 20, 20, 20)
        add_layout.setSpacing(10)
        add_layout.addWidget(make_label("Add an Expense", FONT_MED, COL_TEXT, bold=True))

        desc_row = QHBoxLayout()
        desc_row.addWidget(make_label("What for?   ", FONT_SMALL, COL_SUBTEXT))
        self.expense_desc = make_input("e.g.  Pizza, Petrol, Rent ...")
        desc_row.addWidget(self.expense_desc)
        add_layout.addLayout(desc_row)

        amt_row = QHBoxLayout()
        amt_row.addWidget(make_label("Amount (Rs) ", FONT_SMALL, COL_SUBTEXT))
        self.expense_amount = make_input("e.g.  1500")
        amt_row.addWidget(self.expense_amount)
        add_layout.addLayout(amt_row)

        paid_row = QHBoxLayout()
        paid_row.addWidget(make_label("Paid by     ", FONT_SMALL, COL_SUBTEXT))
        self.paid_by_dropdown = QComboBox()
        self.paid_by_dropdown.setFont(QFont("Segoe UI", FONT_SMALL))
        self.paid_by_dropdown.setStyleSheet(f"""
            QComboBox {{
                background-color: {COL_CARD};
                color: {COL_TEXT};
                border: 1.5px solid {COL_BORDER};
                border-radius: 8px;
                padding: 7px 12px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {COL_CARD};
                color: {COL_TEXT};
                selection-background-color: {COL_ACCENT};
            }}
        """)
        self.paid_by_dropdown.setMinimumHeight(38)
        paid_row.addWidget(self.paid_by_dropdown)
        add_layout.addLayout(paid_row)

        add_exp_btn = make_button("+ Add Expense", COL_ACCENT)
        add_exp_btn.clicked.connect(self._add_expense)
        add_layout.addWidget(add_exp_btn)
        layout.addWidget(make_card(add_layout))

        layout.addWidget(make_label("Expense History", FONT_MED, COL_TEXT, bold=True))

        self.expense_table = QTableWidget()
        self.expense_table.setColumnCount(5)
        self.expense_table.setHorizontalHeaderLabels(["#", "Description", "Amount (Rs)", "Paid By", "Date"])
        self.expense_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.expense_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {COL_PANEL};
                color: {COL_TEXT};
                border: 1px solid {COL_BORDER};
                border-radius: 10px;
                gridline-color: {COL_BORDER};
                font-size: 12px;
            }}
            QHeaderView::section {{
                background-color: {COL_CARD};
                color: {COL_SUBTEXT};
                padding: 8px;
                border: none;
                font-weight: bold;
            }}
            QTableWidget::item {{ padding: 8px; }}
            QTableWidget::item:selected {{ background-color: {COL_ACCENT}44; }}
        """)
        self.expense_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.expense_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.expense_table.verticalHeader().setVisible(False)
        layout.addWidget(self.expense_table)

        del_exp_btn = make_button("Delete Selected Expense", COL_ACCENT2)
        del_exp_btn.clicked.connect(self._delete_expense)
        layout.addWidget(del_exp_btn)
        return page


    def _refresh_expense_dropdown(self):
        self.paid_by_dropdown.clear()
        for m in db_get_members(self.group_id):
            self.paid_by_dropdown.addItem(m)


    def _add_expense(self):
        desc    = self.expense_desc.text().strip()
        amount  = self.expense_amount.text().strip()
        paid_by = self.paid_by_dropdown.currentText()
        if not desc:
            QMessageBox.warning(self, "Oops!", "Please enter a description.")
            return
        if not amount:
            QMessageBox.warning(self, "Oops!", "Please enter an amount.")
            return
        if not paid_by:
            QMessageBox.warning(self, "Oops!", "Please add members first.")
            return
        try:
            amount_float = float(amount)
            if amount_float <= 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Invalid Amount", "Please enter a valid positive number.")
            return
        db_add_expense(self.group_id, desc, amount_float, paid_by)
        self.expense_desc.clear()
        self.expense_amount.clear()
        self._refresh_expenses()


    def _refresh_expenses(self):
        expenses = db_get_expenses(self.group_id)
        self.expense_table.setRowCount(len(expenses))
        self._expense_ids = []
        for row_index, expense in enumerate(expenses):
            exp_id, description, amount, paid_by, date = expense
            self._expense_ids.append(exp_id)
            self.expense_table.setItem(row_index, 0, QTableWidgetItem(str(row_index + 1)))
            self.expense_table.setItem(row_index, 1, QTableWidgetItem(description))
            amt_item = QTableWidgetItem(f"Rs {amount:,.0f}")
            amt_item.setForeground(QColor(COL_YELLOW))
            self.expense_table.setItem(row_index, 2, amt_item)
            self.expense_table.setItem(row_index, 3, QTableWidgetItem(paid_by))
            self.expense_table.setItem(row_index, 4, QTableWidgetItem(date))
        self.expense_table.resizeColumnsToContents()
        self.expense_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)


    def _delete_expense(self):
        row = self.expense_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select", "Please select an expense row to delete.")
            return
        reply = QMessageBox.question(self, "Confirm", "Delete this expense?",
            QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            db_delete_expense(self._expense_ids[row])
            self._refresh_expenses()


    

    def _build_balances_page(self):
        page   = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(15)

        layout.addWidget(make_label("Who Owes Whom?", FONT_BIG, COL_TEXT, bold=True))
        layout.addWidget(make_label(
            "Positive = others owe you   |   Negative = you owe others",
            FONT_SMALL, COL_SUBTEXT
        ))

        self.balance_container = QVBoxLayout()
        self.balance_container.setSpacing(10)

        container_widget = QWidget()
        container_widget.setLayout(self.balance_container)
        container_widget.setStyleSheet("background: transparent;")

        scroll = QScrollArea()
        scroll.setWidget(container_widget)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { background-color: transparent; border: none; }")
        layout.addWidget(scroll)

        refresh_btn = make_button("Refresh Balances", COL_ACCENT)
        refresh_btn.clicked.connect(self._refresh_balances)
        layout.addWidget(refresh_btn)
        return page


    def _refresh_balances(self):
        while self.balance_container.count():
            child = self.balance_container.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        balances = calculate_balances(self.group_id)
        if not balances:
            self.balance_container.addWidget(
                make_label("No members or expenses yet.", FONT_MED, COL_SUBTEXT))
            return

        expenses    = db_get_expenses(self.group_id)
        total_spent = sum(e[2] for e in expenses)

        summary_layout = QVBoxLayout()
        summary_layout.setContentsMargins(20, 15, 20, 15)
        summary_layout.addWidget(make_label("Group Summary", FONT_MED, COL_TEXT, bold=True))
        summary_layout.addWidget(make_label(
            f"Total Spent:  Rs {total_spent:,.0f}  across {len(expenses)} expense(s)",
            FONT_SMALL, COL_YELLOW))
        self.balance_container.addWidget(make_card(summary_layout))

        for name, net in balances.items():
            card_layout = QHBoxLayout()
            card_layout.setContentsMargins(20, 15, 20, 15)
            name_lbl = make_label(f"👤  {name}", FONT_MED, COL_TEXT, bold=True)
            if net > 0.01:
                status_text  = f"Gets back  Rs {net:,.0f}"
                status_color = COL_GREEN
                icon         = "✅"
            elif net < -0.01:
                status_text  = f"Owes  Rs {abs(net):,.0f}"
                status_color = COL_ACCENT2
                icon         = "⚠️"
            else:
                status_text  = "All settled up!"
                status_color = COL_SUBTEXT
                icon         = "✓"
            status_lbl = make_label(f"{icon}  {status_text}", FONT_MED, status_color, bold=True)
            card_layout.addWidget(name_lbl)
            card_layout.addStretch()
            card_layout.addWidget(status_lbl)
            self.balance_container.addWidget(make_card(card_layout))

        self.balance_container.addWidget(
            make_label("Settlement Suggestions", FONT_MED, COL_TEXT, bold=True))
        self._show_settlements(balances)


    def _show_settlements(self, balances):
        owers     = [[n, abs(a)] for n, a in balances.items() if a < -0.01]
        receivers = [[n, a]      for n, a in balances.items() if a >  0.01]
        owers.sort(key=lambda x: x[1], reverse=True)
        receivers.sort(key=lambda x: x[1], reverse=True)

        if not owers:
            self.balance_container.addWidget(
                make_label("  Everyone is settled up! No payments needed.", FONT_SMALL, COL_GREEN))
            return

        i, j = 0, 0
        while i < len(owers) and j < len(receivers):
            pay_amt = min(owers[i][1], receivers[j][1])
            card_layout = QHBoxLayout()
            card_layout.setContentsMargins(20, 12, 20, 12)
            card_layout.addWidget(make_label(
                f"💸  {owers[i][0]}  →  pays  Rs {pay_amt:,.0f}  →  {receivers[j][0]}",
                FONT_SMALL, COL_TEXT))
            self.balance_container.addWidget(make_card(card_layout))
            owers[i][1]     -= pay_amt
            receivers[j][1] -= pay_amt
            if owers[i][1] < 0.01:
                i += 1
            if receivers[j][1] < 0.01:
                j += 1


   

    def _build_reminders_page(self):
        """
        Reminders tab — lets admin add payment reminders for the group.
        Each reminder has a message and can be marked as Done or deleted.
        This covers the 'Reminder Notifications' feature from the proposal.
        """
        page   = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(15)

        # Add reminder card
        add_layout = QVBoxLayout()
        add_layout.setContentsMargins(20, 20, 20, 20)
        add_layout.setSpacing(10)
        add_layout.addWidget(make_label("Add a Payment Reminder", FONT_MED, COL_TEXT, bold=True))
        add_layout.addWidget(make_label(
            "e.g.  Ali still needs to pay Sara for the Lahore trip",
            FONT_SMALL, COL_SUBTEXT))

        msg_row = QHBoxLayout()
        self.reminder_input = make_input("Reminder message ...")
        msg_row.addWidget(self.reminder_input)
        add_layout.addLayout(msg_row)

        # Optional: who should pay whom — dropdowns
        who_row = QHBoxLayout()
        who_row.addWidget(make_label("Quick fill:", FONT_SMALL, COL_SUBTEXT))

        self.rem_from_dd = QComboBox()
        self.rem_to_dd   = QComboBox()
        for dd in [self.rem_from_dd, self.rem_to_dd]:
            dd.setFont(QFont("Segoe UI", FONT_SMALL))
            dd.setStyleSheet(f"""
                QComboBox {{
                    background-color: {COL_CARD};
                    color: {COL_TEXT};
                    border: 1.5px solid {COL_BORDER};
                    border-radius: 8px;
                    padding: 6px 10px;
                    min-height: 34px;
                }}
                QComboBox QAbstractItemView {{
                    background-color: {COL_CARD};
                    color: {COL_TEXT};
                    selection-background-color: {COL_ACCENT};
                }}
            """)

        fill_btn = make_button("Fill →", COL_PURPLE)
        fill_btn.clicked.connect(self._fill_reminder)

        who_row.addWidget(self.rem_from_dd)
        who_row.addWidget(make_label("  owes  ", FONT_SMALL, COL_SUBTEXT))
        who_row.addWidget(self.rem_to_dd)
        who_row.addSpacing(10)
        who_row.addWidget(fill_btn)
        add_layout.addLayout(who_row)

        add_rem_btn = make_button("+ Add Reminder", COL_YELLOW, "#0f1117")
        add_rem_btn.clicked.connect(self._add_reminder)
        add_layout.addWidget(add_rem_btn)
        layout.addWidget(make_card(add_layout))

        layout.addWidget(make_label("Pending & Done Reminders", FONT_MED, COL_TEXT, bold=True))

        self.reminder_list = QListWidget()
        self.reminder_list.setStyleSheet(f"""
            QListWidget {{
                background-color: {COL_PANEL};
                border: 1px solid {COL_BORDER};
                border-radius: 10px;
                padding: 5px;
            }}
            QListWidget::item {{
                background-color: {COL_CARD};
                color: {COL_TEXT};
                border-radius: 6px;
                padding: 10px;
                margin: 3px;
                font-size: 12px;
            }}
            QListWidget::item:hover {{ background-color: {COL_ACCENT}22; }}
            QListWidget::item:selected {{ background-color: {COL_ACCENT}44; }}
        """)
        layout.addWidget(self.reminder_list)

        btn_row = QHBoxLayout()
        done_btn   = make_button("Mark as Done ✓", COL_GREEN, "#0f1117")
        del_rem_btn = make_button("Delete Reminder", COL_ACCENT2)
        done_btn.clicked.connect(self._mark_done)
        del_rem_btn.clicked.connect(self._delete_reminder)
        btn_row.addWidget(done_btn)
        btn_row.addStretch()
        btn_row.addWidget(del_rem_btn)
        layout.addLayout(btn_row)

        return page


    def _refresh_reminder_dropdown(self):
        """Reloads the 'from' and 'to' dropdowns with current members."""
        members = db_get_members(self.group_id)
        for dd in [self.rem_from_dd, self.rem_to_dd]:
            dd.clear()
            for m in members:
                dd.addItem(m)


    def _fill_reminder(self):
        """Auto-fills the reminder text box with a who-owes-whom sentence."""
        frm = self.rem_from_dd.currentText()
        to  = self.rem_to_dd.currentText()
        if frm and to and frm != to:
            self.reminder_input.setText(f"{frm} needs to pay {to}")
        else:
            QMessageBox.warning(self, "Oops!", "Please select two different members.")


    def _add_reminder(self):
        msg = self.reminder_input.text().strip()
        if not msg:
            QMessageBox.warning(self, "Oops!", "Please enter a reminder message.")
            return
        db_add_reminder(self.group_id, msg)
        self.reminder_input.clear()
        self._refresh_reminders()


    def _refresh_reminders(self):
        self.reminder_list.clear()
        reminders = db_get_reminders(self.group_id)
        self._reminder_ids = []

        if not reminders:
            item = QListWidgetItem("  No reminders yet — add one above")
            item.setForeground(QColor(COL_SUBTEXT))
            item.setFlags(Qt.NoItemFlags)
            self.reminder_list.addItem(item)
            return

        for rem_id, message, created_at, is_done in reminders:
            self._reminder_ids.append(rem_id)
            if is_done:
                icon   = "✅"
                color  = COL_GREEN
                status = "  [DONE]"
            else:
                icon   = "🔔"
                color  = COL_YELLOW
                status = "  [PENDING]"
            item = QListWidgetItem(f"  {icon}  {message}{status}   —   {created_at}")
            item.setForeground(QColor(color))
            self.reminder_list.addItem(item)


    def _mark_done(self):
        row = self.reminder_list.currentRow()
        if row < 0 or not hasattr(self, '_reminder_ids') or row >= len(self._reminder_ids):
            QMessageBox.information(self, "Select", "Please select a reminder first.")
            return
        db_mark_reminder_done(self._reminder_ids[row])
        self._refresh_reminders()


    def _delete_reminder(self):
        row = self.reminder_list.currentRow()
        if row < 0 or not hasattr(self, '_reminder_ids') or row >= len(self._reminder_ids):
            QMessageBox.information(self, "Select", "Please select a reminder first.")
            return
        reply = QMessageBox.question(self, "Confirm", "Delete this reminder?",
            QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            db_delete_reminder(self._reminder_ids[row])
            self._refresh_reminders()


    

    def _build_report_page(self):
        """
        Monthly Report tab.
        Shows total spending per month, who paid what,
        and a full expense list for that month.
        This covers the 'Monthly Spending Reports' feature from the proposal.
        """
        page   = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(15)

        layout.addWidget(make_label("📊  Monthly Spending Report", FONT_BIG, COL_TEXT, bold=True))
        layout.addWidget(make_label(
            "Summary of expenses grouped by month",
            FONT_SMALL, COL_SUBTEXT))

       
        self.report_container = QVBoxLayout()
        self.report_container.setSpacing(12)

        container_widget = QWidget()
        container_widget.setLayout(self.report_container)
        container_widget.setStyleSheet("background: transparent;")

        scroll = QScrollArea()
        scroll.setWidget(container_widget)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { background-color: transparent; border: none; }")
        layout.addWidget(scroll)

        refresh_btn = make_button("Refresh Report", COL_ACCENT)
        refresh_btn.clicked.connect(self._refresh_report)
        layout.addWidget(refresh_btn)

        return page


    def _refresh_report(self):
        """Rebuilds the monthly report cards."""
        
        while self.report_container.count():
            child = self.report_container.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        report = generate_monthly_report(self.group_id)

        if not report:
            self.report_container.addWidget(
                make_label("No expenses recorded yet.", FONT_MED, COL_SUBTEXT))
            return

        
        overall_total = sum(m["total"] for m in report)
        overall_layout = QVBoxLayout()
        overall_layout.setContentsMargins(20, 15, 20, 15)
        overall_layout.setSpacing(5)
        overall_layout.addWidget(make_label("Overall Total Spending", FONT_MED, COL_TEXT, bold=True))
        overall_layout.addWidget(make_label(
            f"Rs {overall_total:,.0f}  across {len(report)} month(s)",
            FONT_MED, COL_YELLOW, bold=True))
        self.report_container.addWidget(make_card(overall_layout))

        
        for month_data in report:
            month_layout = QVBoxLayout()
            month_layout.setContentsMargins(20, 15, 20, 15)
            month_layout.setSpacing(8)

            
            month_layout.addWidget(make_label(
                f"📅  {month_data['month']}",
                FONT_MED, COL_ACCENT, bold=True))
            month_layout.addWidget(make_label(
                f"Total: Rs {month_data['total']:,.0f}   |   {len(month_data['expenses'])} expense(s)",
                FONT_SMALL, COL_YELLOW))

            
            month_layout.addWidget(make_label("Paid by:", FONT_SMALL, COL_SUBTEXT))
            for member, paid in month_data["by_member"].items():
                month_layout.addWidget(make_label(
                    f"    👤  {member}   →   Rs {paid:,.0f}",
                    FONT_SMALL, COL_TEXT))

            #
            month_layout.addWidget(make_label("Expenses:", FONT_SMALL, COL_SUBTEXT))
            for exp in month_data["expenses"]:
                
                month_layout.addWidget(make_label(
                    f"    • {exp[1]}   Rs {exp[2]:,.0f}   —   paid by {exp[3]}   [{exp[4]}]",
                    FONT_SMALL, COL_TEXT))

            self.report_container.addWidget(make_card(month_layout))



    def _refresh_all(self):
        self._refresh_members()
        self._refresh_expense_dropdown()
        self._refresh_reminder_dropdown()
        self._refresh_expenses()
        self._refresh_balances()
        self._refresh_reminders()
        self._refresh_report()



class MainWindow(QMainWindow):
    """Outer window — switches between HomeScreen and GroupScreen."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("SplitFlow")
        self.setMinimumSize(900, 650)
        self.resize(980, 700)
        self.setStyleSheet(f"background-color: {COL_BG};")

        self.stack        = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.home_screen  = HomeScreen(on_open_group=self._open_group)
        self.stack.addWidget(self.home_screen)

        self.group_screen = None


    def _open_group(self, group_id, group_name):
        if self.group_screen is not None:
            self.stack.removeWidget(self.group_screen)
            self.group_screen.deleteLater()

        self.group_screen = GroupScreen(
            group_id   = group_id,
            group_name = group_name,
            on_back    = self._go_home
        )
        self.stack.addWidget(self.group_screen)
        self.stack.setCurrentWidget(self.group_screen)


    def _go_home(self):
        self.home_screen.refresh()
        self.stack.setCurrentWidget(self.home_screen)




if __name__ == "__main__":
    init_database()
    app = QApplication(sys.argv)
    app.setApplicationName("SplitFlow")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

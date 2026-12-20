"""Finance features integrated into the existing application."""
from datetime import date
import secrets
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort
from ..db import get_db
from ..models import CATEGORIES
from .. import finance

bp = Blueprint('finance', __name__, url_prefix='/finance')

@bp.route('/', methods=['GET', 'POST'])
def index():
    db = get_db()
    today = date.today().isoformat()
    month = request.values.get('month', today[:7])
    try:
        finance.month_key(month)
    except ValueError:
        month = today[:7]
    if request.method == 'POST':
        token = session.get('finance_csrf', '')
        if not token or not secrets.compare_digest(token, request.form.get('csrf', '')):
            abort(400)
        try:
            action = request.form.get('action')
            category = request.form.get('category', '')
            if action in ('budget', 'rule') and category not in CATEGORIES:
                raise ValueError('Choose a valid category')
            if action == 'budget':
                finance.set_budget(db, month, category, request.form.get('amount', ''))
                flash('Budget saved.', 'success')
            elif action == 'rule':
                start = date.fromisoformat(request.form.get('start', ''))
                if start.year < 1900:
                    raise ValueError('Start date must be from 1900 onwards')
                finance.add_rule(db, request.form.get('description', ''), category, request.form.get('amount', ''), start.isoformat())
                flash('Recurring rule saved.', 'success')
            elif action == 'generate':
                count = finance.generate(db, today)
                flash(f'{count} recurring expense(s) generated through today.', 'success')
            else:
                raise ValueError('Unknown action')
        except ValueError as exc:
            flash(str(exc), 'error')
        return redirect(url_for('finance.index', month=month))
    if 'finance_csrf' not in session:
        session['finance_csrf'] = secrets.token_hex(32)
    return render_template('finance.html', month=month, today=today, csrf=session['finance_csrf'], budgets=finance.budgets(db, month), rules=db.execute('SELECT * FROM finance_recurring ORDER BY id').fetchall(), anomalies=finance.anomalies(db))

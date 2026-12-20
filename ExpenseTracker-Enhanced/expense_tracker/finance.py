"""Experimental finance extension; amounts use decimal arithmetic."""
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from datetime import date, datetime, timezone
import calendar
import sqlite3
from statistics import median

def money(value):
    try:
        d=Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("Invalid amount") from exc
    if not d.is_finite() or d<=0 or d>Decimal('1000000'):
        raise ValueError('Amount must be positive and finite')
    d=d.quantize(Decimal('.01'), rounding=ROUND_HALF_UP)
    if not d: raise ValueError('Amount too small')
    return d

def init(db):
    db.executescript('''CREATE TABLE IF NOT EXISTS finance_budgets(month TEXT, category TEXT, cents INTEGER NOT NULL CHECK(cents>0), PRIMARY KEY(month,category));
CREATE TABLE IF NOT EXISTS finance_recurring(id INTEGER PRIMARY KEY, description TEXT NOT NULL, category TEXT NOT NULL, cents INTEGER NOT NULL CHECK(cents>0), start_date TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS finance_occurrences(rule_id INTEGER, due_date TEXT, PRIMARY KEY(rule_id,due_date));''')

def month_key(value):
    if len(value)!=7 or date.fromisoformat(value+'-01').strftime('%Y-%m')!=value: raise ValueError('Use YYYY-MM')
    return value

def set_budget(db, month, category, amount):
    with db: db.execute('INSERT INTO finance_budgets VALUES(?,?,?) ON CONFLICT(month,category) DO UPDATE SET cents=excluded.cents',(month_key(month),category,int(money(amount)*100)))

def budgets(db, month):
    month_key(month)
    rows=db.execute('SELECT category,cents FROM finance_budgets WHERE month=? ORDER BY category',(month,))
    result=[]
    for category,cents in rows:
        spent=sum((Decimal(str(r[0])).quantize(Decimal('.01')) for r in db.execute('SELECT amount FROM expenses WHERE category=? AND substr(date,1,7)=?',(category,month))),Decimal(0))
        limit=Decimal(cents)/100
        result.append(dict(category=category,limit=str(limit),spent=str(spent),remaining=str(limit-spent),status='Exceeded' if spent>limit else 'Warning' if spent>=limit*Decimal('.8') else 'Within budget'))
    return result

def add_rule(db, description, category, amount, start):
    start=date.fromisoformat(start).isoformat()
    if not description.strip() or len(description.strip()) > 120: raise ValueError('Description must contain 1–120 characters')
    with db: return db.execute('INSERT INTO finance_recurring(description,category,cents,start_date) VALUES(?,?,?,?)',(description.strip(),category,int(money(amount)*100),start)).lastrowid

def generate(db, through):
    end=date.fromisoformat(through); count=0
    with db:
        for rid,description,category,cents,start in db.execute('SELECT * FROM finance_recurring').fetchall():
            origin=date.fromisoformat(start); y,m=origin.year,origin.month
            while (y,m)<=(end.year,end.month):
                due=date(y,m,min(origin.day,calendar.monthrange(y,m)[1]))
                if due<=end:
                    cur=db.execute('INSERT OR IGNORE INTO finance_occurrences VALUES(?,?)',(rid,due.isoformat()))
                    if cur.rowcount:
                        db.execute('INSERT INTO expenses(description,category,amount,date,created_at) VALUES(?,?,?,?,?)',(description,category,cents/100,due.isoformat(),datetime.now(timezone.utc).isoformat()))
                        count+=1
                if (y,m)==(end.year,end.month): break
                if m==12: y,m=y+1,1
                else: m+=1
    return count

def anomalies(db):
    history={}; result=[]
    for eid,category,amount,day in db.execute('SELECT id,category,amount,date FROM expenses ORDER BY date,id'):
        value=Decimal(str(amount)); previous=history.setdefault(category,[])
        if len(previous)>=5:
            baseline=median(previous[-20:]); threshold=baseline*3
            if baseline>0 and value>threshold: result.append(dict(id=eid,category=category,date=day,amount=str(value),baseline=str(baseline),reason='Above 3x recent category median'))
        previous.append(value)
    return result

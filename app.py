from flask import (Flask, render_template, request, 
                     redirect, url_for, session, flash, 
                     make_response)

app = Flask(__name__)

app.secret_key = 'your_very_secret_key_12345'


@app.route('/')
def index():
    return render_template('base.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == 'user1' and password == 'pass123':
            session['username'] = username
            flash('Ви успішно ввійшли!', 'success')
            return redirect(url_for('profile'))
        else:
            flash('Неправильні дані! Спробуйте ще раз.', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')


@app.route('/profile')
def profile():
    if 'username' in session:
        username = session['username']
        cookies = request.cookies
        return render_template('profile.html', user=username, cookies=cookies)
    else:
        flash('Ви не авторизовані. Будь ласка, увійдіть.', 'danger')
        return redirect(url_for('login'))


@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('Ви успішно вийшли з системи.', 'success')
    return redirect(url_for('login'))


@app.route('/add_cookie', methods=['POST'])
def add_cookie():
    if 'username' not in session:
        flash('Ви не авторизовані.', 'danger')
        return redirect(url_for('login'))

    key = request.form['cookie_key']
    value = request.form['cookie_value']
    expiry = int(request.form['cookie_expiry'])

    resp = make_response(redirect(url_for('profile')))
    resp.set_cookie(key, value, max_age=expiry)
    
    flash(f'Кукі "{key}" успішно додано!', 'success')
    return resp


@app.route('/delete_cookie', methods=['POST'])
def delete_cookie():
    if 'username' not in session:
        flash('Ви не авторизовані.', 'danger')
        return redirect(url_for('login'))

    key = request.form['cookie_key']
    resp = make_response(redirect(url_for('profile')))
    
    if key in request.cookies:
        resp.delete_cookie(key)
        flash(f'Кукі "{key}" видалено.', 'success')
    else:
        flash(f'Кукі "{key}" не знайдено.', 'danger')
        
    return resp


@app.route('/delete_all_cookies', methods=['POST'])
def delete_all_cookies():
    if 'username' not in session:
        flash('Ви не авторизовані.', 'danger')
        return redirect(url_for('login'))

    resp = make_response(redirect(url_for('profile')))
    
    for key in request.cookies:
        if key != 'session':
             resp.delete_cookie(key)
             
    flash('Всі кукі (окрім сесії) видалено.', 'success')
    return resp


@app.route('/set_theme')
def set_theme():
    theme = request.args.get('theme', 'light')

    if theme not in ['light', 'dark']:
        theme = 'light'

    resp = make_response(redirect(request.referrer or url_for('profile')))
    resp.set_cookie('theme', theme, max_age=60*60*24*30)
    
    flash(f'Тему змінено на "{theme}"', 'success')
    return resp


if __name__ == '__main__':
    app.run(debug=True)
from flask import Flask, render_template, request, url_for, redirect, session, flash
from static.auth import authorize_labeler, authorize_admin, signup_admin, signup_labeler


def labeler_login_helper():
    if request.method == 'POST':
        status_num, status, user_dict = authorize_labeler(
            email=request.form['email'],
            password=request.form['password']
        )

        if status_num == 200:
            session['email'] = request.form['email']
            session['name'] = user_dict['name']
            session['trends_labeled'] = user_dict.get('votes', 0)
            session.pop('_flashes', None)
            return redirect(url_for('labeler_dashboard'))
        elif status_num != 500:
            session.clear()
            flash('Username or password is incorrect.', 'error')
            return redirect(url_for('labeler_login'))
        else:
            session.clear()
            flash('Internal Server Error.', 'error')
            return redirect(url_for('labeler_login'))
    else:
        return render_template('labeler_login.html')


def labeler_signup_helper():
    if request.method == 'POST':
        status_num, _ = signup_labeler(
            name=request.form['name'],
            email=request.form['email'],
            password=request.form['password'],
            access_code=request.form['auth_code']
        )

        if status_num == 200:
            session.update({
                'name': request.form['name'],
                'email': request.form['email'],
                'trends_labeled': 0
            })
            session.pop('_flashes', None)
            return redirect(url_for('labeler_dashboard'))
        elif status_num == 410:
            session.clear()
            flash('Account already exists. Try signing in.', 'error')
            return redirect(url_for('labeler_signup'))
        elif status_num == 401:
            session.clear()
            flash('Incorrect access code.', 'error')
            return redirect(url_for('labeler_signup'))
        elif status_num == 500:
            session.clear()
            flash('Internal Server Error.', 'error')
            return redirect(url_for('labeler_signup'))
    else:
        return render_template('labeler_signup.html')


def admin_login_helper():
    if request.method == 'POST':
        status_num, status, user_dict = authorize_admin(
            email=request.form['email'],
            password=request.form['password']
        )

        if status_num == 200:
            session['email'] = request.form['email']
            session['name'] = user_dict['name']
            session.pop('_flashes', None)
            return redirect(url_for('admin_dashboard'))
        elif status_num != 500:
            session.clear()
            flash('Username or password is incorrect.', 'error')
            return redirect(url_for('admin_login'))
        else:
            session.clear()
            flash('Internal Server Error.', 'error')
            return redirect(url_for('admin_login'))
    else:
        return render_template('admin_login.html')


def admin_signup_helper():
    if request.method == 'POST':
        status_num, _ = signup_admin(
            name=request.form['name'],
            email=request.form['email'],
            password=request.form['password'],
            access_code=request.form['auth_code']
        )

        if status_num == 200:
            session.update({
                'name': request.form['name'],
                'email': request.form['email']
            })
            session.pop('_flashes', None)
            return redirect(url_for('admin_dashboard'))
        elif status_num == 410:
            session.clear()
            flash('Account already exists. Try signing in.', 'error')
            return redirect(url_for('admin_signup'))
        elif status_num == 401:
            session.clear()
            flash('Incorrect access code.', 'error')
            return redirect(url_for('admin_signup'))
        elif status_num == 500:
            session.clear()
            flash('Internal Server Error.', 'error')
            return redirect(url_for('admin_signup'))
    else:
        return render_template('admin_signup.html')

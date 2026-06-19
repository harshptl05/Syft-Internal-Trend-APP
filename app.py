from flask import Flask, render_template, request, url_for, redirect, session, flash, send_from_directory
import os
import json
from auth_endpoints import labeler_login_helper, labeler_signup_helper, admin_login_helper, admin_signup_helper
from client_side_api_funcs import get_random_trend, fetch_images, add_image_vote, add_labeler_count, get_user_votes, add_trend_helper, get_trends
from image_transfers import add_image_urls_to_firestore
import requests as api_requests
import base64


NAME = 'Syft Internal Trends App'
app = Flask(NAME)
app.config['SECRET_KEY'] = 'mysecret'


@app.route('/', methods=["GET", "POST"])
def preview_page():
    return render_template('preview.html', title=NAME)

@app.route('/favicon.ico', methods=['GET'])
def favicon():
    return send_from_directory("static", "favicon.ico", mimetype="image/vnd.microsoft.icon")

@app.route('/labeler/login', methods=['GET', 'POST'])
def labeler_login():
    return labeler_login_helper()

@app.route('/labeler/logout', methods=['POST'])
def labeler_logout():
    """Logout Route"""
    session.clear()
    flash("You have been logged out.", 'info')
    return redirect(url_for('labeler_login'))

@app.route('/labeler/signup', methods=['GET', 'POST'])
def labeler_signup():
    return labeler_signup_helper()

@app.route('/labeler/forgot-password', methods=['GET', 'POST'])
def labeler_forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        flash(f"Password reset instructions sent to {email}.", 'info')
        return redirect(url_for('labeler_login'))
    return render_template('labeler_forgot_password.html', title="Labeler Forgot Password")

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    return admin_login_helper()

@app.route('/admin/logout', methods=['POST'])
def admin_logout():
    """Logout Route"""
    session.clear()
    flash("You have been logged out.", 'info')
    return redirect(url_for('admin_login'))

@app.route('/admin/signup', methods=['GET', 'POST'])
def admin_signup():
    return admin_signup_helper()

@app.route('/admin/forgot-password', methods=['GET', 'POST'])
def admin_forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        flash(f"Password reset instructions sent to {email}.", 'info')
        return redirect(url_for('admin_login'))
    return render_template('admin_forgot_password.html', title="Admin Forgot Password")

@app.route('/admin/dashboard', methods=['GET'])
def admin_dashboard():
    if 'name' in session: 
        return render_template('admin_dashboard.html', name=session['name'])
    else:
        flash("Please log in as an admin to access the dashboard.", 'error')
        return redirect(url_for('admin_login'))

@app.route('/admin/image-zip-upload', methods=['GET', 'POST'])
def image_zip_upload():
    if request.method == 'POST':
      
        flash("File uploaded successfully!", 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('image_zip_upload.html', title="Image Zip Upload")



@app.route('/admin/notifications', methods=['GET'])
def notifications():
    if 'name' in session: 
        return render_template('notifications.html', name=session['name'], title="Notifications")
    else:
        flash("Please log in as an admin to access notifications.", 'error')
        return redirect(url_for('admin_login'))



@app.route('/admin/manage-trends', methods=['GET'])
def manage_trends():
    if 'name' not in session:
        flash("Please log in as an admin to access this page.", 'error')
        return redirect(url_for('admin_login'))

    trends = get_trends()
    return render_template('manage_trends.html', trends=trends)
@app.route('/admin/view-reports', methods=['GET'])
def view_reports():
    if 'name' not in session:
        flash("Please log in as an admin to access this page.", 'error')
        return redirect(url_for('admin_login'))

    return render_template('view_reports.html', title="View Reports")



@app.route('/admin/view-users', methods=['GET'])
def view_users():
    # Replace this with actual user retrieval logic from your database
    users = [
        {"name": "Alice Johnson", "username": "alice123", "labels": 25},
        {"name": "Bob Smith", "username": "bob_smith", "labels": 15},
        {"name": "Charlie Brown", "username": "charlie_b", "labels": 30},
    ]

    return render_template('view_users.html', title="View Users", users=users)

@app.route('/admin/platform-settings', methods=['GET'])
def platform_settings():
    return render_template('platform_settings.html', title="Platform Settings")

@app.route('/labeler/dashboard', methods=['GET'])
def labeler_dashboard():
    if 'name' in session: 
        return render_template(
            'labeler_dashboard.html',
            name=session['name'],
            trends_labeled=session.get('trends_labeled', 0)
        )
    else:
        flash("Please log in to access the dashboard.", 'error')
        return redirect(url_for('labeler_login'))

@app.route('/labeler/label-trends/', methods=['GET', 'POST'])
def labeler_label_trends():
    if 'name' not in session: 
        flash("Please log in first.", 'error')
        return redirect(url_for('labeler_login'))

    selected_images = []

    if request.method == 'POST':
        selected_images = request.form.getlist('selected_images') 
        flash(f"You selected {len(selected_images)} image(s).", 'success')

        session['trends_labeled'] = session.get('trends_labeled', 0) + 1
        add_image_vote(image_key=selected_images, trend=session['trend'])
        add_labeler_count(labeler_email=session['email'])
        return redirect(url_for('labeler_dashboard'))
    
    trend, trend_reference_url = get_random_trend()
    image_urls = fetch_images()
    session['trend'] = trend
    session['image_urls'] = image_urls

    return render_template(
        'labeler_label_trends.html', 
        trend_name=trend,
        trend_reference_url=trend_reference_url
    )

@app.route('/admin/add-trend/', methods=['POST'])
def add_trend():
    add_trend_helper({
        request.form['trend_name']: request.form.get('reference_url', '')
    })
    flash(f"{request.form['trend_name']} added successfully!", 'success')
    return redirect(url_for('manage_trends'))

import pdb
@app.route('/admin/upload-candidate-images/', methods=['POST'])
def upload_candidate_images():
    if request.files['zip_file'].filename == '':
        return 500, 'File not found'
    zip_file = request.files['zip_file']
    zip_data = zip_file.read()  # Read file as binary data
    encoded_zip = base64.b64encode(zip_data).decode('utf-8')  # Encode as Base64 string

    api_url = 'https://1iy8a18rie.execute-api.us-east-1.amazonaws.com/prod/api/add-images'
    payload = json.dumps({'body': {"file": encoded_zip}})
    headers = {'Content-Type': 'application/json'}
    
    response = api_requests.post(api_url, json=payload, headers=headers)

    try:
        status = response.json()
    except json.JSONDecodeError:
        return "Invalid response from server", 500

    print(status)
    
    if status.get('statusCode') == 200:
        image_dict = json.loads(status.get('body', {}))
        image_urls = add_image_urls_to_firestore(images=image_dict)
        flash('Successfully added images!')
        return render_template('platform_settings.html', images=image_urls)
    else:
        return "Upload failed", 500
    
if __name__ == '__main__':
    # app.run(debug=True, host='localhost', port=3000, threaded=True)
    app.run(debug=True) 
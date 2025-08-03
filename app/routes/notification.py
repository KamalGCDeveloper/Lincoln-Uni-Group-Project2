import datetime
from app import app
from app.database import db
from flask import render_template, redirect, url_for, request, session, flash
import os
from app.database.db import get_db_connection
from password_hash_generator import generate_hash, password_is_valid, verify_password
import re

def send_notification(user_id, content):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "INSERT INTO Notifications (UserID, Content) VALUES (%s, %s)",
        (user_id, content)
    )
    conn.commit()
    cursor.close()
    conn.close()

def get_unread_notification_count(user_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT COUNT(*) AS unread_count FROM Notifications WHERE UserID = %s AND IsRead = FALSE",
        (user_id,)
    )
    result = cursor.fetchone()
    return result['unread_count']

@app.context_processor
def inject_notifications():
    # Check if the user is logged in
    user_id = session.get('user_id')
    if user_id:
        unread_notifications_count = get_unread_notification_count(user_id)
    else:
        unread_notifications_count = 0

    # make the unread_notifications_count available in all templates
    return dict(unread_notifications_count=unread_notifications_count)

@app.route('/notifications')
def notification_center():
    current_user_id = session['user_id']

    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Fetch unread notifications
    cursor.execute(
        "SELECT NotificationID, Content, CreatedAt, IsRead FROM Notifications WHERE UserID = %s ORDER BY IsRead ASC, CreatedAt DESC",
        (current_user_id,)
    )
    notifications = cursor.fetchall()
    
    return render_template('notification_center.html', notifications=notifications)

@app.route('/mark_all_notifications_as_read', methods=['POST'])
def mark_all_notifications_as_read():
    current_user_id = session['user_id']
    
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Mark all unread notifications as read
    cursor.execute(
        "UPDATE Notifications SET IsRead = TRUE WHERE UserID = %s AND IsRead = FALSE",
        (current_user_id,)
    )
    conn.commit()

    return redirect(url_for('notification_center'))

@app.route('/mark_notification_as_read/<int:notification_id>', methods=['POST'])
def mark_notification_as_read(notification_id):
    current_user_id = session['user_id']
    
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Mark the specific notification as read
    cursor.execute(
        "UPDATE Notifications SET IsRead = TRUE WHERE UserID = %s AND NotificationID = %s",
        (current_user_id, notification_id)
    )
    conn.commit()

    return redirect(url_for('notification_center'))

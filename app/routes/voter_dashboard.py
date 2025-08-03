from app import app
from flask import render_template, redirect, url_for, request, session, flash, jsonify
import os
from werkzeug.utils import secure_filename
from app.database.db import get_db_connection
from app.database.database_query import get_user_by_id,get_events_assigned_by_userid,get_competitors_for_assigned_competitions
from password_hash_generator import generate_hash, password_is_valid, verify_password
import re
from datetime import date

@app.route('/voter_dashboard', methods=['GET', 'POST'])
def voter_dashboard():

    return render_template('voter_dashboard.html')


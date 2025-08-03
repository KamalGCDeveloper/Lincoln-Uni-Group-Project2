from datetime import datetime
from app.database.db import get_db_connection


def get_user_ban_record(user_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Query to fetch competition bans
    query = """
    SELECT B.BanID, B.BanType, C.Title AS CompetitionTitle, B.BanReason, A.Status AS AppealStatus
    FROM Bans B
    LEFT JOIN Competitions C ON B.CompetitionID = C.CompetitionID
    LEFT JOIN BanAppeals A ON B.BanID = A.BanID AND A.Status IN ('Pending', 'Rejected')
    WHERE B.BannedUserID = %s AND (B.BanType = 'Competition' OR B.BanType = 'Site')
    """
    cursor.execute(query, (user_id,))
    bans = cursor.fetchall()

    return bans

def submit_appeal(ban_id, appeal_reason):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Insert the appeal into BanAppeals table
        query = """
        INSERT INTO BanAppeals (BanID, AppealReason) VALUES (%s, %s)
        """
        cursor.execute(query, (ban_id, appeal_reason))
        conn.commit()
        
        # Get the ID of the newly inserted appeal
        appeal_id = cursor.lastrowid
        
        return {
            'status': 'success',
            'message': 'Ban appeal submitted successfully.',
            'appeal_id': appeal_id
        }
    
    except Exception as e:
        # In case of any error, rollback and return failure status
        conn.rollback()
        return {
            'status': 'error',
            'message': f'Error submitting ban appeal: {str(e)}'
        }
    
    finally:
        cursor.close()
        conn.close()

def get_scrutineer_ids(ban_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Query to get all Scrutineer user IDs for the competition where the ban occurred
    query = """
        SELECT u.UserID AS ScrutineerID
        FROM UserCompetitionRoles ucr
        JOIN Bans b ON ucr.CompetitionID = b.CompetitionID
        JOIN Users u ON u.UserID = ucr.UserID
        WHERE b.BanID = %s AND ucr.Role = 'CompetitionScrutineer'
    """
    cursor.execute(query, (ban_id,))
    result = cursor.fetchall()

    if result:
        # Return a list of scrutineer IDs
        return [row['ScrutineerID'] for row in result]
    else:
        # Handle case if no scrutineer is found
        return []
    
def get_ban_type(ban_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
    SELECT BanType
    FROM Bans
    WHERE BanID = %s
    """
    
    cursor.execute(query, (ban_id,))
    ban_type = cursor.fetchone()

    cursor.close()
    conn.close()

    return ban_type

def get_site_admin_ids():
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    SELECT UserID
    FROM Users
    WHERE SiteRole = 'SiteAdmin'
    """
    
    cursor.execute(query)
    admin_ids = [row[0] for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return admin_ids

def get_competitions(user_id, selected_role, selected_status, page, per_page):
    now = datetime.now().date()
    query = '''
        SELECT c.*, e.EventID, e.EventName, e.StartDate, e.EndDate, e.isFinalised, ucr.Role
        FROM Competitions c
        LEFT JOIN Events e ON c.CompetitionID = e.CompetitionID
        LEFT JOIN UserCompetitionRoles ucr ON c.CompetitionID = ucr.CompetitionID AND ucr.UserID = %s
    '''
    params = [user_id]
    where_clauses = []

    if selected_role:
        where_clauses.append('ucr.Role = %s')
        params.append(selected_role)

    # Status filters
    if selected_status:
        if selected_status == 'finalised':
            where_clauses.append('e.isFinalised = TRUE')
        elif selected_status == 'ongoing':
            where_clauses.append('e.StartDate <= %s AND e.EndDate >= %s AND e.isFinalised = FALSE')
            params.append(now)
            params.append(now)
        elif selected_status == 'upcoming':
            where_clauses.append('e.StartDate > %s AND e.isFinalised = FALSE')
            params.append(now)
        elif selected_status == 'finished':
            where_clauses.append('e.EndDate < %s AND e.isFinalised = FALSE')
            params.append(now)

    if where_clauses:
        query += ' WHERE ' + ' AND '.join(where_clauses)

    offset = (page - 1) * per_page
    query += ' ORDER BY c.CreatedAt DESC LIMIT %s OFFSET %s'
    params.append(per_page)
    params.append(offset)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(query, params)
    competitions = cursor.fetchall()
    cursor.close()
    conn.close()

    # Ensure that StartDate and EndDate are datetime objects
    for competition in competitions:
        if competition['StartDate'] is not None and isinstance(competition['StartDate'], datetime):
            competition['StartDate'] = competition['StartDate'].date()  # Convert to date
        if competition['EndDate'] is not None and isinstance(competition['EndDate'], datetime):
            competition['EndDate'] = competition['EndDate'].date()  # Convert to date

    return competitions

def get_total_competitions_count(user_id, selected_role):
    count_query = '''
        SELECT COUNT(*) as total
        FROM Competitions c
        LEFT JOIN UserCompetitionRoles ucr
        ON c.CompetitionID = ucr.CompetitionID AND ucr.UserID = %s
    '''
    params = [user_id]
    if selected_role:
        count_query += ' WHERE ucr.Role = %s'
        params.append(selected_role)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(count_query, params)
    total_count = cursor.fetchone()['total']
    cursor.close()
    conn.close()

    return total_count


def group_competitions_with_events(competitions):
    competitions_with_events = {}
    for competition in competitions:
        comp_id = competition['CompetitionID']
        if comp_id not in competitions_with_events:
            competitions_with_events[comp_id] = {
                'competition': competition,
                'events': []
            }
        if competition['EventID']:
            competitions_with_events[comp_id]['events'].append({
                'EventID': competition['EventID'],
                'EventName': competition['EventName'],
                'isFinalised': competition['isFinalised'],
                'EndDate': competition['EndDate'],
                'StartDate': competition['StartDate']
            })
    return competitions_with_events

def get_home_competitions(user_id, selected_role, selected_status, page, per_page):
    now = datetime.now().date()
    query = '''
        SELECT c.*, e.EventID, e.EventName, e.StartDate, e.EndDate, e.isFinalised, ucr.Role
        FROM Competitions c
        LEFT JOIN Events e ON c.CompetitionID = e.CompetitionID
        LEFT JOIN UserCompetitionRoles ucr ON c.CompetitionID = ucr.CompetitionID AND ucr.UserID = %s
    '''
    params = [user_id]
    where_clauses = []

    if selected_role:
        where_clauses.append('ucr.Role = %s')
        params.append(selected_role)

    # Status filters
    if selected_status:
        if selected_status == 'finalised':
            where_clauses.append('e.isFinalised = TRUE')
        elif selected_status == 'ongoing':
            where_clauses.append('e.StartDate <= %s AND e.EndDate >= %s AND e.isFinalised = FALSE')
            params.append(now)
            params.append(now)
        elif selected_status == 'upcoming':
            where_clauses.append('e.StartDate > %s AND e.isFinalised = FALSE')
            params.append(now)
        elif selected_status == 'finished':
            where_clauses.append('e.EndDate < %s AND e.isFinalised = FALSE')
            params.append(now)
            
    # Add condition to only show events that are ongoing or finalized
    where_clauses.append('(e.isFinalised = TRUE OR (e.StartDate <= %s AND e.EndDate >= %s))')
    params.append(now)
    params.append(now)

    if where_clauses:
        query += ' WHERE ' + ' AND '.join(where_clauses)

    offset = (page - 1) * per_page
    query += ' ORDER BY c.CreatedAt DESC LIMIT %s OFFSET %s'
    params.append(per_page)
    params.append(offset)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(query, params)
    competitions = cursor.fetchall()
    cursor.close()
    conn.close()

    # Ensure that StartDate and EndDate are datetime objects
    for competition in competitions:
        if competition['StartDate'] is not None and isinstance(competition['StartDate'], datetime):
            competition['StartDate'] = competition['StartDate'].date()  # Convert to date
        if competition['EndDate'] is not None and isinstance(competition['EndDate'], datetime):
            competition['EndDate'] = competition['EndDate'].date()  # Convert to date

    return competitions



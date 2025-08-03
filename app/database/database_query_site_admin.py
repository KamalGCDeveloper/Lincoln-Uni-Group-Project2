from flask import session
from app.database.db import get_db_connection

def get_banned_users():
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # get banned users and count only competition bans
    query = '''
        SELECT 
            u.UserID AS user_id,
            u.Username AS user_name,
            SUM(CASE WHEN b.BanType = 'Competition' THEN 1 ELSE 0 END) AS ban_count,
            GROUP_CONCAT(DISTINCT c.Title SEPARATOR ', ') AS competition_name,
            u.IsSiteWideBanned AS is_site_wide_banned,
            GROUP_CONCAT(DISTINCT ba.AppealReason SEPARATOR ', ') AS appeal_reason, -- Concatenate all appeal reasons
            MAX(ba.CreatedAt) AS appeal_created_at -- Take the most recent appeal date
        FROM 
            Users u
        JOIN 
            Bans b ON u.UserID = b.BannedUserID
        LEFT JOIN
            Competitions c ON b.CompetitionID = c.CompetitionID
        LEFT JOIN 
            BanAppeals ba ON ba.BanID = b.BanID
        WHERE 
            b.RevokedAt IS NULL OR b.BanType = 'Site'
        GROUP BY 
            u.UserID,
            u.Username,
            u.IsSiteWideBanned
        HAVING 
            ban_count > 0 OR u.IsSiteWideBanned = TRUE -- Exclude users with 0 competition bans and not site banned
        ORDER BY 
            ban_count DESC;
    '''
    
    cursor.execute(query)
    banned_users = cursor.fetchall()  # Fetch all banned users
    cursor.close()
    conn.close()
    
    return banned_users

def revoke_site_ban(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # SQL query to revoke site-wide ban
    query = "UPDATE Users SET IsSiteWideBanned = FALSE WHERE UserID = %s"
    cursor.execute(query, (user_id,))

    # delete the site-wide ban appeal before deleting the ban
    query_delete_ban_appeal = """
        DELETE FROM BanAppeals
        WHERE BanID = (
            SELECT BanID FROM Bans 
            WHERE BannedUserID = %s AND BanType = 'Site' LIMIT 1
        );
    """
    cursor.execute(query_delete_ban_appeal, (user_id,))

    # delete the site-wide ban from the Bans table
    query_delete_ban = """
        DELETE FROM Bans
        WHERE BannedUserID = %s AND BanType = 'Site'
    """
    cursor.execute(query_delete_ban, (user_id,))

    conn.commit()
    cursor.close()
    conn.close()

def uphold_site_ban(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # query to issue site-wide ban
    query = "UPDATE Users SET IsSiteWideBanned = TRUE WHERE UserID = %s"
    cursor.execute(query, (user_id,))

    # Insert into Bans table for site-wide ban
    query_ban = """
        INSERT INTO Bans (BannedUserID, BanType, BanReason, Createdby)
        VALUES (%s, 'Site', 'Violation of site rules', %s)
    """
    admin_id = session['user_id']
    cursor.execute(query_ban, (user_id, admin_id))

    conn.commit()
    cursor.close()
    conn.close()

def get_user_site_ban_status(user_id):
    conn = get_db_connection()
    site_ban_cursor = conn.cursor(dictionary=True)

    site_ban_cursor.execute("""
        SELECT IsSiteWideBanned FROM Users 
        WHERE UserID = %s
    """, (user_id, ))
    site_ban_record = site_ban_cursor.fetchone()

    # Check if no record was found(not logged in)
    if site_ban_record is None:
        return None

    return site_ban_record['IsSiteWideBanned']
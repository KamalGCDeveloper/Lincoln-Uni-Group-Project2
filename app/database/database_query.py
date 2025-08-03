from app.database.db import get_db_connection
import datetime

def get_user_by_id(user_id):
    # Establish the database connection
    conn = get_db_connection()
    
    try:
        # Create a cursor with dictionary=True to return results as dictionaries
        cursor = conn.cursor(dictionary=True)
        
        # Execute the query to fetch the user by UserID
        cursor.execute("SELECT * FROM Users WHERE UserID = %s", (user_id,))
        
        # Fetch the result (a single user)
        user = cursor.fetchone()
    finally:
        # Always close the cursor and connection to free resources
        cursor.close()
        conn.close()
        
    return user

def get_user_by_username(user_name):
    # Establish the database connection
    conn = get_db_connection()
    
    try:
        # Create a cursor with dictionary=True to return results as dictionaries
        cursor = conn.cursor(dictionary=True)
         
        # Execute the query to fetch the user by UserID
        cursor.execute("SELECT * FROM Users WHERE Username = %s", (user_name,))
        
        # Fetch the result (a single user)
        user = cursor.fetchone()
    finally:
        # Always close the cursor and connection to free resources
        cursor.close()
        conn.close()
        
    return user

def get_user_by_email(user_email):
    # Establish the database connection
    conn = get_db_connection()
    
    try:
        # Create a cursor with dictionary=True to return results as dictionaries
        cursor = conn.cursor(dictionary=True)
        
        # Execute the query to fetch the user by UserID
        cursor.execute("SELECT * FROM Users WHERE Email = %s", (user_email,))
        
        # Fetch the result (a single user)
        user = cursor.fetchone()
    finally:
        # Always close the cursor and connection to free resources
        cursor.close()
        conn.close()
        
    return user

#get user role for competition, if there is any 

def get_user_comp_role(user_id):
    # Establish the database connection
    conn = get_db_connection()
    
    try:
        # Create a cursor with dictionary=True to return results as dictionaries
        cursor = conn.cursor(dictionary=True)
        
        # Execute the query to fetch the user by UserID
        cursor.execute("SELECT * FROM UserCompetitionRoles WHERE UserID = %s", (user_id,))
        
        # Fetch the result (a single user)
        usercompetitionroles = cursor.fetchall()
    finally:
        # Always close the cursor and connection to free resources
        cursor.close()
        conn.close()
        
    return usercompetitionroles

#get all competition
def get_competition_by_userid(user_id):
    # Establish the database connection
    conn = get_db_connection()
    
    try:
        # Create a cursor with dictionary=True to return results as dictionaries
        cursor = conn.cursor(dictionary=True)
        
        #SQL query to get competitions for the given user_id
        query = """
        SELECT c.*, ucr.Role
        FROM Competitions c
        JOIN UserCompetitionRoles ucr ON c.CompetitionID = ucr.CompetitionID
        WHERE ucr.UserID = %s
        """

        cursor.execute(query, (user_id,))
        
        # Fetch the result (a single user)
        usercompetition = cursor.fetchall()
    finally:
        # Always close the cursor and connection to free resources
        cursor.close()
        conn.close()
        
    return usercompetition

#fetch all the future competition by user_id
def get_future_competitions_by_userid(user_id):
    # Establish the database connection
    conn = get_db_connection()
    
    try:
        # Create a cursor with dictionary=True to return results as dictionaries
        cursor = conn.cursor(dictionary=True)
        
        # SQL query to get future competitions for the given user_id
        query = """
            SELECT c.*
            FROM Competitions c
            JOIN UserCompetitionRoles ucr ON c.CompetitionID = ucr.CompetitionID
            WHERE ucr.UserID = %s
        """
        cursor.execute(query, (user_id,))
        
        # Fetch the result (future competitions)
        future_competitions = cursor.fetchall()
    finally:
        # Always close the cursor and connection to free resources
        cursor.close()
        conn.close()
        
    return future_competitions

#get all competition assigned to the user
def get_events_assigned_by_userid(user_id):
    # Establish the database connection
    conn = get_db_connection()
    
    try:
        # Create a cursor with dictionary=True to return results as dictionaries
        cursor = conn.cursor(dictionary=True)
        # SQL query to get all events where the user is a CompetitionAdmin or CompetitionScrutineer
        query = '''
            SELECT 
                e.EventID, 
                e.EventName, 
                e.Description, 
                e.EventImage, 
                e.StartDate, 
                e.EndDate, 
                e.isPublic, 
                e.isFinalised, 
                c.CompetitionID, 
                c.Title AS Title, 
                ucr.Role AS Role
            FROM 
                UserCompetitionRoles ucr
            JOIN 
                Competitions c ON ucr.CompetitionID = c.CompetitionID
            JOIN 
                Events e ON c.CompetitionID = e.CompetitionID
            WHERE 
                ucr.UserID = %s 
                AND (ucr.Role = 'CompetitionAdmin' OR ucr.Role = 'CompetitionScrutineer')
                AND e.StartDate > CURRENT_DATE
            '''


        # Execute the query with the given user_id
        cursor.execute(query, (user_id,))
        result = cursor.fetchall()
        print(f"Query result: {result}")
    finally:
        # Always close the cursor and connection to free resources
        cursor.close()
        conn.close()
        
    return result

# get all the competitors for the assigned competitions
def get_competitors_for_assigned_competitions(user_id):
    conn = get_db_connection()
    
    
    # Create a cursor with dictionary=True to return results as dictionaries
    cursor = conn.cursor(dictionary=True)
    
    # SQL query to get all competitors for competitions assigned to the user
    query = '''
    SELECT 
        cmp.CompetitorID, 
        cmp.CompetitorName, 
        cmp.Description AS Description, 
        cmp.CompetitorImage, 
        cmp.CompetitionID, 
        comp.Title AS Title, 
        ucr.Role AS Role,
        e.StartDate
    FROM 
        UserCompetitionRoles ucr
    JOIN 
        Competitions comp ON ucr.CompetitionID = comp.CompetitionID
    JOIN 
        Competitors cmp ON comp.CompetitionID = cmp.CompetitionID
    JOIN 
        Events e ON e.CompetitionID = comp.CompetitionID
    WHERE 
        ucr.UserID = %s 
        AND (ucr.Role = 'CompetitionAdmin' OR ucr.Role = 'CompetitionScrutineer')
        AND e.StartDate > CURRENT_DATE
    '''


    # Execute the query with the given user_id
    cursor.execute(query, (user_id,))
        
    # Fetch the result (a single user)
    assigned_competitor = cursor.fetchall()
        
    return assigned_competitor
    
def get_event_by_id(event_id):
    # Establish the database connection
    conn = get_db_connection()
    
    try:
        # Create a cursor with dictionary=True to return results as dictionaries
        cursor = conn.cursor(dictionary=True)
         
        # Execute the query to fetch the user by UserID
        cursor.execute("SELECT * FROM Events WHERE EventID = %s", (event_id,))
        
        # Fetch the result (a single user)
        event = cursor.fetchone()
    finally:
        # Always close the cursor and connection to free resources
        cursor.close()
        conn.close()
        
    return event
    
def get_events_by_competition(competition_id,user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    query = """ 
    SELECT e.EventID, e.EventName, e.StartDate, e.EndDate, ucr.Role
    FROM Events e
    JOIN UserCompetitionRoles ucr ON e.CompetitionID = ucr.CompetitionID
    WHERE e.CompetitionID = %s 
      AND ucr.UserID = %s
    """

    cursor.execute(query, (competition_id, user_id,))
    events = cursor.fetchall()
    
    current_date = datetime.date.today()
    
    # Determine the status of each event
    for event in events:
        if event['EndDate'] < current_date:
            event['Status'] = 'Completed'
        elif event['StartDate'] <= current_date <= event['EndDate']:
            event['Status'] = 'Ongoing'
        else:
            event['Status'] = 'Upcoming'
    
    cursor.close()
    conn.close()
    
    return events
def event_insert():
# Establish the database connection
    conn = get_db_connection()
    
    try:
        # Create a cursor with dictionary=True to return results as dictionaries
        cursor = conn.cursor(dictionary=True)
        
        # Execute the query to fetch the user by UserID
        #cursor.execute("SELECT * FROM Events WHERE EventID = %s", (event_id,))
        
        # Fetch the result (a single user)
        event = cursor.fetchone()
    finally:
        # Always close the cursor and connection to free resources
        cursor.close()
        conn.close()
        
    return event

# Example function to create a new competitor (insert into database)
def create_new_competitor(competition_id, event_id, name, description, image):
    # SQL to insert new competitor into the database
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("""
        INSERT INTO Competitors (CompetitionID, EventID, CompetitorName, Description, CompetitorImage)
        VALUES (%s, %s, %s, %s, %s)
    """, (competition_id, event_id, name, description, image))
    connection.commit()
    cursor.close()
    connection.close()


# Example function to update an existing competitor
def update_competitor(competitor_id, name, description, image):
    connection = get_db_connection()
    cursor = connection.cursor()
    
    # Update query based on whether a new image is provided
    if image:
        cursor.execute("""
            UPDATE Competitors
            SET CompetitorName = %s, Description = %s, CompetitorImage = %s
            WHERE CompetitorID = %s
        """, (name, description, image, competitor_id))
    else:
        cursor.execute("""
            UPDATE Competitors
            SET CompetitorName = %s, Description = %s
            WHERE CompetitorID = %s
        """, (name, description, competitor_id))
    
    connection.commit()
    cursor.close()
    connection.close()


def search_competitors(competition_id, search_str):
    
    conn = get_db_connection()
    
    try:
        # Create a cursor with dictionary=True to return results as dictionaries
        cursor = conn.cursor(dictionary=True)
         
        # Execute the query to fetch the competitors
        query = '''
        SELECT 
            cmp.CompetitorID, 
            cmp.CompetitorName, 
            cmp.Description AS Description, 
            cmp.CompetitorImage, 
            cmp.CompetitionID, 
            comp.Title AS Title, 
            ucr.Role AS Role
        FROM 
            UserCompetitionRoles ucr
        JOIN 
            Competitions comp ON ucr.CompetitionID = comp.CompetitionID
        JOIN 
            Competitors cmp ON comp.CompetitionID = cmp.CompetitionID
        WHERE 
            ucr.CompetitionID = %s 
            AND (ucr.Role = 'CompetitionAdmin' OR ucr.Role = 'CompetitionScrutineer')
            AND (
                %s = '' OR 
                cmp.CompetitorName LIKE CONCAT('%%', %s, '%%') 
                OR cmp.Description LIKE CONCAT('%%', %s, '%%')
            )
        '''

        
        cursor.execute(query, (competition_id, search_str, search_str, search_str))

        # Fetch the results
        competitors = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
        
    return competitors



def get_competition_list():
    # Establish the database connection
    conn = get_db_connection()
    
    try:
        # Create a cursor with dictionary=True to return results as dictionaries
        cursor = conn.cursor(dictionary=True)
        
        # Execute the query to fetch the user by UserID
        cursor.execute('SELECT * FROM Competitions')
        
        # Fetch the result (a single user)
        competition = cursor.fetchall()
    finally:
        # Always close the cursor and connection to free resources
        cursor.close()
        conn.close()
        
    return competition

def get_competition_name_by_id(competition_id):
    # Establish the database connection
    conn = get_db_connection()
    
    try:
        # Create a cursor with dictionary=True to return results as dictionaries
        cursor = conn.cursor(dictionary=True)
        
        # Execute the query to fetch the user by UserID
        cursor.execute('SELECT Title FROM Competitions where CompetitionID=%s',(competition_id,))
        
        # Fetch the result (a single user)
        competition = cursor.fetchone()
    finally:
        # Always close the cursor and connection to free resources
        cursor.close()
        conn.close()
        
    return competition

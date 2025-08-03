-- Create the database
CREATE DATABASE IF NOT EXISTS comp_service_db;
USE comp_service_db;

-- Create Users table
CREATE TABLE Users (
    UserID INT AUTO_INCREMENT PRIMARY KEY,
    Username VARCHAR(50) UNIQUE NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    PasswordHash VARCHAR(255) NOT NULL,
    Location VARCHAR(50),
    UserImage VARCHAR(255),
    UserDescription VARCHAR(255),
    SiteRole ENUM('Voter', 'SiteHelper', 'SiteAdmin') NOT NULL DEFAULT 'Voter',
    IsActive BOOLEAN NOT NULL DEFAULT TRUE,
    IsSiteWideBanned BOOLEAN NOT NULL DEFAULT FALSE,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UpdatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Create Competitions table
CREATE TABLE Competitions (
    CompetitionID INT AUTO_INCREMENT PRIMARY KEY,
    Title VARCHAR(255) NOT NULL,
    Description TEXT NOT NULL, 
    IsPublic BOOLEAN DEFAULT FALSE,
    ResultFinalised BOOLEAN DEFAULT FALSE,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UpdatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    Color VARCHAR(50) DEFAULT '#000000',
    Font VARCHAR(50) DEFAULT 'Arial',
    BackgroundImage VARCHAR(255)
);

-- Create Events table
CREATE TABLE Events (
    EventID INT AUTO_INCREMENT PRIMARY KEY,
    CompetitionID INT NOT NULL,
    EventName VARCHAR(100) NOT NULL,
    Description TEXT NOT NULL,
    Categories TEXT NOT NULL,
    Location TEXT NOT NULL,
    EventImage VARCHAR(255),
    StartDate DATE NOT NULL,
    EndDate DATE NOT NULL,
    isPublic BOOLEAN DEFAULT FALSE,
    isFinalised BOOLEAN DEFAULT FALSE,
    WinnerID INT,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UpdatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (CompetitionID) REFERENCES Competitions(CompetitionID)
);

-- Create Competitors table with ON DELETE CASCADE
CREATE TABLE Competitors (
    CompetitorID INT AUTO_INCREMENT PRIMARY KEY,
    CompetitionID INT NOT NULL,
    EventID INT NOT NULL,
    CompetitorName VARCHAR(100) NOT NULL,
    Description TEXT NOT NULL,
    CompetitorImage VARCHAR(255),
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UpdatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (CompetitionID) REFERENCES Competitions(CompetitionID),
    FOREIGN KEY (EventID) REFERENCES Events(EventID) ON DELETE CASCADE -- Automatically delete competitors when an event is deleted
);

-- Create Votes table with ON DELETE CASCADE
CREATE TABLE Votes (
    VoteID INT AUTO_INCREMENT PRIMARY KEY,
    UserID INT NOT NULL,
    CompetitorID INT NOT NULL,
    EventID INT NOT NULL,
    IPAddress VARCHAR(45) NOT NULL,
    isValid BOOLEAN DEFAULT TRUE,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (UserID) REFERENCES Users(UserID),
    FOREIGN KEY (CompetitorID) REFERENCES Competitors(CompetitorID),
    FOREIGN KEY (EventID) REFERENCES Events(EventID) ON DELETE CASCADE -- Automatically delete votes when an event is deleted
);

-- Create UserCompetitionRoles table
CREATE TABLE UserCompetitionRoles (
    UserCompetitionRoleID INT AUTO_INCREMENT PRIMARY KEY,
    UserID INT NOT NULL,
    CompetitionID INT NOT NULL,
    Role ENUM('CompetitionAdmin', 'CompetitionScrutineer') NOT NULL,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UpdatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (UserID) REFERENCES Users(UserID),
    FOREIGN KEY (CompetitionID) REFERENCES Competitions(CompetitionID)
);

-- Create CompetitionApplications table
CREATE TABLE CompetitionApplications (
    ApplicationID INT AUTO_INCREMENT PRIMARY KEY,
    UserID INT NOT NULL,
    Name VARCHAR(100) NOT NULL,
    Description TEXT NOT NULL,
    Status ENUM('Pending', 'Approved', 'Declined') DEFAULT 'Pending',
    ApprovedByUserID INT,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UpdatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (UserID) REFERENCES Users(UserID),
    FOREIGN KEY (ApprovedByUserID) REFERENCES Users(UserID)
);

-- Create Bans table
CREATE TABLE Bans (
    BanID INT AUTO_INCREMENT PRIMARY KEY,
    BannedUserID INT NOT NULL,
    BanType ENUM('Site', 'Competition') NOT NULL,
    CompetitionID INT,
    Createdby INT NOT NULL,
    BanReason TEXT NOT NULL,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    RevokedAt TIMESTAMP NULL,
    FOREIGN KEY (BannedUserID) REFERENCES Users(UserID),
    FOREIGN KEY (CompetitionID) REFERENCES Competitions(CompetitionID),
    FOREIGN KEY (Createdby) REFERENCES Users(UserID)
);

-- Create BanAppeals table
CREATE TABLE BanAppeals (
    AppealID INT AUTO_INCREMENT PRIMARY KEY,
    BanID INT NOT NULL,
    AppealReason TEXT NOT NULL,
    Status ENUM('Pending', 'Approved', 'Rejected') DEFAULT 'Pending',
    ReviewedBy INT,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UpdatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (BanID) REFERENCES Bans(BanID),
    FOREIGN KEY (ReviewedBy) REFERENCES Users(UserID)
);

-- Create SupportRequests table
CREATE TABLE SupportRequests (
    RequestID INT AUTO_INCREMENT PRIMARY KEY,
    RequestUserID INT NOT NULL,
    Type ENUM('Account', 'Voting', 'Competition', 'Bug', 'Other') NOT NULL,
    Title VARCHAR(255) NOT NULL,
    Description TEXT NOT NULL,
    Status ENUM('New', 'Open', 'Resolved') DEFAULT 'New',
    AssignedTo INT,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UpdatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (RequestUserID) REFERENCES Users(UserID),
    FOREIGN KEY (AssignedTo) REFERENCES Users(UserID)
);

-- Create SupportMessages table
CREATE TABLE SupportMessages (
    MessageID INT AUTO_INCREMENT PRIMARY KEY,
    RequestID INT NOT NULL,
    SenderID INT NOT NULL,
    Content TEXT NOT NULL,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (RequestID) REFERENCES SupportRequests(RequestID),
    FOREIGN KEY (SenderID) REFERENCES Users(UserID)
);

-- Create Notifications table
CREATE TABLE Notifications (
    NotificationID INT AUTO_INCREMENT PRIMARY KEY,
    UserID INT NOT NULL,
    Content TEXT NOT NULL,
    IsRead BOOLEAN DEFAULT FALSE,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (UserID) REFERENCES Users(UserID)
);

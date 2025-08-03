-- 1. Users Table

INSERT INTO Users (Username, Email, FirstName, LastName, PasswordHash, Location, UserImage, UserDescription, SiteRole, IsActive, IsSiteWideBanned)
VALUES 
-- Specific roles
('t_voter', 'Alice.Smith@theta.com', 'Alice', 'Smith', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Aukland', 'user1.png', 'Avid tree climber', 'Voter', TRUE, FALSE),
('t_voter01', 'Bob.Johnson@theta.com', 'Bob', 'Johnson', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Wellington', 'user2.png', 'Plant lover', 'Voter', TRUE, FALSE),
('t_voter02', 'Charlie.Williams@theta.com', 'Charlie', 'Williams', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Chicago', 'user3.png', 'Nature enthusiast', 'Voter', TRUE, FALSE),
('t_sadmin', 'David.Brown@theta.com', 'David', 'Brown', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Christchurch', 'user4.png', 'Tree lover', 'SiteAdmin', TRUE, FALSE),
('t_sadmin01', 'Eve.Jones@theta.com', 'Eve', 'Jones', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Timaru', 'user5.png', 'Forestry expert', 'SiteAdmin', TRUE, FALSE),
('t_sadmin02', 'Frank.Garcia@theta.com', 'Frank', 'Garcia', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Gore', 'user6.png', 'Tree explorer', 'SiteAdmin', TRUE, FALSE),
('t_shelper', 'Grace.Martinez@theta.com', 'Grace', 'Martinez', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Ashburton', 'user7.png', 'Tree hugger', 'SiteHelper', TRUE, FALSE),
('t_shelper01', 'Henry.Rodriguez@theta.com', 'Henry', 'Rodriguez', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'San Diego', 'user8.png', 'Conservationist', 'SiteHelper', TRUE, FALSE),
('t_shelper02', 'Ivy.Lopez@theta.com', 'Ivy', 'Lopez', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Dallas', 'user9.png', 'Tree lover', 'SiteHelper', TRUE, FALSE),
-- General users
('user01', 'user01@theta.com', 'Kelly', 'Wilson', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Austin', 'user11.png', 'Nature enthusiast', 'Voter', TRUE, FALSE),
('user02', 'user02@theta.com', 'Liam', 'Anderson', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Jacksonville', 'user12.png', 'Tree admirer', 'Voter', TRUE, FALSE),
('user03', 'user03@theta.com', 'Mia', 'Thomas', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Fort Worth', 'user13.png', 'Forest protector', 'Voter', TRUE, FALSE),
('user04', 'user04@theta.com', 'Noah', 'Taylor', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Charlotte', 'user14.png', 'Green thumb', 'Voter', TRUE, FALSE),
('user05', 'user05@theta.com', 'Olivia', 'Moore', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Columbus', 'user15.png', 'Outdoor adventurer', 'Voter', TRUE, FALSE),
('user06', 'user06@theta.com', 'Paul', 'Harris', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Indianapolis', 'user16.png', 'Forest explorer', 'Voter', TRUE, FALSE),
('user07', 'user07@theta.com', 'Quinn', 'Clark', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'San Francisco', 'user17.png', 'Hiker and tree lover', 'Voter', TRUE, FALSE),
('user08', 'user08@theta.com', 'Ryan', 'Martinez', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Seattle', 'user18.png', 'Tree conservationist', 'Voter', TRUE, FALSE),
('user09', 'user09@theta.com', 'Sophia', 'Lee', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Denver', 'user19.png', 'Outdoor enthusiast', 'Voter', TRUE, FALSE),
('user10', 'user10@theta.com', 'Tyler', 'Walker', 'f04c1363790f5ef5d1692013730517a725016b00362571d3034017b7f8cf64b6', 'Washington', 'user10.png', 'Tree expert', 'Voter', TRUE, FALSE),

-- Developer's users
('john_doe', 'john@example.com', 'John', 'Doe', 'edc6fdf99a14c51ad23424eb4606050b647b4891acf0534a790a5d0ef2ef7096', 'New York', 'john.jpg', 'Tree enthusiast', 'Voter', TRUE, FALSE),
('jane_smith', 'jane@example.com', 'Jane', 'Smith', 'edc6fdf99a14c51ad23424eb4606050b647b4891acf0534a790a5d0ef2ef7096', 'Los Angeles', 'jane.jpg', 'Nature photographer', 'SiteAdmin', TRUE, FALSE),
('peter_parker', 'peter@example.com', 'Peter', 'Parker', 'edc6fdf99a14c51ad23424eb4606050b647b4891acf0534a790a5d0ef2ef7096', 'Queens', 'peter.jpg', 'Spider lover', 'Voter', TRUE, FALSE),
('mary_jane', 'mary@example.com', 'Mary', 'Jane', 'edc6fdf99a14c51ad23424eb4606050b647b4891acf0534a790a5d0ef2ef7096', 'Brooklyn', 'mary.jpg', 'Tree lover', 'SiteHelper', TRUE, FALSE),
('clark_kent', 'clark@example.com', 'Clark', 'Kent', 'edc6fdf99a14c51ad23424eb4606050b647b4891acf0534a790a5d0ef2ef7096', 'Metropolis', 'clark.jpg', 'Journalist', 'Voter', TRUE, FALSE),
('bruce_wayne', 'bruce@example.com', 'Bruce', 'Wayne', 'edc6fdf99a14c51ad23424eb4606050b647b4891acf0534a790a5d0ef2ef7096', 'Gotham', 'bruce.jpg', 'Philanthropist', 'Voter', TRUE, FALSE),
('diana_prince', 'diana@example.com', 'Diana', 'Prince', 'edc6fdf99a14c51ad23424eb4606050b647b4891acf0534a790a5d0ef2ef7096', 'Themyscira', 'diana.jpg', 'Warrior', 'Voter', TRUE, FALSE),
('tony_stark', 'tony@example.com', 'Tony', 'Stark', 'edc6fdf99a14c51ad23424eb4606050b647b4891acf0534a790a5d0ef2ef7096', 'Malibu', 'tony.jpg', 'Inventor', 'SiteAdmin', TRUE, FALSE),
('steve_rogers', 'steve@example.com', 'Steve', 'Rogers', 'edc6fdf99a14c51ad23424eb4606050b647b4891acf0534a790a5d0ef2ef7096', 'Brooklyn', 'steve.jpg', 'Super soldier', 'Voter', TRUE, FALSE),
('natasha_romanoff', 'natasha@example.com', 'Natasha', 'Romanoff', 'edc6fdf99a14c51ad23424eb4606050b647b4891acf0534a790a5d0ef2ef7096', 'Moscow', 'natasha.jpg', 'Spy', 'SiteHelper', TRUE, FALSE)
;
-- 'edc6fdf99a14c51ad23424eb4606050b647b4891acf0534a790a5d0ef2ef7096', 'New York', 'image1.jpg', 'Just a regular user', 'Voter', TRUE, FALSE),

-- 2. Competitions Table
INSERT INTO Competitions (Title, Description, IsPublic, ResultFinalised)
VALUES  
('Tree of the year', 'Rooted in tradition, growing with excellence – welcome to the Tree of the Year awards! This esteemed competition celebrates the natural wonders that provide shade, shelter, and inspiration. From ancient giants to resilient saplings, we recognize the vital role trees play in our ecosystem and daily lives. Join us as we explore the unique characteristics, ecological significance, and captivating stories behind our arboreal nominees. Get ready to branch out and discover the most remarkable tree of the year!', TRUE, FALSE),
('Flower of the year', "In full bloom and bursting with beauty, the Flower of the Year awards are here! This vibrant competition showcases the stunning colors, delicate petals, and intoxicating scents of the world's most captivating flowers. From exotic orchids to resilient wildflowers, we're searching for the ultimate botanical superstar. Join us on a journey through gardens, meadows, and forests, and discover the flower that will captivate hearts and inspire admiration.", TRUE, FALSE);


-- 3. Events Table
INSERT INTO Events (CompetitionID, EventName, Description, Categories, Location, EventImage, StartDate, EndDate, isPublic, isFinalised, WinnerID)
VALUES 

-- Tree
(1, 'Heritage Tree of the Year 2023', "Honoring a tree with historical significance.", 'Preliminary', 'Plant', 'Tree_2023.jpg', '2023-10-01', '2023-11-01', TRUE, TRUE, 5),
(1, 'Environmental Tree of the Year 2024', "Recognizing a tree's ecological impact.", 'Preliminary', 'Plant', 'Tree_2024.jpg', '2024-10-01', '2024-12-01', TRUE, FALSE, NULL),
(1, 'Community Tree of the Year 2025', "Celebrating a tree's role in community gathering.", 'Preliminary', 'Plant', 'Tree_2025.jpg', '2025-10-01', '2025-12-01', FALSE, FALSE, NULL),
-- Flower
(2, 'Cut Flower of the Year 2023', "Honoring a flower popular in arrangements.", 'Preliminary', 'Plant', 'Flower_2023.jpg', '2023-10-01', '2023-11-01', TRUE, TRUE, 27),
(2, 'Wildflower of the Year 2024', 'Celebrating a flower growing naturally.', 'Preliminary', 'Plant', 'Flower_2024.jpg', '2024-10-01', '2024-12-01', TRUE, FALSE, NULL),
(2, 'Hybrid Flower of the Year 2025', 'Recognizing innovative breeding.', 'Preliminary', 'Plant', 'Flower_2025.jpg', '2025-10-01', '2025-12-01', FALSE, FALSE, NULL);

-- 4. UserCompetitionRoles Table
INSERT INTO UserCompetitionRoles (UserID, CompetitionID, Role)
VALUES 
(10, 1, 'CompetitionAdmin'),
(11, 1, 'CompetitionScrutineer'),
(12, 2, 'CompetitionAdmin'),
(13, 2, 'CompetitionScrutineer');


-- 5. Competitors Table
INSERT INTO Competitors (CompetitionID, EventID, CompetitorName, Description, CompetitorImage)
VALUES 
-- Tree
(1, 1, 'Oak Tree', 'A symbol of strength and longevity, renowned for its sturdy branches.', 'tree_image_1.jpg'),
(1, 1, 'Pine Tree', 'Evergreen and fragrant, prized for its timber and aesthetic value.', 'tree_image_2.jpg'),
(1, 1, 'Maple Tree', 'Known for its vibrant autumn colors and distinctive leaf shape.', 'tree_image_3.jpg'),
(1, 1, 'Cherry Blossom', 'Famous for its stunning flowers, symbolizing beauty and impermanence.', 'tree_image_4.jpg'),
(1, 1, 'Walnut Tree', 'Valued for its rich wood and nutritious nuts.', 'tree_image_5.jpg'),
(1, 1, 'Cedar Tree', 'Aromatic and durable, used in construction and furniture-making.', 'tree_image_6.jpg'),
(1, 1, 'Cypress Tree', 'Evergreen and conical, often used in landscaping.', 'tree_image_7.jpg'),
(1, 1, 'Birch Tree', 'Recognized by its white bark and slender branches.', 'tree_image_8.jpg'),
(1, 1, 'Ash Tree', 'Strong and flexible, used in tool handles and sports equipment.', 'tree_image_9.jpg'),
(1, 1, 'Teak Tree', 'Prized for its durable and water-resistant wood.', 'tree_image_10.jpg'),
(1, 1, 'Mahogany Tree', 'Valued for its rich, reddish-brown wood and beautiful grain.', 'tree_image_11.jpg'),
(1, 1, 'Eucalyptus Tree', 'Known for its refreshing scent and medicinal properties.', 'tree_image_12.jpg'),
(1, 1, 'Spruce Tree', 'Evergreen and conical, often used as Christmas trees.', 'tree_image_13.jpg'),
(1, 1, 'Fir Tree', 'Prized for its fragrant needles and durable wood.', 'tree_image_14.jpg'),
(1, 1, 'Elm Tree', 'Strong and adaptable, often used in urban landscaping.', 'tree_image_15.jpg'),
(1, 1, 'Ginkgo Tree', 'Ancient and distinctive, known for its fan-shaped leaves.', 'tree_image_16.jpg'),
(1, 1, 'Redwood Tree', 'Tallest tree species, renowned for its majestic height.', 'tree_image_17.jpg'),
(1, 1, 'Sycamore Tree', 'Recognized by its mottled bark and broad canopy.', 'tree_image_18.jpg'),
(1, 1, 'Hazel Tree', 'Prized for its flexible branches and edible nuts.', 'tree_image_19.jpg'),
(1, 1, 'Beech Tree', 'Strong and durable, used in furniture-making and tool handles.', 'tree_image_20.jpg'),

(1, 2, 'Oak Tree', 'A symbol of strength and longevity, renowned for its sturdy branches.', 'tree_image_1.jpg'),
(1, 2, 'Pine Tree', 'Evergreen and fragrant, prized for its timber and aesthetic value.', 'tree_image_2.jpg'),
(1, 2, 'Maple Tree', 'Known for its vibrant autumn colors and distinctive leaf shape.', 'tree_image_3.jpg'),
(1, 2, 'Cherry Blossom', 'Famous for its stunning flowers, symbolizing beauty and impermanence.', 'tree_image_4.jpg'),
(1, 2, 'Walnut Tree', 'Valued for its rich wood and nutritious nuts.', 'tree_image_5.jpg'),
(1, 2, 'Cedar Tree', 'Aromatic and durable, used in construction and furniture-making.', 'tree_image_6.jpg'),
(1, 2, 'Cypress Tree', 'Evergreen and conical, often used in landscaping.', 'tree_image_7.jpg'),
(1, 2, 'Birch Tree', 'Recognized by its white bark and slender branches.', 'tree_image_8.jpg'),
(1, 2, 'Ash Tree', 'Strong and flexible, used in tool handles and sports equipment.', 'tree_image_9.jpg'),
(1, 2, 'Teak Tree', 'Prized for its durable and water-resistant wood.', 'tree_image_10.jpg'),
(1, 2, 'Mahogany Tree', 'Valued for its rich, reddish-brown wood and beautiful grain.', 'tree_image_11.jpg'),
(1, 2, 'Eucalyptus Tree', 'Known for its refreshing scent and medicinal properties.', 'tree_image_12.jpg'),
(1, 2, 'Spruce Tree', 'Evergreen and conical, often used as Christmas trees.', 'tree_image_13.jpg'),
(1, 2, 'Fir Tree', 'Prized for its fragrant needles and durable wood.', 'tree_image_14.jpg'),
(1, 2, 'Elm Tree', 'Strong and adaptable, often used in urban landscaping.', 'tree_image_15.jpg'),
(1, 2, 'Ginkgo Tree', 'Ancient and distinctive, known for its fan-shaped leaves.', 'tree_image_16.jpg'),
(1, 2, 'Redwood Tree', 'Tallest tree species, renowned for its majestic height.', 'tree_image_17.jpg'),
(1, 2, 'Sycamore Tree', 'Recognized by its mottled bark and broad canopy.', 'tree_image_18.jpg'),
(1, 2, 'Hazel Tree', 'Prized for its flexible branches and edible nuts.', 'tree_image_19.jpg'),
(1, 2, 'Beech Tree', 'Strong and durable, used in furniture-making and tool handles.', 'tree_image_20.jpg'),

-- Flower
(2, 4, 'Rose', 'The ultimate symbol of love and romance, prized for its beauty and fragrance.', 'flower_image_1.jpg'),
(2, 4, 'Tulip', 'Vibrant and cup-shaped, representing perfect love and passion.', 'flower_image_2.jpg'),
(2, 4, 'Daisy', 'Innocent and cheerful, symbolizing new beginnings and purity.', 'flower_image_3.jpg'),
(2, 4, 'Lily', 'Elegant and refined, representing innocence, purity, and beauty.', 'flower_image_4.jpg'),
(2, 4, 'Sunflower', 'Bright and radiant, symbolizing warmth, happiness, and loyalty.', 'flower_image_5.jpg'),
(2, 4, 'Violet', 'Delicate and charming, representing modesty, humility, and creativity.', 'flower_image_6.jpg'),
(2, 4, 'Orchid', 'Exotic and sophisticated, prized for its unique beauty and fragrance.', 'flower_image_7.jpg'),
(2, 4, 'Carnation', 'Long-lasting and fragrant, symbolizing love, admiration, and distinction.', 'flower_image_8.jpg'),
(2, 4, 'Poppy', 'Vibrant and delicate, representing imagination, creativity, and beauty.', 'flower_image_9.jpg'),
(2, 4, 'Jasmine', 'Fragrant and sensual, symbolizing love, romance, and intimacy.', 'flower_image_10.jpg'),
(2, 4, 'Dahlia', 'Showy and elegant, representing dignity, elegance, and sophistication.', 'flower_image_11.jpg'),
(2, 4, 'Peony', 'Lush and romantic, symbolizing good fortune, prosperity, and happy marriage.', 'flower_image_12.jpg'),
(2, 4, 'Hydrangea', 'Big and beautiful, representing heartfelt emotions and devotion.', 'flower_image_13.jpg'),
(2, 4, 'Gerbera', 'Bright and cheerful, symbolizing happiness, innocence, and purity.', 'flower_image_14.jpg'),
(2, 4, 'Chrysanthemum', 'Long-lasting and fragrant, representing longevity, honor, and loyalty.', 'flower_image_15.jpg'),
(2, 4, 'Lavender', 'Calming and soothing, symbolizing peace, serenity, and devotion.', 'flower_image_16.jpg'),
(2, 4, 'Snapdragon', 'Colorful and playful, representing strength, courage, and creativity.', 'flower_image_17.jpg'),
(2, 4, 'Marigold', 'Vibrant and warm, symbolizing creativity, imagination, and positivity.', 'flower_image_18.jpg'),
(2, 4, 'Zinnia', 'Diverse and exotic, representing friendship, love, and appreciation.', 'flower_image_19.jpg'),
(2, 4, 'Calla Lily', 'Elegant and sophisticated, symbolizing beauty, elegance, and refinement.', 'flower_image_20.jpg'),

(2, 5, 'Rose', 'The ultimate symbol of love and romance, prized for its beauty and fragrance.', 'flower_image_1.jpg'),
(2, 5, 'Tulip', 'Vibrant and cup-shaped, representing perfect love and passion.', 'flower_image_2.jpg'),
(2, 5, 'Daisy', 'Innocent and cheerful, symbolizing new beginnings and purity.', 'flower_image_3.jpg'),
(2, 5, 'Lily', 'Elegant and refined, representing innocence, purity, and beauty.', 'flower_image_4.jpg'),
(2, 5, 'Sunflower', 'Bright and radiant, symbolizing warmth, happiness, and loyalty.', 'flower_image_5.jpg'),
(2, 5, 'Violet', 'Delicate and charming, representing modesty, humility, and creativity.', 'flower_image_6.jpg'),
(2, 5, 'Orchid', 'Exotic and sophisticated, prized for its unique beauty and fragrance.', 'flower_image_7.jpg'),
(2, 5, 'Carnation', 'Long-lasting and fragrant, symbolizing love, admiration, and distinction.', 'flower_image_8.jpg'),
(2, 5, 'Poppy', 'Vibrant and delicate, representing imagination, creativity, and beauty.', 'flower_image_9.jpg'),
(2, 5, 'Jasmine', 'Fragrant and sensual, symbolizing love, romance, and intimacy.', 'flower_image_10.jpg'),
(2, 5, 'Dahlia', 'Showy and elegant, representing dignity, elegance, and sophistication.', 'flower_image_11.jpg'),
(2, 5, 'Peony', 'Lush and romantic, symbolizing good fortune, prosperity, and happy marriage.', 'flower_image_12.jpg'),
(2, 5, 'Hydrangea', 'Big and beautiful, representing heartfelt emotions and devotion.', 'flower_image_13.jpg'),
(2, 5, 'Gerbera', 'Bright and cheerful, symbolizing happiness, innocence, and purity.', 'flower_image_14.jpg'),
(2, 5, 'Chrysanthemum', 'Long-lasting and fragrant, representing longevity, honor, and loyalty.', 'flower_image_15.jpg'),
(2, 5, 'Lavender', 'Calming and soothing, symbolizing peace, serenity, and devotion.', 'flower_image_16.jpg'),
(2, 5, 'Snapdragon', 'Colorful and playful, representing strength, courage, and creativity.', 'flower_image_17.jpg'),
(2, 5, 'Marigold', 'Vibrant and warm, symbolizing creativity, imagination, and positivity.', 'flower_image_18.jpg'),
(2, 5, 'Zinnia', 'Diverse and exotic, representing friendship, love, and appreciation.', 'flower_image_19.jpg'),
(2, 5, 'Calla Lily', 'Elegant and sophisticated, symbolizing beauty, elegance, and refinement.', 'flower_image_20.jpg');

-- 6. Votes Table
INSERT INTO Votes (UserID, CompetitorID, EventID, IPAddress, isValid)
VALUES 
-- Tree 2023
(10, 10, 1, '192.168.1.10', TRUE),
(11, 1, 1, '192.168.1.1', TRUE),
(12, 2, 1, '192.168.1.2', TRUE),
(13, 3, 1, '192.168.1.3', TRUE),
(14, 5, 1, '192.168.1.4', TRUE),
(15, 5, 1, '192.168.1.5', TRUE),
(16, 6, 1, '192.168.1.6', TRUE),
(17, 5, 1, '192.168.1.7', TRUE),
(18, 8, 1, '192.168.1.8', TRUE),
(19, 9, 1, '192.168.1.9', TRUE),
(1, 5, 1, '192.168.1.19', TRUE),
(13, 5, 1, '192.168.1.17', TRUE),
(14, 5, 1, '192.168.1.21', TRUE),
-- Tree 2024
(10, 20, 2, '192.168.2.10', TRUE),
(11, 11, 2, '192.168.2.1', TRUE),
(12, 12, 2, '192.168.2.1', TRUE),
(13, 13, 2, '192.168.2.1', TRUE),
(14, 14, 2, '192.168.2.1', TRUE),
(15, 15, 2, '192.168.2.5', TRUE),
(16, 16, 2, '192.168.2.6', TRUE),
(17, 17, 2, '192.168.2.7', TRUE),
(18, 18, 2, '192.168.2.8', TRUE),
(19, 19, 2, '192.168.2.9', TRUE),
-- Flower 2023
(10, 30, 4, '192.168.3.10', TRUE),
(11, 21, 4, '192.168.3.1', TRUE),
(12, 22, 4, '192.168.3.2', TRUE),
(13, 23, 4, '192.168.3.3', TRUE),
(14, 24, 4, '192.168.3.4', TRUE),
(15, 25, 4, '192.168.3.5', TRUE),
(16, 26, 4, '192.168.3.6', TRUE),
(17, 27, 4, '192.168.3.7', TRUE),
(18, 28, 4, '192.168.3.8', TRUE),
(19, 29, 4, '192.168.3.9', TRUE),
(9, 27, 4, '192.168.3.17', TRUE),
(7, 27, 4, '192.168.3.37', TRUE),
(8, 27, 4, '192.168.3.72', TRUE),
(1, 27, 4, '192.168.3.79', TRUE),
(5, 27, 4, '192.168.3.83', TRUE),
(3, 27, 4, '192.168.3.41', TRUE),
-- Flower 2024
(10, 40, 5, '192.168.4.10', TRUE),
(11, 31, 5, '192.168.4.1', TRUE),
(12, 32, 5, '192.168.4.2', TRUE),
(13, 33, 5, '192.168.4.3', TRUE),
(14, 34, 5, '192.168.4.3', TRUE),
(15, 35, 5, '192.168.4.3', TRUE),
(16, 36, 5, '192.168.4.6', TRUE),
(17, 37, 5, '192.168.4.8', TRUE),
(18, 38, 5, '192.168.4.8', TRUE),
(19, 39, 5, '192.168.4.9', TRUE);

-- 7. CompetitionApplications Table
INSERT INTO CompetitionApplications (UserID, Name, Description, Status, ApprovedByUserID)
VALUES 
(1, 'Rock of the Year', "Recognizing a remarkable rock formation or discovery, highlighting its scientific significance, unique features, or contribution to our understanding of Earth's history.", 'Pending', NULL),
(2, 'Lawn of the Year', 'Celebrating exceptional lawn maintenance, design, and sustainability in residential or commercial settings, considering factors like environmental impact and community benefit.', 'Pending', NULL),
(3, 'Lake of the Year', 'Awarded to a lake demonstrating outstanding ecological preservation or tourism initiatives, promoting conservation, recreation, and community engagement.', 'Pending', NULL),
(4, 'Waterfall of the Year', "Honoring a breathtaking waterfall for its natural beauty, adventure opportunities, or unique features, inspiring exploration and appreciation for the world's natural wonders.", 'Declined', 2)
;

-- 8. Bans Table
INSERT INTO Bans (BannedUserID, BanType, CompetitionID, Createdby, BanReason, RevokedAt)
VALUES 
(11, 'Site', NULL, 1, 'Violation of competition rules', NULL),
(12, 'Competition', 2, 13, 'Unethical voting', NULL),
(13, 'Competition', 2, 11, 'Multiple accounts', NULL),
(14, 'Site', NULL, 1, 'Spamming', NULL),
(15, 'Competition', 1, 13, 'Inappropriate behavior', NULL),
(16, 'Site', NULL, 2, 'Hate speech', NULL),
(17, 'Competition', 1, 11, 'Bot voting', NULL),
(18, 'Competition', 2, 13, 'Cheating', NULL),
(19, 'Competition', 2, 11, 'Plagiarism', NULL),
(10, 'Site', NULL, 1, 'Harassment', NULL);

-- 9. BanAppeals Table
INSERT INTO BanAppeals (BanID, AppealReason, Status, ReviewedBy)
VALUES 
(1, 'I was falsely accused.', 'Pending', NULL),
(2, 'It was a misunderstanding.', 'Approved', 2),
(3, 'I didn’t know the rules.', 'Rejected', 1),
(4, 'I apologize for my actions.', 'Pending', NULL),
(5, 'I was wrongly banned.', 'Rejected', 2),
(6, 'Please reconsider my ban.', 'Approved', 3),
(7, 'It was an accident.', 'Pending', NULL),
(8, 'I wasn’t cheating.', 'Rejected', 1),
(9, 'I’m sorry, won’t happen again.', 'Approved', 3),
(10, 'I was banned without reason.', 'Rejected', 2);

-- 10. SupportRequests Table
INSERT INTO SupportRequests (RequestUserID, Type, Title, Description, Status, AssignedTo)
VALUES 
(1, 'Account', 'Issue with login', 'Cannot log into my account', 'New', NULL),
(2, 'Voting', 'Vote not counted', 'My vote didn’t register', 'Open', 1),
(3, 'Competition', 'Disqualified unfairly', 'I was disqualified for no reason', 'Resolved', 2),
(4, 'Bug', 'Website glitch', 'Site is not loading properly', 'New', NULL),
(5, 'Other', 'Feedback', 'I love this competition platform', 'Open', 3),
(6, 'Account', 'Change email', 'I need to update my email address', 'Resolved', 2),
(7, 'Voting', 'Vote issue', 'Votes are not being recorded', 'New', NULL),
(8, 'Competition', 'Wrong winner', 'The wrong competitor was declared the winner', 'Resolved', 3),
(9, 'Bug', 'Broken link', 'The link to the competition is broken', 'Open', 1),
(10, 'Other', 'Suggestion', 'Add more categories', 'New', NULL);

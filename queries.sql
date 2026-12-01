
CREATE TABLE Player (
    player_id INT PRIMARY KEY,
    player_name VARCHAR(20)
);
CREATE TABLE Scores (
    SCORE_id INT PRIMARY KEY,
    SCORE INT
);
INSERT INTO Player VALUES
(1, 'SAHASRA'),
(2, 'RAJ'),
(3, 'RAMESH'),
(4, 'HAIRESSH'),
(5, 'NIKESH');
INSERT INTO Scores VALUES
(3, 40),
(4, 50),
(5, 60),
(6, 70),
(7, 80);
SELECT Player.player_id,
       Player.player_name,
       Scores.SCORE
FROM Player INNER JOIN Scores
ON Player.player_id = Scores.SCORE_id;
SELECT Player.player_id,
       Player.player_name,
       Scores.SCORE
FROM Player RIGHT OUTER JOIN Scores ON Player.player_id = Scores.SCORE_id;
SELECT Player.player_id,
       Player.player_name,
       Scores.SCORE
FROM Player LEFT OUTER JOIN Scores ON Player.player_id = Scores.SCORE_id;
SELECT Player.player_id,
       Player.player_name,
       Scores.SCORE
FROM Player FULL OUTER JOIN Scores ON Player.player_id = Scores.SCORE_id;

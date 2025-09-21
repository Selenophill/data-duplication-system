
CREATE DATABASE IF NOT EXISTS ddas_db;


USE ddas_db;

CREATE TABLE IF NOT EXISTS download_log (
    id INT PRIMARY KEY AUTO_INCREMENT,
    file_name VARCHAR(255) NOT NULL,
    file_size BIGINT NOT NULL,
    file_hash VARCHAR(64) NOT NULL UNIQUE,
    download_timestamp DATETIME NOT NULL,
    file_path VARCHAR(255) NOT NULL,
    INDEX idx_file_size (file_size),
    INDEX idx_file_hash (file_hash)
);
DESCRIBE download_log;
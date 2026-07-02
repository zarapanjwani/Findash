-- FinDash Pro Database Schema
-- For XAMPP MySQL/MariaDB
-- Import this file via phpMyAdmin

-- Create Database
CREATE DATABASE IF NOT EXISTS findash_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE findash_db;

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at DATETIME NOT NULL,
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Transactions Table
CREATE TABLE IF NOT EXISTS transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    type ENUM('income', 'expense') NOT NULL,
    category VARCHAR(100) NOT NULL,
    amount DECIMAL(15, 2) NOT NULL,
    description TEXT,
    date DATE NOT NULL,
    created_at DATETIME NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_date (user_id, date),
    INDEX idx_user_type (user_id, type),
    INDEX idx_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Budgets Table
CREATE TABLE IF NOT EXISTS budgets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    category VARCHAR(100) NOT NULL,
    budget_amount DECIMAL(15, 2) NOT NULL,
    month INT NOT NULL,
    year INT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_budget (user_id, category, month, year),
    INDEX idx_user_period (user_id, month, year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Goals Table
CREATE TABLE IF NOT EXISTS goals (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(200) NOT NULL,
    target_amount DECIMAL(15, 2) NOT NULL,
    current_amount DECIMAL(15, 2) NOT NULL DEFAULT 0,
    target_date DATE NOT NULL,
    description TEXT,
    progress DECIMAL(5, 2) NOT NULL DEFAULT 0,
    status ENUM('active', 'completed', 'cancelled') NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_status (user_id, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insert Sample User (Password: test123 - hashed)
INSERT INTO users (name, email, password, created_at) VALUES
('Demo User', 'demo@gmail.com', '8417819590629655097', NOW());

-- Insert Sample Transactions for Demo User
INSERT INTO transactions (user_id, type, category, amount, description, date, created_at) VALUES
(1, 'income', 'Salary', 50000.00, 'Monthly salary', CURDATE() - INTERVAL 5 DAY, NOW()),
(1, 'expense', 'Food', 5000.00, 'Groceries and dining', CURDATE() - INTERVAL 4 DAY, NOW()),
(1, 'expense', 'Transport', 2000.00, 'Fuel and maintenance', CURDATE() - INTERVAL 3 DAY, NOW()),
(1, 'expense', 'Entertainment', 1500.00, 'Movies and subscriptions', CURDATE() - INTERVAL 2 DAY, NOW()),
(1, 'income', 'Freelance', 10000.00, 'Website project', CURDATE() - INTERVAL 1 DAY, NOW());

-- Insert Sample Budgets for Demo User
INSERT INTO budgets (user_id, category, budget_amount, month, year) VALUES
(1, 'Food', 8000.00, MONTH(CURDATE()), YEAR(CURDATE())),
(1, 'Transport', 5000.00, MONTH(CURDATE()), YEAR(CURDATE())),
(1, 'Entertainment', 3000.00, MONTH(CURDATE()), YEAR(CURDATE())),
(1, 'Shopping', 5000.00, MONTH(CURDATE()), YEAR(CURDATE()));

-- Insert Sample Goal for Demo User
INSERT INTO goals (user_id, name, target_amount, current_amount, target_date, description, progress, status, created_at) VALUES
(1, 'Emergency Fund', 100000.00, 25000.00, CURDATE() + INTERVAL 12 MONTH, 'Build 6 months emergency fund', 25.00, 'active', NOW()),
(1, 'New Laptop', 80000.00, 15000.00, CURDATE() + INTERVAL 6 MONTH, 'Save for MacBook Pro', 18.75, 'active', NOW());

-- Display Success Message
SELECT 'Database created successfully!' AS status;
SELECT CONCAT('Sample user email: demo@gmail.com, password: test123') AS login_credentials;
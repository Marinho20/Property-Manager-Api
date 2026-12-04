CREATE TABLE IF NOT EXISTS utility_bills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    property_id INT NOT NULL,
    type ENUM('WATER', 'ELECTRICITY', 'GAS', 'INTERNET') NOT NULL,
    total_amount DECIMAL(8, 2) NOT NULL,
    reference_month DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (property_id) REFERENCES properties(id)
);
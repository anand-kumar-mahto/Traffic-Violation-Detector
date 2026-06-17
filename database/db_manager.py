"""
Database Manager Module
Handles vehicle registration and violation records
"""
import sqlite3
from pathlib import Path
from datetime import datetime

from utils.config import DATABASE_CONFIG


class DatabaseManager:
    """
    SQLite database manager for vehicles and violations
    """
    
    def __init__(self, db_path=None):
        """
        Initialize database
        
        Args:
            db_path: Path to database file (None = use config)
        """
        self.db_path = db_path or DATABASE_CONFIG['path']
        self.conn = None
        self.cursor = None
        
        if DATABASE_CONFIG.get('auto_create', True):
            self.connect()
            self.create_tables()
    
    def connect(self):
        """Connect to database"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.cursor = self.conn.cursor()
            print(f"  ✓ Connected to database: {self.db_path}")
        except Exception as e:
            print(f"  ✗ Database connection error: {e}")
            raise
    
    def create_tables(self):
        """Create database tables if they don't exist"""
        # Vehicles table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS vehicles (
                plate TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                address TEXT,
                phone TEXT,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Violations table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS violations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plate TEXT,
                violation_type TEXT NOT NULL,
                timestamp DATETIME NOT NULL,
                image_path TEXT,
                fine_amount REAL,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (plate) REFERENCES vehicles(plate)
            )
        ''')
        
        self.conn.commit()
        print("  ✓ Database tables created/verified")
    
    def add_vehicle(self, plate, name, address=None, phone=None, email=None):
        """
        Add vehicle to database
        
        Args:
            plate: License plate number
            name: Owner name
            address: Owner address
            phone: Phone number
            email: Email address
        """
        try:
            self.cursor.execute('''
                INSERT OR REPLACE INTO vehicles (plate, name, address, phone, email)
                VALUES (?, ?, ?, ?, ?)
            ''', (plate.strip(), name.strip(), address, phone, email))
            
            self.conn.commit()
            print(f"✓ Vehicle {plate} added/updated successfully")
            return True
            
        except Exception as e:
            print(f"✗ Error adding vehicle: {e}")
            self.conn.rollback()
            return False
    
    def get_vehicle(self, plate):
        """
        Get vehicle by plate number
        
        Args:
            plate: License plate number
            
        Returns:
            vehicle: Tuple (plate, name, address, phone, email) or None
        """
        try:
            self.cursor.execute('''
                SELECT plate, name, address, phone, email 
                FROM vehicles 
                WHERE plate = ?
            ''', (plate.strip(),))
            
            return self.cursor.fetchone()
            
        except Exception as e:
            print(f"✗ Error fetching vehicle: {e}")
            return None
    
    def get_all_vehicles(self):
        """Get all vehicles"""
        try:
            self.cursor.execute('SELECT * FROM vehicles')
            return self.cursor.fetchall()
        except Exception as e:
            print(f"✗ Error fetching vehicles: {e}")
            return []
    
    def add_violation(self, plate, violation_type, timestamp, image_path=None, 
                     fine_amount=None, status='pending'):
        """
        Add violation record
        
        Args:
            plate: License plate number
            violation_type: Type of violation
            timestamp: Violation timestamp
            image_path: Path to violation image
            fine_amount: Fine amount
            status: Violation status
        """
        try:
            self.cursor.execute('''
                INSERT INTO violations (plate, violation_type, timestamp, 
                                       image_path, fine_amount, status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (plate.strip(), violation_type, timestamp, image_path, 
                  fine_amount, status))
            
            self.conn.commit()
            return True
            
        except Exception as e:
            print(f"✗ Error adding violation: {e}")
            self.conn.rollback()
            return False
    
    def get_violations(self, plate=None, status=None, limit=100):
        """
        Get violations
        
        Args:
            plate: Filter by plate (optional)
            status: Filter by status (optional)
            limit: Max results
            
        Returns:
            violations: List of violation records
        """
        try:
            query = 'SELECT * FROM violations WHERE 1=1'
            params = []
            
            if plate:
                query += ' AND plate = ?'
                params.append(plate.strip())
            
            if status:
                query += ' AND status = ?'
                params.append(status)
            
            query += f' ORDER BY timestamp DESC LIMIT {limit}'
            
            self.cursor.execute(query, params)
            return self.cursor.fetchall()
            
        except Exception as e:
            print(f"✗ Error fetching violations: {e}")
            return []
    
    def update_violation_status(self, violation_id, status):
        """Update violation status"""
        try:
            self.cursor.execute('''
                UPDATE violations 
                SET status = ? 
                WHERE id = ?
            ''', (status, violation_id))
            
            self.conn.commit()
            return True
            
        except Exception as e:
            print(f"✗ Error updating violation: {e}")
            self.conn.rollback()
            return False
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print("  ✓ Database connection closed")
    
    def __del__(self):
        """Destructor"""
        self.close()

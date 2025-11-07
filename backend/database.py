import sqlite3
import json
import os
from typing import List, Dict, Optional
from datetime import datetime

# Database configuration
DB_PATH = os.path.join(os.path.dirname(__file__), 'orders.db')
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema.sql')


class Database:
    """Database handler for Orders management"""

    def __init__(self, db_path: str = DB_PATH):
        """Initialize database connection"""
        self.db_path = db_path
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        """Get a database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        return conn

    def init_db(self):
        """Initialize database with schema"""
        if not os.path.exists(SCHEMA_PATH):
            raise FileNotFoundError(f"Schema file not found: {SCHEMA_PATH}")

        with open(SCHEMA_PATH, 'r') as f:
            schema = f.read()

        conn = self.get_connection()
        try:
            conn.executescript(schema)
            conn.commit()
            print(f"Database initialized at: {self.db_path}")
        finally:
            conn.close()

    def create_order(self, order_data: Dict) -> int:
        """
        Create a new order

        Args:
            order_data: Dictionary containing order fields

        Returns:
            ID of the created order
        """
        # Convert client_uploads array to JSON string
        client_uploads = json.dumps(order_data.get('client_uploads', []))

        query = """
            INSERT INTO orders (
                deliverydate, status, cost, x, y, z,
                client_name, decedent_first_name, decedent_last_name,
                production_notes, general_notes, client_uploads,
                client_approval, taxable
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, (
                order_data['deliverydate'],
                order_data['status'],
                order_data['cost'],
                order_data['x'],
                order_data['y'],
                order_data['z'],
                order_data['client_name'],
                order_data['decedent_first_name'],
                order_data['decedent_last_name'],
                order_data.get('production_notes', ''),
                order_data.get('general_notes', ''),
                client_uploads,
                1 if order_data.get('client_approval', False) else 0,
                1 if order_data.get('taxable', True) else 0
            ))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    def get_order(self, order_id: int) -> Optional[Dict]:
        """
        Get an order by ID

        Args:
            order_id: Order ID

        Returns:
            Order dictionary or None if not found
        """
        query = "SELECT * FROM orders WHERE id = ?"

        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, (order_id,))
            row = cursor.fetchone()

            if row:
                return self._row_to_dict(row)
            return None
        finally:
            conn.close()

    def get_all_orders(self) -> List[Dict]:
        """
        Get all orders

        Returns:
            List of order dictionaries
        """
        query = "SELECT * FROM orders ORDER BY created_at DESC"

        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query)
            rows = cursor.fetchall()

            return [self._row_to_dict(row) for row in rows]
        finally:
            conn.close()

    def update_order(self, order_id: int, order_data: Dict) -> bool:
        """
        Update an existing order

        Args:
            order_id: Order ID
            order_data: Dictionary containing fields to update

        Returns:
            True if updated, False if order not found
        """
        # Build dynamic update query
        allowed_fields = [
            'deliverydate', 'status', 'cost', 'x', 'y', 'z',
            'client_name', 'decedent_first_name', 'decedent_last_name',
            'production_notes', 'general_notes', 'client_uploads',
            'client_approval', 'taxable'
        ]

        updates = []
        values = []

        for field, value in order_data.items():
            if field in allowed_fields:
                updates.append(f"{field} = ?")

                # Handle special conversions
                if field == 'client_uploads':
                    value = json.dumps(value) if isinstance(value, list) else value
                elif field in ['client_approval', 'taxable']:
                    value = 1 if value else 0

                values.append(value)

        if not updates:
            return False

        query = f"UPDATE orders SET {', '.join(updates)} WHERE id = ?"
        values.append(order_id)

        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, values)
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def delete_order(self, order_id: int) -> bool:
        """
        Delete an order

        Args:
            order_id: Order ID

        Returns:
            True if deleted, False if order not found
        """
        query = "DELETE FROM orders WHERE id = ?"

        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, (order_id,))
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def search_orders(self, **filters) -> List[Dict]:
        """
        Search orders with filters

        Args:
            **filters: Field-value pairs to filter by

        Returns:
            List of matching order dictionaries
        """
        query = "SELECT * FROM orders WHERE 1=1"
        values = []

        for field, value in filters.items():
            if field in ['status', 'client_name', 'deliverydate']:
                query += f" AND {field} = ?"
                values.append(value)

        query += " ORDER BY created_at DESC"

        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, values)
            rows = cursor.fetchall()

            return [self._row_to_dict(row) for row in rows]
        finally:
            conn.close()

    def _row_to_dict(self, row: sqlite3.Row) -> Dict:
        """Convert a database row to a dictionary"""
        order = dict(row)

        # Parse JSON fields
        if order.get('client_uploads'):
            try:
                order['client_uploads'] = json.loads(order['client_uploads'])
            except json.JSONDecodeError:
                order['client_uploads'] = []
        else:
            order['client_uploads'] = []

        # Convert SQLite integers to booleans
        order['client_approval'] = bool(order.get('client_approval', 0))
        order['taxable'] = bool(order.get('taxable', 1))

        return order


# Singleton instance
_db_instance = None

def get_db() -> Database:
    """Get the singleton database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance

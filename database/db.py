import sqlite3
import json
import os
from datetime import datetime

def get_db_connection(db_path):
    """Establish and return a thread-safe connection to SQLite database."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path):
    """Initialize database tables if they do not exist."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    # Table 1: Analyses
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            evidence_id TEXT UNIQUE NOT NULL,
            filename TEXT NOT NULL,
            stored_filename TEXT NOT NULL,
            media_type TEXT NOT NULL,
            prediction TEXT NOT NULL,
            confidence REAL NOT NULL,
            risk_score INTEGER NOT NULL,
            risk_level TEXT NOT NULL,
            identity_risk TEXT NOT NULL,
            method_used TEXT NOT NULL,
            sha256 TEXT NOT NULL,
            file_size TEXT NOT NULL,
            face_count INTEGER DEFAULT 0,
            details_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Table 2: Evidence Ledger
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS evidence (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            evidence_id TEXT UNIQUE NOT NULL,
            sha256 TEXT NOT NULL,
            file_size TEXT NOT NULL,
            stored_path TEXT NOT NULL,
            crops_json TEXT,
            report_pdf_path TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (evidence_id) REFERENCES analyses (evidence_id)
        )
    ''')

    # Table 3: Analysis Signals
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis_signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            evidence_id TEXT NOT NULL,
            signal_name TEXT NOT NULL,
            signal_value TEXT NOT NULL,
            risk_impact TEXT NOT NULL,
            FOREIGN KEY (evidence_id) REFERENCES analyses (evidence_id)
        )
    ''')

    conn.commit()
    conn.close()

def save_analysis(db_path, data):
    """
    Save complete forensic analysis record into SQLite DB.
    """
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    details_json_str = json.dumps(data.get('details', {}))
    crops_json_str = json.dumps(data.get('face_crops', []))

    cursor.execute('''
        INSERT INTO analyses (
            evidence_id, filename, stored_filename, media_type,
            prediction, confidence, risk_score, risk_level,
            identity_risk, method_used, sha256, file_size,
            face_count, details_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data['evidence_id'],
        data['filename'],
        data['stored_filename'],
        data['media_type'],
        data['prediction'],
        data['confidence'],
        data['risk_score'],
        data['risk_level'],
        data['identity_risk'],
        data.get('method_used', 'Forensic Heuristic Analysis'),
        data['sha256'],
        data['file_size'],
        data.get('face_count', 0),
        details_json_str
    ))

    cursor.execute('''
        INSERT INTO evidence (
            evidence_id, sha256, file_size, stored_path, crops_json, report_pdf_path
        ) VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        data['evidence_id'],
        data['sha256'],
        data['file_size'],
        data['stored_filename'],
        crops_json_str,
        data.get('report_pdf_path', '')
    ))

    # Save signals
    for sig in data.get('signals', []):
        cursor.execute('''
            INSERT INTO analysis_signals (evidence_id, signal_name, signal_value, risk_impact)
            VALUES (?, ?, ?, ?)
        ''', (data['evidence_id'], sig.get('name', 'Signal'), str(sig.get('value', '')), sig.get('impact', 'INFO')))

    conn.commit()
    conn.close()

def get_analysis_by_evidence_id(db_path, evidence_id):
    """Fetch single analysis details by evidence ID."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM analyses WHERE evidence_id = ?', (evidence_id,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        return None
        
    analysis = dict(row)
    if analysis.get('details_json'):
        analysis['details'] = json.loads(analysis['details_json'])
    else:
        analysis['details'] = {}

    cursor.execute('SELECT * FROM evidence WHERE evidence_id = ?', (evidence_id,))
    ev_row = cursor.fetchone()
    if ev_row:
        ev_dict = dict(ev_row)
        analysis['face_crops'] = json.loads(ev_dict.get('crops_json') or '[]')
        analysis['report_pdf_path'] = ev_dict.get('report_pdf_path')

    cursor.execute('SELECT signal_name, signal_value, risk_impact FROM analysis_signals WHERE evidence_id = ?', (evidence_id,))
    signals = [dict(s) for s in cursor.fetchall()]
    analysis['signals'] = signals

    conn.close()
    return analysis

def get_all_analyses(db_path, media_type=None, risk_filter=None, search_query=None):
    """Retrieve all analysis records with optional filtering."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    query = 'SELECT * FROM analyses WHERE 1=1'
    params = []

    if media_type and media_type != 'all':
        query += ' AND media_type = ?'
        params.append(media_type)

    if risk_filter and risk_filter != 'all':
        query += ' AND risk_level = ?'
        params.append(risk_filter.upper())

    if search_query:
        query += ' AND (filename LIKE ? OR evidence_id LIKE ? OR prediction LIKE ?)'
        wildcard = f'%{search_query}%'
        params.extend([wildcard, wildcard, wildcard])

    query += ' ORDER BY id DESC'
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    results = [dict(row) for row in rows]
    conn.close()
    return results

def get_dashboard_stats(db_path):
    """Return aggregated metrics for the security dashboard."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    cursor.execute('SELECT COUNT(*) as total FROM analyses')
    total = cursor.fetchone()['total']

    if total == 0:
        conn.close()
        return {
            'total': 0,
            'manipulated': 0,
            'high_risk': 0,
            'evidence_records': 0,
            'risk_distribution': {'LOW': 0, 'MEDIUM': 0, 'HIGH': 0, 'CRITICAL': 0},
            'media_distribution': {'image': 0, 'video': 0, 'audio': 0},
            'recent_activity': []
        }

    cursor.execute("SELECT COUNT(*) as count FROM analyses WHERE prediction = 'MANIPULATED'")
    manipulated = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) as count FROM analyses WHERE risk_level IN ('HIGH', 'CRITICAL')")
    high_risk = cursor.fetchone()['count']

    cursor.execute('SELECT COUNT(*) as count FROM evidence')
    evidence_records = cursor.fetchone()['count']

    # Risk breakdown
    cursor.execute('SELECT risk_level, COUNT(*) as count FROM analyses GROUP BY risk_level')
    risk_dist = {'LOW': 0, 'MEDIUM': 0, 'HIGH': 0, 'CRITICAL': 0}
    for row in cursor.fetchall():
        if row['risk_level'] in risk_dist:
            risk_dist[row['risk_level']] = row['count']

    # Media breakdown
    cursor.execute('SELECT media_type, COUNT(*) as count FROM analyses GROUP BY media_type')
    media_dist = {'image': 0, 'video': 0, 'audio': 0}
    for row in cursor.fetchall():
        if row['media_type'] in media_dist:
            media_dist[row['media_type']] = row['count']

    # Recent 5 items
    cursor.execute('SELECT evidence_id, filename, media_type, prediction, confidence, risk_score, risk_level, created_at FROM analyses ORDER BY id DESC LIMIT 5')
    recent_activity = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return {
        'total': total,
        'manipulated': manipulated,
        'high_risk': high_risk,
        'evidence_records': evidence_records,
        'risk_distribution': risk_dist,
        'media_distribution': media_dist,
        'recent_activity': recent_activity
    }

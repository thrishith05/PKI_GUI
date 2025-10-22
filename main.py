#!/usr/bin/env python3
"""
Mini PKI System with GUI
A demonstration of X.509 certificate generation and verification
"""

import os
import sqlite3
import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
from datetime import datetime, timedelta
import ipaddress

from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.backends import default_backend

class MiniPKIApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🔐 Mini PKI System - X.509 Certificate Manager")
        self.root.geometry("1100x750")
        self.root.minsize(1000, 700)
        
        # Modern color scheme with better contrast
        self.colors = {
            'bg': '#f5f6fa',
            'header': '#2c3e50',
            'primary': '#2980b9',      # Darker blue for better contrast
            'success': '#27ae60',      # Green
            'warning': '#e67e22',      # Darker orange for better contrast
            'danger': '#c0392b',       # Darker red for better contrast
            'purple': '#8e44ad',       # Darker purple for better contrast
            'dark': '#2c3e50',         # Dark gray
            'text': '#2c3e50',
            'log_bg': '#ffffff'
        }
        
        self.root.configure(bg=self.colors['bg'])
        
        # Header frame
        header_frame = tk.Frame(root, bg=self.colors['header'], height=80)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        header_frame.pack_propagate(False)
        
        # Header content
        title_label = tk.Label(
            header_frame,
            text="🔐 PKI Certificate Manager",
            font=("Helvetica Neue", 28, "bold"),
            bg=self.colors['header'],
            fg="white"
        )
        title_label.pack(pady=15)
        
        subtitle_label = tk.Label(
            header_frame,
            text="X.509 Certificate Authority & Management System",
            font=("Helvetica Neue", 12),
            bg=self.colors['header'],
            fg="#95a5a6"
        )
        subtitle_label.pack()
        
        # Main content frame
        main_frame = tk.Frame(root, bg=self.colors['bg'], padx=20, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Control panel frame
        control_panel = tk.Frame(main_frame, bg=self.colors['bg'])
        control_panel.pack(fill=tk.X, pady=(0, 15))
        
        # Section 1: Certificate Operations
        ops_frame = tk.LabelFrame(
            control_panel,
            text="  Certificate Operations  ",
            font=("Helvetica Neue", 12, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text'],
            relief=tk.FLAT,
            borderwidth=2
        )
        ops_frame.pack(fill=tk.X, pady=(0, 10))
        
        button_container1 = tk.Frame(ops_frame, bg=self.colors['bg'])
        button_container1.pack(pady=12, padx=15)
        
        # Modern styled buttons - Row 1
        self.ca_button = tk.Button(
            button_container1,
            text="🏛️  Generate Root CA",
            command=self.generate_ca,
            bg=self.colors['success'],
            fg="white",
            font=("Helvetica Neue", 11, "bold"),
            padx=20,
            pady=12,
            relief=tk.FLAT,
            cursor="hand2",
            activebackground="#1e8449",
            activeforeground="white"
        )
        self.ca_button.pack(side=tk.LEFT, padx=8)
        
        self.server_button = tk.Button(
            button_container1,
            text="📜  Generate Server Certificate",
            command=self.generate_server_cert,
            bg=self.colors['primary'],
            fg="white",
            font=("Helvetica Neue", 11, "bold"),
            padx=20,
            pady=12,
            relief=tk.FLAT,
            cursor="hand2",
            activebackground="#1f618d",
            activeforeground="white"
        )
        self.server_button.pack(side=tk.LEFT, padx=8)
        
        self.verify_button = tk.Button(
            button_container1,
            text="✓  Verify Certificate",
            command=self.verify_certificate,
            bg=self.colors['warning'],
            fg="white",
            font=("Helvetica Neue", 11, "bold"),
            padx=20,
            pady=12,
            relief=tk.FLAT,
            cursor="hand2",
            activebackground="#d35400",
            activeforeground="white"
        )
        self.verify_button.pack(side=tk.LEFT, padx=8)
        
        # Section 2: Management Operations
        mgmt_frame = tk.LabelFrame(
            control_panel,
            text="  Certificate Management  ",
            font=("Helvetica Neue", 12, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text'],
            relief=tk.FLAT,
            borderwidth=2
        )
        mgmt_frame.pack(fill=tk.X)
        
        button_container2 = tk.Frame(mgmt_frame, bg=self.colors['bg'])
        button_container2.pack(pady=12, padx=15)
        
        self.list_certs_button = tk.Button(
            button_container2,
            text="📋  List All Certificates",
            command=self.list_certificates,
            bg=self.colors['purple'],
            fg="white",
            font=("Helvetica Neue", 11, "bold"),
            padx=20,
            pady=12,
            relief=tk.FLAT,
            cursor="hand2",
            activebackground="#7d3c98",
            activeforeground="white"
        )
        self.list_certs_button.pack(side=tk.LEFT, padx=8)
        
        self.revoke_button = tk.Button(
            button_container2,
            text="🚫  Revoke Certificate",
            command=self.revoke_certificate,
            bg=self.colors['danger'],
            fg="white",
            font=("Helvetica Neue", 11, "bold"),
            padx=20,
            pady=12,
            relief=tk.FLAT,
            cursor="hand2",
            activebackground="#a93226",
            activeforeground="white"
        )
        self.revoke_button.pack(side=tk.LEFT, padx=8)
        
        self.check_revocation_button = tk.Button(
            button_container2,
            text="🔍  Check Revocation Status",
            command=self.check_revocation_status,
            bg=self.colors['dark'],
            fg="white",
            font=("Helvetica Neue", 11, "bold"),
            padx=20,
            pady=12,
            relief=tk.FLAT,
            cursor="hand2",
            activebackground="#1b2631",
            activeforeground="white"
        )
        self.check_revocation_button.pack(side=tk.LEFT, padx=8)
        
        # Log display frame with modern styling
        log_frame = tk.LabelFrame(
            main_frame,
            text="  System Log  ",
            font=("Helvetica Neue", 12, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text'],
            relief=tk.FLAT,
            borderwidth=2
        )
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        # Log text with better styling
        log_container = tk.Frame(log_frame, bg=self.colors['log_bg'], relief=tk.FLAT)
        log_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.log_text = scrolledtext.ScrolledText(
            log_container,
            wrap=tk.WORD,
            font=("Monaco", 10),
            bg=self.colors['log_bg'],
            fg=self.colors['text'],
            relief=tk.FLAT,
            padx=10,
            pady=10
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Set paths
        self.ca_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ca")
        self.server_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "server")
        self.db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pki_database.db")
        
        # Ensure directories exist
        os.makedirs(self.ca_dir, exist_ok=True)
        os.makedirs(self.server_dir, exist_ok=True)
        
        # Initialize database
        self.init_database()
        
        # Footer/Status bar
        footer_frame = tk.Frame(root, bg=self.colors['header'], height=35)
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM)
        footer_frame.pack_propagate(False)
        
        tk.Label(
            footer_frame,
            text="🔐 PKI System Ready  •  RSA-2048  •  SHA-256  •  X.509 v3",
            font=("Helvetica Neue", 9),
            bg=self.colors['header'],
            fg="#95a5a6"
        ).pack(side=tk.LEFT, padx=20)
        
        tk.Label(
            footer_frame,
            text="Built with Python & cryptography",
            font=("Helvetica Neue", 9),
            bg=self.colors['header'],
            fg="#7f8c8d"
        ).pack(side=tk.RIGHT, padx=20)
        
        # Initialize log with welcome message
        self.log("="*70, "")
        self.log("🔐 WELCOME TO PKI CERTIFICATE MANAGER", "")
        self.log("="*70, "")
        self.log("")
        self.log("System initialized successfully", "✅")
        self.log(f"CA Directory: {self.ca_dir}", "📁")
        self.log(f"Server Directory: {self.server_dir}", "📁")
        self.log(f"Database: {self.db_path}", "💾")
        self.log("")
        self.log("Ready to manage X.509 certificates!", "✨")
        self.log("="*70, "")
    
    def log(self, message, prefix="INFO"):
        """Add a message to the log with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if prefix:
            log_message = f"[{timestamp}] [{prefix}] {message}\n"
        else:
            log_message = f"{message}\n"
        self.log_text.insert(tk.END, log_message)
        self.log_text.see(tk.END)  # Scroll to the end
    
    def init_database(self):
        """Initialize the SQLite database for storing certificate information"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create certificates table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS certificates (
                    serial_number TEXT PRIMARY KEY,
                    subject TEXT NOT NULL,
                    issuer TEXT NOT NULL,
                    not_valid_before TEXT NOT NULL,
                    not_valid_after TEXT NOT NULL,
                    cert_type TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    revoked INTEGER DEFAULT 0,
                    revocation_date TEXT,
                    revocation_reason TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
            self.log("Database initialized successfully")
        except Exception as e:
            self.log(f"Error initializing database: {str(e)}", "❌")
    
    def store_certificate(self, cert, cert_type):
        """Store certificate information in the database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO certificates 
                (serial_number, subject, issuer, not_valid_before, not_valid_after, cert_type, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                str(cert.serial_number),
                str(cert.subject),
                str(cert.issuer),
                str(cert.not_valid_before),
                str(cert.not_valid_after),
                cert_type,
                datetime.now().isoformat()
            ))
            
            conn.commit()
            conn.close()
            self.log(f"Certificate stored in database (Serial: {cert.serial_number})")
        except Exception as e:
            self.log(f"Error storing certificate: {str(e)}", "❌")
    
    def is_certificate_revoked(self, serial_number):
        """Check if a certificate is revoked"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT revoked, revocation_date, revocation_reason 
                FROM certificates 
                WHERE serial_number = ?
            ''', (str(serial_number),))
            
            result = cursor.fetchone()
            conn.close()
            
            if result and result[0] == 1:
                return True, result[1], result[2]
            return False, None, None
        except Exception as e:
            self.log(f"Error checking revocation status: {str(e)}", "❌")
            return False, None, None
    
    def generate_ca(self):
        """Generate a Root CA certificate and key"""
        try:
            self.log("Generating Root CA key (RSA 2048-bit)...", "⏳")
            
            # Generate private key
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048,
                backend=default_backend()
            )
            
            # Write private key to file
            ca_key_path = os.path.join(self.ca_dir, "ca_key.pem")
            with open(ca_key_path, "wb") as f:
                f.write(private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                ))
            
            self.log("Root CA key created", "✅")
            
            # Create certificate subject
            subject = issuer = x509.Name([
                x509.NameAttribute(NameOID.COUNTRY_NAME, "IN"),
                x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Telangana"),
                x509.NameAttribute(NameOID.LOCALITY_NAME, "Hyderabad"),
                x509.NameAttribute(NameOID.ORGANIZATION_NAME, "My Root CA"),
                x509.NameAttribute(NameOID.COMMON_NAME, "RootCA")
            ])
            
            # Create certificate
            self.log("Generating Root CA certificate (valid for 10 years)...", "⏳")
            
            cert = x509.CertificateBuilder().subject_name(
                subject
            ).issuer_name(
                issuer
            ).public_key(
                private_key.public_key()
            ).serial_number(
                x509.random_serial_number()
            ).not_valid_before(
                datetime.utcnow()
            ).not_valid_after(
                datetime.utcnow() + timedelta(days=3650)  # 10 years
            ).add_extension(
                x509.BasicConstraints(ca=True, path_length=None), critical=True
            ).add_extension(
                x509.KeyUsage(
                    digital_signature=True,
                    content_commitment=False,
                    key_encipherment=False,
                    data_encipherment=False,
                    key_agreement=False,
                    key_cert_sign=True,
                    crl_sign=True,
                    encipher_only=False,
                    decipher_only=False
                ), critical=True
            ).sign(private_key, hashes.SHA256(), default_backend())
            
            # Write certificate to file
            ca_cert_path = os.path.join(self.ca_dir, "ca_cert.pem")
            with open(ca_cert_path, "wb") as f:
                f.write(cert.public_bytes(serialization.Encoding.PEM))
            
            self.log("Root CA certificate created", "✅")
            
            # Store certificate in database
            self.store_certificate(cert, "Root CA")
            
            # Display certificate details
            self.display_cert_details(cert, "Root CA")
            
            messagebox.showinfo("Success", "Root CA certificate and key created successfully!")
            
        except Exception as e:
            self.log(f"Error generating CA: {str(e)}", "❌")
            messagebox.showerror("Error", f"Failed to generate CA: {str(e)}")
    
    def generate_server_cert(self):
        """Generate a server certificate signed by the CA"""
        try:
            # Check if CA exists
            ca_key_path = os.path.join(self.ca_dir, "ca_key.pem")
            ca_cert_path = os.path.join(self.ca_dir, "ca_cert.pem")
            
            if not (os.path.exists(ca_key_path) and os.path.exists(ca_cert_path)):
                self.log("CA certificate or key not found", "❌")
                messagebox.showerror("Error", "Please generate a CA first!")
                return
            
            # Load CA key and certificate
            self.log("Loading CA key and certificate...", "⏳")
            with open(ca_key_path, "rb") as f:
                ca_key = serialization.load_pem_private_key(
                    f.read(),
                    password=None,
                    backend=default_backend()
                )
            
            with open(ca_cert_path, "rb") as f:
                ca_cert = x509.load_pem_x509_certificate(
                    f.read(),
                    default_backend()
                )
            
            # Generate server key
            self.log("Generating server key (RSA 2048-bit)...", "⏳")
            server_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048,
                backend=default_backend()
            )
            
            # Write server key to file
            server_key_path = os.path.join(self.server_dir, "server_key.pem")
            with open(server_key_path, "wb") as f:
                f.write(server_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                ))
            
            self.log("Server key created", "✅")
            
            # Create server certificate
            self.log("Generating server certificate (valid for 1 year)...", "⏳")
            
            subject = x509.Name([
                x509.NameAttribute(NameOID.COUNTRY_NAME, "IN"),
                x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Telangana"),
                x509.NameAttribute(NameOID.LOCALITY_NAME, "Hyderabad"),
                x509.NameAttribute(NameOID.ORGANIZATION_NAME, "My Server"),
                x509.NameAttribute(NameOID.COMMON_NAME, "localhost")
            ])
            
            # Create certificate
            server_cert = x509.CertificateBuilder().subject_name(
                subject
            ).issuer_name(
                ca_cert.subject
            ).public_key(
                server_key.public_key()
            ).serial_number(
                x509.random_serial_number()
            ).not_valid_before(
                datetime.utcnow()
            ).not_valid_after(
                datetime.utcnow() + timedelta(days=365)  # 1 year
            ).add_extension(
                x509.SubjectAlternativeName([
                    x509.DNSName("localhost"),
                    x509.IPAddress(ipaddress.IPv4Address("127.0.0.1"))
                ]),
                critical=False
            ).add_extension(
                x509.BasicConstraints(ca=False, path_length=None), critical=True
            ).add_extension(
                x509.KeyUsage(
                    digital_signature=True,
                    content_commitment=False,
                    key_encipherment=True,
                    data_encipherment=False,
                    key_agreement=False,
                    key_cert_sign=False,
                    crl_sign=False,
                    encipher_only=False,
                    decipher_only=False
                ), critical=True
            ).sign(ca_key, hashes.SHA256(), default_backend())
            
            # Write certificate to file
            server_cert_path = os.path.join(self.server_dir, "server_cert.pem")
            with open(server_cert_path, "wb") as f:
                f.write(server_cert.public_bytes(serialization.Encoding.PEM))
            
            self.log("Server certificate created and signed by CA", "✅")
            
            # Store certificate in database
            self.store_certificate(server_cert, "Server")
            
            # Display certificate details
            self.display_cert_details(server_cert, "Server")
            
            messagebox.showinfo("Success", "Server certificate and key created successfully!")
            
        except Exception as e:
            self.log(f"Error generating server certificate: {str(e)}", "❌")
            messagebox.showerror("Error", f"Failed to generate server certificate: {str(e)}")
    
    def verify_certificate(self):
        """Verify the server certificate using the CA's public key"""
        try:
            # Check if certificates exist
            ca_cert_path = os.path.join(self.ca_dir, "ca_cert.pem")
            server_cert_path = os.path.join(self.server_dir, "server_cert.pem")
            
            if not (os.path.exists(ca_cert_path) and os.path.exists(server_cert_path)):
                self.log("CA or server certificate not found", "❌")
                messagebox.showerror("Error", "Please generate both CA and server certificates first!")
                return
            
            # Load certificates
            self.log("Loading certificates for verification...", "⏳")
            with open(ca_cert_path, "rb") as f:
                ca_cert = x509.load_pem_x509_certificate(
                    f.read(),
                    default_backend()
                )
            
            with open(server_cert_path, "rb") as f:
                server_cert = x509.load_pem_x509_certificate(
                    f.read(),
                    default_backend()
                )
            
            # Verify certificate
            self.log("Verifying server certificate against CA...", "⏳")
            
            # Get the public key from the CA certificate
            ca_public_key = ca_cert.public_key()
            
            # Verify the server certificate's signature using the CA's public key
            try:
                # This will raise an exception if verification fails
                ca_public_key.verify(
                    server_cert.signature,
                    server_cert.tbs_certificate_bytes,
                    padding.PKCS1v15(),
                    server_cert.signature_hash_algorithm
                )
                
                # Check if the issuer matches
                if server_cert.issuer != ca_cert.subject:
                    raise ValueError("Certificate issuer does not match CA subject")
                
                # Check if the certificate is within its validity period
                now = datetime.utcnow()
                if now < server_cert.not_valid_before or now > server_cert.not_valid_after:
                    raise ValueError("Certificate is not valid at the current time")
                
                # Check revocation status
                is_revoked, revocation_date, revocation_reason = self.is_certificate_revoked(server_cert.serial_number)
                if is_revoked:
                    raise ValueError(f"Certificate has been revoked on {revocation_date}. Reason: {revocation_reason}")
                
                self.log("Server certificate successfully verified with CA public key", "✅")
                self.log("Certificate is NOT revoked", "✅")
                messagebox.showinfo("Success", "Certificate verification successful!\nCertificate is valid and not revoked.")
                
            except Exception as inner_e:
                raise ValueError(f"Signature verification failed: {str(inner_e)}")
            
        except Exception as e:
            self.log(f"Certificate verification failed: {str(e)}", "❌")
            messagebox.showerror("Error", f"Certificate verification failed: {str(e)}")
    
    def display_cert_details(self, cert, cert_type):
        """Display certificate details in the log"""
        self.log(f"\n--- {cert_type} Certificate Details ---", "📄")
        self.log(f"Subject: {cert.subject}", "📄")
        self.log(f"Issuer: {cert.issuer}", "📄")
        self.log(f"Serial Number: {cert.serial_number}", "📄")
        self.log(f"Not Valid Before: {cert.not_valid_before}", "📄")
        self.log(f"Not Valid After: {cert.not_valid_after}", "📄")
        self.log(f"Signature Algorithm: {cert.signature_algorithm_oid._name}", "📄")
        self.log("--- End Certificate Details ---\n", "📄")
    
    def list_certificates(self):
        """List all certificates stored in the database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT serial_number, subject, cert_type, not_valid_before, not_valid_after, revoked
                FROM certificates
                ORDER BY created_at DESC
            ''')
            
            results = cursor.fetchall()
            conn.close()
            
            if not results:
                self.log("No certificates found in database", "ℹ️")
                messagebox.showinfo("Certificates", "No certificates found in database.")
                return
            
            self.log("\n=== Certificate List ===", "📋")
            for row in results:
                serial, subject, cert_type, not_before, not_after, revoked = row
                status = "REVOKED" if revoked else "VALID"
                self.log(f"\nType: {cert_type}", "📋")
                self.log(f"Serial: {serial}", "📋")
                self.log(f"Subject: {subject}", "📋")
                self.log(f"Valid From: {not_before}", "📋")
                self.log(f"Valid Until: {not_after}", "📋")
                self.log(f"Status: {status}", "📋")
                self.log("-" * 50, "📋")
            
            self.log("=== End Certificate List ===\n", "📋")
            messagebox.showinfo("Success", f"Found {len(results)} certificate(s). Check log for details.")
            
        except Exception as e:
            self.log(f"Error listing certificates: {str(e)}", "❌")
            messagebox.showerror("Error", f"Failed to list certificates: {str(e)}")
    
    def revoke_certificate(self):
        """Revoke a certificate by serial number"""
        try:
            # Create modern dialog
            dialog = tk.Toplevel(self.root)
            dialog.title("🚫 Revoke Certificate")
            dialog.geometry("600x280")
            dialog.transient(self.root)
            dialog.grab_set()
            dialog.configure(bg=self.colors['bg'])
            
            # Header
            header = tk.Frame(dialog, bg=self.colors['danger'], height=60)
            header.pack(fill=tk.X)
            header.pack_propagate(False)
            
            tk.Label(
                header,
                text="🚫 Revoke Certificate",
                font=("Helvetica Neue", 18, "bold"),
                bg=self.colors['danger'],
                fg="white"
            ).pack(pady=15)
            
            # Content frame
            content = tk.Frame(dialog, bg=self.colors['bg'], padx=30, pady=20)
            content.pack(fill=tk.BOTH, expand=True)
            
            tk.Label(
                content,
                text="Serial Number:",
                font=("Helvetica Neue", 11, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text']
            ).pack(anchor=tk.W, pady=(0, 5))
            
            serial_entry = tk.Entry(
                content,
                width=50,
                font=("Monaco", 10),
                relief=tk.FLAT,
                bg="white",
                fg=self.colors['text'],
                highlightthickness=1,
                highlightbackground=self.colors['danger'],
                highlightcolor=self.colors['danger']
            )
            serial_entry.pack(pady=(0, 15), ipady=6)
            
            tk.Label(
                content,
                text="Revocation Reason:",
                font=("Helvetica Neue", 11, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text']
            ).pack(anchor=tk.W, pady=(0, 5))
            
            reason_entry = tk.Entry(
                content,
                width=50,
                font=("Monaco", 10),
                relief=tk.FLAT,
                bg="white",
                fg=self.colors['text'],
                highlightthickness=1,
                highlightbackground=self.colors['danger'],
                highlightcolor=self.colors['danger']
            )
            reason_entry.pack(pady=(0, 20), ipady=6)
            reason_entry.insert(0, "Manual revocation by administrator")
            
            def perform_revocation():
                serial = serial_entry.get().strip()
                reason = reason_entry.get().strip()
                
                if not serial:
                    messagebox.showerror("Error", "Please enter a serial number")
                    return
                
                try:
                    conn = sqlite3.connect(self.db_path)
                    cursor = conn.cursor()
                    
                    # Check if certificate exists
                    cursor.execute('SELECT cert_type, revoked FROM certificates WHERE serial_number = ?', (serial,))
                    result = cursor.fetchone()
                    
                    if not result:
                        messagebox.showerror("Error", f"Certificate with serial number {serial} not found")
                        conn.close()
                        return
                    
                    cert_type, already_revoked = result
                    
                    if already_revoked:
                        messagebox.showwarning("Warning", "Certificate is already revoked")
                        conn.close()
                        return
                    
                    # Revoke the certificate
                    cursor.execute('''
                        UPDATE certificates 
                        SET revoked = 1, revocation_date = ?, revocation_reason = ?
                        WHERE serial_number = ?
                    ''', (datetime.now().isoformat(), reason, serial))
                    
                    conn.commit()
                    conn.close()
                    
                    self.log(f"Certificate revoked (Serial: {serial})", "✅")
                    self.log(f"Revocation Reason: {reason}", "ℹ️")
                    messagebox.showinfo("Success", f"{cert_type} certificate revoked successfully!")
                    dialog.destroy()
                    
                except Exception as e:
                    self.log(f"Error revoking certificate: {str(e)}", "❌")
                    messagebox.showerror("Error", f"Failed to revoke certificate: {str(e)}")
            
            # Buttons frame
            btn_frame = tk.Frame(content, bg=self.colors['bg'])
            btn_frame.pack(pady=10)
            
            tk.Button(
                btn_frame,
                text="✓  Revoke Certificate",
                command=perform_revocation,
                bg=self.colors['danger'],
                fg="white",
                font=("Helvetica Neue", 10, "bold"),
                padx=20,
                pady=8,
                relief=tk.FLAT,
                cursor="hand2",
                activebackground="#c0392b",
                activeforeground="white"
            ).pack(side=tk.LEFT, padx=5)
            
            tk.Button(
                btn_frame,
                text="✗  Cancel",
                command=dialog.destroy,
                bg="#95a5a6",
                fg="white",
                font=("Helvetica Neue", 10, "bold"),
                padx=20,
                pady=8,
                relief=tk.FLAT,
                cursor="hand2",
                activebackground="#7f8c8d",
                activeforeground="white"
            ).pack(side=tk.LEFT, padx=5)
            
        except Exception as e:
            self.log(f"Error in revoke dialog: {str(e)}", "❌")
            messagebox.showerror("Error", f"Failed to open revoke dialog: {str(e)}")
    
    def check_revocation_status(self):
        """Check the revocation status of a certificate"""
        try:
            # Create modern dialog
            dialog = tk.Toplevel(self.root)
            dialog.title("🔍 Check Revocation Status")
            dialog.geometry("600x220")
            dialog.transient(self.root)
            dialog.grab_set()
            dialog.configure(bg=self.colors['bg'])
            
            # Header
            header = tk.Frame(dialog, bg=self.colors['dark'], height=60)
            header.pack(fill=tk.X)
            header.pack_propagate(False)
            
            tk.Label(
                header,
                text="🔍 Check Revocation Status",
                font=("Helvetica Neue", 18, "bold"),
                bg=self.colors['dark'],
                fg="white"
            ).pack(pady=15)
            
            # Content frame
            content = tk.Frame(dialog, bg=self.colors['bg'], padx=30, pady=20)
            content.pack(fill=tk.BOTH, expand=True)
            
            tk.Label(
                content,
                text="Certificate Serial Number:",
                font=("Helvetica Neue", 11, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text']
            ).pack(anchor=tk.W, pady=(0, 5))
            
            serial_entry = tk.Entry(
                content,
                width=50,
                font=("Monaco", 10),
                relief=tk.FLAT,
                bg="white",
                fg=self.colors['text'],
                highlightthickness=1,
                highlightbackground=self.colors['dark'],
                highlightcolor=self.colors['dark']
            )
            serial_entry.pack(pady=(0, 20), ipady=6)
            
            def perform_check():
                serial = serial_entry.get().strip()
                
                if not serial:
                    messagebox.showerror("Error", "Please enter a serial number")
                    return
                
                try:
                    conn = sqlite3.connect(self.db_path)
                    cursor = conn.cursor()
                    
                    cursor.execute('''
                        SELECT cert_type, revoked, revocation_date, revocation_reason, not_valid_before, not_valid_after
                        FROM certificates 
                        WHERE serial_number = ?
                    ''', (serial,))
                    
                    result = cursor.fetchone()
                    conn.close()
                    
                    if not result:
                        self.log(f"Certificate not found (Serial: {serial})", "❌")
                        messagebox.showerror("Error", f"Certificate with serial number {serial} not found")
                        return
                    
                    cert_type, revoked, rev_date, rev_reason, not_before, not_after = result
                    
                    self.log(f"\n=== Revocation Status Check ===", "🔍")
                    self.log(f"Serial Number: {serial}", "🔍")
                    self.log(f"Certificate Type: {cert_type}", "🔍")
                    self.log(f"Valid From: {not_before}", "🔍")
                    self.log(f"Valid Until: {not_after}", "🔍")
                    
                    if revoked:
                        self.log(f"Status: REVOKED", "❌")
                        self.log(f"Revocation Date: {rev_date}", "❌")
                        self.log(f"Revocation Reason: {rev_reason}", "❌")
                        messagebox.showwarning("Revoked", f"Certificate is REVOKED!\n\nRevocation Date: {rev_date}\nReason: {rev_reason}")
                    else:
                        self.log(f"Status: VALID (Not Revoked)", "✅")
                        messagebox.showinfo("Valid", "Certificate is VALID (Not Revoked)")
                    
                    self.log("=== End Status Check ===\n", "🔍")
                    dialog.destroy()
                    
                except Exception as e:
                    self.log(f"Error checking status: {str(e)}", "❌")
                    messagebox.showerror("Error", f"Failed to check status: {str(e)}")
            
            # Buttons frame
            btn_frame = tk.Frame(content, bg=self.colors['bg'])
            btn_frame.pack(pady=10)
            
            tk.Button(
                btn_frame,
                text="🔍  Check Status",
                command=perform_check,
                bg=self.colors['dark'],
                fg="white",
                font=("Helvetica Neue", 10, "bold"),
                padx=20,
                pady=8,
                relief=tk.FLAT,
                cursor="hand2",
                activebackground="#2c3e50",
                activeforeground="white"
            ).pack(side=tk.LEFT, padx=5)
            
            tk.Button(
                btn_frame,
                text="✗  Cancel",
                command=dialog.destroy,
                bg="#95a5a6",
                fg="white",
                font=("Helvetica Neue", 10, "bold"),
                padx=20,
                pady=8,
                relief=tk.FLAT,
                cursor="hand2",
                activebackground="#7f8c8d",
                activeforeground="white"
            ).pack(side=tk.LEFT, padx=5)
            
        except Exception as e:
            self.log(f"Error in status check dialog: {str(e)}", "❌")
            messagebox.showerror("Error", f"Failed to open status check dialog: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MiniPKIApp(root)
    root.mainloop()
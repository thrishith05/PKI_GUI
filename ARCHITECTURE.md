# PKI System Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Mini PKI System                             │
│                     (Python + Tkinter GUI)                          │
└─────────────────────────────────────────────────────────────────────┘
                                   │
                    ┌──────────────┼──────────────┐
                    ▼              ▼              ▼
          ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
          │   GUI Layer │  │   Crypto    │  │  Database   │
          │   (Tkinter) │  │   Layer     │  │   Layer     │
          └─────────────┘  └─────────────┘  └─────────────┘
                    │              │              │
                    └──────────────┼──────────────┘
                                   ▼
                    ┌──────────────────────────────┐
                    │   File System (PEM files)    │
                    └──────────────────────────────┘
```

## Component Architecture

### 1. GUI Layer (Tkinter)

```
┌───────────────────────────────────────────────────┐
│              Main Window (900x700)                │
├───────────────────────────────────────────────────┤
│  Button Row 1:                                    │
│  [Generate CA] [Generate Server] [Verify]         │
│                                                   │
│  Button Row 2:                                    │
│  [List Certs] [Revoke] [Check Status]            │
├───────────────────────────────────────────────────┤
│                                                   │
│  ┌─────────────────────────────────────────────┐ │
│  │         Scrollable Log Display              │ │
│  │   (Timestamped operation logs)              │ │
│  │                                             │ │
│  │   [2025-10-21 12:00:00] [✅] CA created    │ │
│  │   [2025-10-21 12:00:05] [📄] Details...    │ │
│  │                                             │ │
│  └─────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────┘
```

### 2. Crypto Layer (cryptography library)

```
┌─────────────────────────────────────────────────┐
│           Cryptographic Operations              │
├─────────────────────────────────────────────────┤
│                                                 │
│  Key Generation:                                │
│  ├─ RSA.generate_private_key()                  │
│  ├─ Key size: 2048 bits                         │
│  └─ Public exponent: 65537                      │
│                                                 │
│  Certificate Creation:                          │
│  ├─ x509.CertificateBuilder()                   │
│  ├─ Set subject, issuer, validity               │
│  ├─ Add extensions (BasicConstraints, etc.)     │
│  └─ Sign with CA private key                    │
│                                                 │
│  Verification:                                  │
│  ├─ Extract public key from CA cert             │
│  ├─ Verify signature using RSA + SHA256         │
│  ├─ Check validity dates                        │
│  └─ Check revocation status                     │
│                                                 │
└─────────────────────────────────────────────────┘
```

### 3. Database Layer (SQLite)

```
┌─────────────────────────────────────────────────┐
│        pki_database.db (SQLite)                 │
├─────────────────────────────────────────────────┤
│                                                 │
│  Table: certificates                            │
│  ┌──────────────────────────────────────────┐  │
│  │ serial_number (PK)      TEXT             │  │
│  │ subject                 TEXT             │  │
│  │ issuer                  TEXT             │  │
│  │ not_valid_before        TEXT             │  │
│  │ not_valid_after         TEXT             │  │
│  │ cert_type               TEXT             │  │
│  │ created_at              TEXT             │  │
│  │ revoked                 INTEGER (0/1)    │  │
│  │ revocation_date         TEXT             │  │
│  │ revocation_reason       TEXT             │  │
│  └──────────────────────────────────────────┘  │
│                                                 │
└─────────────────────────────────────────────────┘
```

### 4. File System Layer

```
pki_gui_project/
│
├─ ca/
│  ├─ ca_key.pem          ← CA Private Key (PKCS#8, PEM)
│  │                         RSA 2048-bit
│  │                         KEEP SECRET!
│  │
│  └─ ca_cert.pem         ← CA Certificate (X.509, PEM)
│                            Self-signed
│                            Valid: 10 years
│
└─ server/
   ├─ server_key.pem     ← Server Private Key (PKCS#8, PEM)
   │                        RSA 2048-bit
   │                        KEEP SECRET!
   │
   └─ server_cert.pem    ← Server Certificate (X.509, PEM)
                            Signed by CA
                            Valid: 1 year
```

## Data Flow Diagrams

### Certificate Generation Flow

```
User clicks "Generate CA"
         │
         ▼
┌────────────────────┐
│  Generate RSA Keys │
│   (2048-bit)       │
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│ Create Certificate │
│   Builder          │
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│  Set Subject =     │
│  Issuer (self)     │
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│  Add Extensions    │
│  (CA=True, etc.)   │
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│  Sign with CA      │
│  Private Key       │
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│  Save to Files     │
│  ca_key.pem        │
│  ca_cert.pem       │
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│  Store in Database │
└────────┬───────────┘
         │
         ▼
    Success Message
```

### Certificate Verification Flow

```
User clicks "Verify Certificate"
         │
         ▼
┌────────────────────┐
│ Load CA Certificate│
│ (get public key)   │
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│ Load Server Cert   │
│ (get signature)    │
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│ Verify Signature   │
│ using CA pub key   │
└────────┬───────────┘
         │
    ┌────┴────┐
    │  Valid? │
    └────┬────┘
         │
    Yes  │  No
    ▼    └──────────► [ERROR: Invalid Signature]
┌────────────────────┐
│  Check Issuer =    │
│  CA Subject?       │
└────────┬───────────┘
         │
    ┌────┴────┐
    │  Match? │
    └────┬────┘
         │
    Yes  │  No
    ▼    └──────────► [ERROR: Wrong Issuer]
┌────────────────────┐
│  Check Dates       │
│  (not before/after)│
└────────┬───────────┘
         │
    ┌────┴────┐
    │ Current?│
    └────┬────┘
         │
    Yes  │  No
    ▼    └──────────► [ERROR: Expired/Not Yet Valid]
┌────────────────────┐
│  Check Database    │
│  Revocation Status │
└────────┬───────────┘
         │
    ┌────┴────┐
    │Revoked? │
    └────┬────┘
         │
    No   │  Yes
    ▼    └──────────► [ERROR: Certificate Revoked]
┌────────────────────┐
│  ✅ VERIFIED!      │
│  Certificate Valid │
└────────────────────┘
```

### Certificate Revocation Flow

```
User clicks "Revoke Certificate"
         │
         ▼
┌────────────────────┐
│  Show Input Dialog │
│  - Serial Number   │
│  - Reason          │
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│  Query Database    │
│  Find Certificate  │
└────────┬───────────┘
         │
    ┌────┴────┐
    │ Exists? │
    └────┬────┘
         │
    Yes  │  No
    ▼    └──────────► [ERROR: Not Found]
┌────────────────────┐
│  Check Already     │
│  Revoked?          │
└────────┬───────────┘
         │
    ┌────┴────┐
    │Revoked? │
    └────┬────┘
         │
    No   │  Yes
    ▼    └──────────► [WARNING: Already Revoked]
┌────────────────────┐
│  UPDATE Database:  │
│  SET revoked = 1   │
│  SET date = now()  │
│  SET reason = ...  │
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│  ✅ REVOKED!       │
│  Certificate       │
│  Now Invalid       │
└────────────────────┘
```

## Class Structure

```
class MiniPKIApp:
    │
    ├─ __init__(root)
    │  ├─ Setup GUI
    │  ├─ Create buttons
    │  ├─ Initialize database
    │  └─ Set paths
    │
    ├─ GUI Methods:
    │  ├─ log(message, prefix)
    │  └─ display_cert_details(cert, type)
    │
    ├─ Database Methods:
    │  ├─ init_database()
    │  ├─ store_certificate(cert, type)
    │  └─ is_certificate_revoked(serial)
    │
    ├─ Certificate Operations:
    │  ├─ generate_ca()
    │  │  ├─ Generate RSA key
    │  │  ├─ Create self-signed cert
    │  │  ├─ Save to files
    │  │  └─ Store in database
    │  │
    │  ├─ generate_server_cert()
    │  │  ├─ Load CA key/cert
    │  │  ├─ Generate server key
    │  │  ├─ Create CSR
    │  │  ├─ CA signs certificate
    │  │  ├─ Save to files
    │  │  └─ Store in database
    │  │
    │  └─ verify_certificate()
    │     ├─ Load CA cert
    │     ├─ Load server cert
    │     ├─ Verify signature
    │     ├─ Check validity dates
    │     └─ Check revocation
    │
    └─ Management Operations:
       ├─ list_certificates()
       │  ├─ Query database
       │  └─ Display in log
       │
       ├─ revoke_certificate()
       │  ├─ Show dialog
       │  ├─ Get serial number
       │  ├─ Update database
       │  └─ Mark as revoked
       │
       └─ check_revocation_status()
          ├─ Show dialog
          ├─ Get serial number
          ├─ Query database
          └─ Display status
```

## Security Architecture

```
┌─────────────────────────────────────────────────┐
│              Trust Model                        │
├─────────────────────────────────────────────────┤
│                                                 │
│         ┌───────────────────┐                  │
│         │    Root CA        │                  │
│         │  (Self-Signed)    │                  │
│         │   Trust Anchor    │                  │
│         └────────┬──────────┘                  │
│                  │ Signs                        │
│                  │ (SHA256+RSA)                 │
│                  ▼                              │
│         ┌───────────────────┐                  │
│         │  Server Cert      │                  │
│         │  (CA-Signed)      │                  │
│         │  Trusted via CA   │                  │
│         └───────────────────┘                  │
│                                                 │
│  Anyone who trusts the CA automatically         │
│  trusts all certificates signed by the CA       │
│                                                 │
└─────────────────────────────────────────────────┘

Key Security Features:
├─ RSA 2048-bit keys (secure key size)
├─ SHA-256 hash (collision resistant)
├─ PKCS#1 v1.5 padding (signature security)
├─ Key Usage extensions (restrict usage)
├─ Basic Constraints (prevent misuse)
├─ Revocation checking (CRL simulation)
└─ Validity period checking (time-based security)
```

## Technology Stack

```
┌─────────────────────────────────────────────────┐
│                Application                      │
│              (main.py - 670 lines)              │
├─────────────────────────────────────────────────┤
│              Python Standard Library            │
│  ├─ os          (file operations)               │
│  ├─ sqlite3     (database)                      │
│  ├─ datetime    (timestamps)                    │
│  ├─ ipaddress   (IP validation)                 │
│  └─ tkinter     (GUI)                           │
├─────────────────────────────────────────────────┤
│          cryptography Library                   │
│  ├─ x509        (certificate operations)        │
│  ├─ hashes      (SHA-256)                       │
│  ├─ rsa         (key generation)                │
│  ├─ padding     (signature padding)             │
│  └─ serialization (PEM encoding)                │
├─────────────────────────────────────────────────┤
│           Operating System                      │
│  (Windows / macOS / Linux)                      │
└─────────────────────────────────────────────────┘
```

## Deployment Architecture

```
┌─────────────────────────────────────────────────┐
│          User's Computer                        │
├─────────────────────────────────────────────────┤
│                                                 │
│  ┌───────────────────────────────────────────┐ │
│  │  Python 3.6+ Runtime Environment          │ │
│  └───────────────────────────────────────────┘ │
│                      │                          │
│                      ▼                          │
│  ┌───────────────────────────────────────────┐ │
│  │  Mini PKI Application (main.py)           │ │
│  └───────────────────────────────────────────┘ │
│                      │                          │
│         ┌────────────┼────────────┐            │
│         ▼            ▼            ▼            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │   GUI    │ │  Crypto  │ │    DB    │       │
│  │ Display  │ │ Library  │ │  SQLite  │       │
│  └──────────┘ └──────────┘ └──────────┘       │
│                      │                          │
│                      ▼                          │
│  ┌───────────────────────────────────────────┐ │
│  │  Local File System                        │ │
│  │  ├─ ca/ (certificate authority files)     │ │
│  │  ├─ server/ (server certificates)         │ │
│  │  └─ pki_database.db                       │ │
│  └───────────────────────────────────────────┘ │
│                                                 │
└─────────────────────────────────────────────────┘

No Network Required - Fully Offline System
```

---

## Summary

This architecture provides:
- **Clear separation of concerns** (GUI, Crypto, Database)
- **Secure cryptographic operations** (RSA-2048, SHA-256)
- **Persistent storage** (SQLite + PEM files)
- **User-friendly interface** (Tkinter GUI)
- **Complete PKI lifecycle** (Generate, Sign, Verify, Revoke)
- **Educational value** (Demonstrates real-world PKI concepts)

The system is designed as a standalone, offline PKI demonstration tool suitable for learning and teaching certificate management concepts.



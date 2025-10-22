# Mini PKI System with X.509 Certificates

A comprehensive demonstration project showing how Public Key Infrastructure (PKI) and X.509 certificates work using Python and Tkinter. This application provides a visual and interactive way to understand certificate management, signing, verification, and revocation.

## 📚 Table of Contents

- [What is PKI?](#what-is-pki)
- [What are X.509 Certificates?](#what-are-x509-certificates)
- [Features](#features)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [How It Works](#how-it-works)
- [Certificate Details](#certificate-details)
- [Educational Value](#educational-value)
- [Future Enhancements](#future-enhancements)

---

## 🔐 What is PKI?

**Public Key Infrastructure (PKI)** is a comprehensive framework that manages digital keys and certificates to enable secure communication, authentication, and data integrity in computer networks.

### Key Components of PKI:

1. **Certificate Authority (CA)**: A trusted entity that issues and manages digital certificates. The CA verifies the identity of certificate requesters before issuing certificates.

2. **Registration Authority (RA)**: Acts as a verifier for the CA before a digital certificate is issued. It validates the identity of entities requesting certificates.

3. **Digital Certificates**: Electronic documents that bind a public key to an entity's identity. These are issued and digitally signed by a trusted CA.

4. **Certificate Repository**: A database that stores and makes certificates and Certificate Revocation Lists (CRLs) available to users.

5. **Key Management System**: Manages the lifecycle of cryptographic keys, including generation, storage, distribution, and destruction.

### How PKI Works:

```
┌─────────────────┐
│   Root CA       │  (Self-signed, top of trust hierarchy)
└────────┬────────┘
         │ Signs
         ▼
┌─────────────────┐
│ Server/Entity   │  (Certificate signed by CA)
│  Certificate    │
└─────────────────┘
         │
         │ Used for
         ▼
┌─────────────────┐
│  Secure Comms   │  (TLS/SSL, Authentication, Encryption)
└─────────────────┘
```

**Trust Chain**: When a certificate is signed by a CA, clients who trust the CA can also trust certificates issued by that CA. This creates a "chain of trust."

---

## 📜 What are X.509 Certificates?

**X.509** is an international standard for the format of public key certificates. X.509 certificates are used in many internet protocols, including TLS/SSL, which is the basis for HTTPS.

### X.509 Certificate Structure:

An X.509 certificate contains:

1. **Version**: X.509 version number (v1, v2, v3)
2. **Serial Number**: Unique identifier for the certificate
3. **Signature Algorithm**: Algorithm used to sign the certificate (e.g., SHA256 with RSA)
4. **Issuer**: Identity of the Certificate Authority that issued the certificate
5. **Validity Period**: 
   - Not Before: Start date/time
   - Not After: Expiration date/time
6. **Subject**: Identity of the certificate holder
7. **Subject Public Key Info**: The public key and its algorithm
8. **Extensions (v3 only)**: Additional attributes like:
   - Key Usage
   - Subject Alternative Names (SANs)
   - Basic Constraints (is this a CA?)
   - CRL Distribution Points

### Certificate Fields Explained:

```
Certificate:
    Version: 3 (0x2)
    Serial Number: 123456789
    Signature Algorithm: sha256WithRSAEncryption
    Issuer: C=IN, ST=Telangana, O=My Root CA, CN=RootCA
    Validity:
        Not Before: Oct 21 2025 12:00:00 GMT
        Not After:  Oct 21 2035 12:00:00 GMT
    Subject: C=IN, ST=Telangana, O=My Server, CN=localhost
    Subject Public Key Info:
        Public Key Algorithm: rsaEncryption
        RSA Public Key: (2048 bit)
    Extensions:
        X509v3 Basic Constraints: CA:FALSE
        X509v3 Key Usage: Digital Signature, Key Encipherment
        X509v3 Subject Alternative Name: DNS:localhost, IP:127.0.0.1
```

### Certificate Signing Process:

1. **Entity generates a key pair** (public and private key)
2. **Entity creates a Certificate Signing Request (CSR)** containing:
   - Public key
   - Identity information
   - Signature created with entity's private key
3. **CA validates the CSR** and entity's identity
4. **CA signs the certificate** using the CA's private key
5. **Signed certificate is issued** to the entity
6. **Anyone can verify the certificate** using the CA's public key

---

## ✨ Features

This PKI demonstration system includes:

### Core PKI Functions:
- **Root CA Generation**: Creates a self-signed Root Certificate Authority with a 2048-bit RSA key
- **Server Certificate Generation**: Creates server certificates signed by the CA
- **Certificate Verification**: Verifies server certificates against the CA using cryptographic signature validation
- **Certificate Details Display**: Shows all certificate attributes including subject, issuer, validity period, and serial number

### Advanced Features:
- **SQLite Database**: Stores all issued certificates with metadata
- **Certificate Listing**: View all certificates with their current status
- **Certificate Revocation Simulation**: Revoke certificates with reason codes (simulated CRL)
- **Revocation Status Checking**: Verify if a certificate has been revoked
- **Comprehensive Logging**: All operations are logged with timestamps and status indicators
- **User-Friendly GUI**: Intuitive Tkinter interface with color-coded buttons

---

## 📂 Project Structure

```
pki_gui_project/
│
├── ca/                      # Root CA directory
│   ├── ca_key.pem          # Root CA private key (RSA 2048-bit)
│   └── ca_cert.pem         # Root CA self-signed certificate
│
├── server/                  # Server certificates directory
│   ├── server_key.pem      # Server private key
│   └── server_cert.pem     # Server certificate signed by CA
│
├── pki_database.db         # SQLite database for certificate management
├── main.py                 # Main application code
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

---

## 🔧 Requirements

- **Python 3.6 or higher**
- **cryptography library** - For X.509 certificate operations and RSA key generation
- **tkinter** - For GUI (usually comes bundled with Python)
- **sqlite3** - For database operations (included in Python standard library)

---

## 📦 Installation

1. **Clone or download this repository**

2. **Install the required dependencies:**

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install cryptography
```

3. **Verify Python and tkinter are installed:**

```bash
python3 --version
python3 -m tkinter  # Should open a small test window
```

---

## 🚀 Usage

### Running the Application

```bash
cd pki_gui_project
python main.py
```

Or with Python 3 explicitly:

```bash
python3 main.py
```

### Step-by-Step Workflow

#### 1. Generate Root CA (Certificate Authority)
- Click the **"Generate CA"** button
- This creates:
  - `ca/ca_key.pem`: The CA's private key (keep this secure!)
  - `ca/ca_cert.pem`: The CA's self-signed certificate
- The certificate is valid for **10 years**
- This CA can now sign other certificates

#### 2. Generate Server Certificate
- Click the **"Generate Server Cert"** button
- Prerequisites: Root CA must exist
- This creates:
  - `server/server_key.pem`: The server's private key
  - `server/server_cert.pem`: The server's certificate signed by CA
- The certificate is valid for **1 year**
- Includes Subject Alternative Names (SANs) for localhost and 127.0.0.1

#### 3. Verify Certificate
- Click the **"Verify Certificate"** button
- This performs comprehensive verification:
  - ✓ Validates the signature using the CA's public key
  - ✓ Checks that the issuer matches the CA
  - ✓ Verifies the certificate is within its validity period
  - ✓ Checks if the certificate has been revoked
- Shows success or detailed error messages

#### 4. List All Certificates
- Click the **"List Certificates"** button
- Displays all certificates stored in the database
- Shows: Serial number, type, subject, validity period, and status (VALID/REVOKED)

#### 5. Revoke a Certificate
- Click the **"Revoke Certificate"** button
- Enter the serial number of the certificate to revoke
- Optionally specify a revocation reason
- Once revoked, the certificate will fail verification

#### 6. Check Revocation Status
- Click the **"Check Revocation Status"** button
- Enter a certificate's serial number
- View its current status and revocation details (if applicable)

### Finding Certificate Serial Numbers

Serial numbers are displayed in the log when:
- Generating certificates
- Listing certificates
- Viewing certificate details

They are large random numbers, for example: `268367309726915895890172615994906936638`

---

## ⚙️ How It Works

### Certificate Generation Process

```
┌─────────────────────────────────────────────────────────┐
│ 1. Generate Root CA                                     │
│    • Create RSA 2048-bit key pair                       │
│    • Create self-signed X.509 certificate               │
│    • Subject = Issuer (self-signed)                     │
│    • Add CA extensions (BasicConstraints: CA=TRUE)      │
│    • Sign with CA's own private key                     │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│ 2. Generate Server Certificate                          │
│    • Create server RSA 2048-bit key pair                │
│    • Create Certificate Signing Request (CSR) data      │
│    • Load CA key and certificate                        │
│    • Create X.509 certificate with server's public key  │
│    • Set Subject (server identity)                      │
│    • Set Issuer (CA identity)                           │
│    • Add extensions (SANs, KeyUsage, etc.)              │
│    • Sign with CA's private key                         │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│ 3. Verify Certificate                                   │
│    • Load CA certificate (get CA public key)            │
│    • Load server certificate                            │
│    • Extract server cert's signature                    │
│    • Verify signature using CA's public key             │
│    • Check: Issuer == CA Subject                        │
│    • Check: Current time within validity period         │
│    • Check: Certificate not in revocation list          │
│    • Result: Valid ✓ or Invalid ✗                       │
└─────────────────────────────────────────────────────────┘
```

### Cryptographic Operations

1. **Key Generation**: Uses RSA with 2048-bit keys and public exponent 65537
2. **Signing**: Uses SHA-256 hash algorithm with RSA signature (PKCS#1 v1.5)
3. **Verification**: Uses RSA public key to verify signature authenticity

### Database Schema

```sql
CREATE TABLE certificates (
    serial_number TEXT PRIMARY KEY,      -- Unique certificate identifier
    subject TEXT NOT NULL,               -- Certificate subject (holder)
    issuer TEXT NOT NULL,                -- Certificate issuer (CA)
    not_valid_before TEXT NOT NULL,      -- Validity start date
    not_valid_after TEXT NOT NULL,       -- Validity end date
    cert_type TEXT NOT NULL,             -- "Root CA" or "Server"
    created_at TEXT NOT NULL,            -- Timestamp of creation
    revoked INTEGER DEFAULT 0,           -- 0=valid, 1=revoked
    revocation_date TEXT,                -- When was it revoked
    revocation_reason TEXT               -- Why was it revoked
);
```

---

## 📋 Certificate Details

### Root CA Certificate Specifications

| Field | Value |
|-------|-------|
| **Subject** | C=IN, ST=Telangana, L=Hyderabad, O=My Root CA, CN=RootCA |
| **Issuer** | C=IN, ST=Telangana, L=Hyderabad, O=My Root CA, CN=RootCA (self-signed) |
| **Validity** | 10 years (3650 days) |
| **Key Algorithm** | RSA 2048-bit |
| **Signature Algorithm** | SHA256 with RSA |
| **Basic Constraints** | CA:TRUE (can sign other certificates) |
| **Key Usage** | Certificate Signing, CRL Signing, Digital Signature |

### Server Certificate Specifications

| Field | Value |
|-------|-------|
| **Subject** | C=IN, ST=Telangana, L=Hyderabad, O=My Server, CN=localhost |
| **Issuer** | C=IN, ST=Telangana, L=Hyderabad, O=My Root CA, CN=RootCA |
| **Validity** | 1 year (365 days) |
| **Key Algorithm** | RSA 2048-bit |
| **Signature Algorithm** | SHA256 with RSA |
| **Basic Constraints** | CA:FALSE (cannot sign other certificates) |
| **Key Usage** | Digital Signature, Key Encipherment |
| **Subject Alternative Names** | DNS:localhost, IP:127.0.0.1 |

---

## 🎓 Educational Value

This project demonstrates several important PKI and cryptography concepts:

### 1. **Hierarchical Trust Model**
- Root CA is the trust anchor
- Server certificates derive trust from the CA's signature
- Anyone who trusts the CA automatically trusts certificates it signs

### 2. **Asymmetric Cryptography**
- Private key: Kept secret, used for signing
- Public key: Shared openly, used for verification
- Mathematical relationship allows verification without exposing private key

### 3. **Digital Signatures**
- Provides authentication (who created this?)
- Ensures integrity (has this been modified?)
- Non-repudiation (can't deny having signed it)

### 4. **Certificate Lifecycle Management**
- **Generation**: Create key pairs and certificates
- **Distribution**: Share certificates (not private keys!)
- **Validation**: Verify signatures and check revocation
- **Revocation**: Mark compromised certificates as invalid
- **Renewal**: Issue new certificates before expiration

### 5. **X.509 Standard**
- Industry-standard certificate format
- Used in TLS/SSL, code signing, email encryption, etc.
- Extensible with various attributes and extensions

### 6. **Certificate Revocation**
- Simulates CRL (Certificate Revocation List)
- Real-world systems also use OCSP (Online Certificate Status Protocol)
- Important for handling compromised or invalid certificates

### 7. **Real-World Applications**
- **HTTPS/TLS**: Secure web browsing
- **Email Security**: S/MIME encryption and signing
- **Code Signing**: Verify software authenticity
- **VPN**: Secure virtual private networks
- **Document Signing**: PDF and document authentication

---

## 🔮 Future Enhancements

### Planned Features:
- [ ] **Intermediate CA Support**: Create a multi-level CA hierarchy
- [ ] **Certificate Renewal**: Automatically renew certificates before expiration
- [ ] **CRL Export**: Generate actual Certificate Revocation Lists in X.509 CRL format
- [ ] **OCSP Responder Simulation**: Real-time revocation checking
- [ ] **Key Password Protection**: Encrypt private keys with passwords
- [ ] **Multiple Certificate Types**: Support for client certificates, email certificates, etc.
- [ ] **Certificate Chain Viewer**: Visualize the certificate trust chain
- [ ] **Import/Export Functionality**: Import external certificates for verification
- [ ] **Certificate Comparison Tool**: Compare two certificates side-by-side

### Advanced Research Topics:
- [ ] **Post-Quantum Cryptography**: Research quantum-resistant algorithms (e.g., CRYSTALS-Dilithium)
- [ ] **Certificate Transparency Logs**: Simulation of CT logs for audit trails
- [ ] **PKCS#12 Support**: Export certificates in .pfx/.p12 format
- [ ] **HSM Simulation**: Hardware Security Module key storage simulation
- [ ] **Multi-CA Management**: Support for multiple Root CAs
- [ ] **Web Server Integration**: Actually use certificates for HTTPS server

---

## 🔒 Security Notes

### Important Security Considerations:

1. **This is a demonstration system**: Do NOT use for production environments
2. **Private keys are unencrypted**: In production, always encrypt private keys
3. **Simple revocation**: Real CRLs require secure distribution and signing
4. **No HSM**: Production CAs should use Hardware Security Modules
5. **Limited validation**: Production systems need more extensive validation

### Best Practices for Real PKI:

- Store CA private keys in HSMs or secure offline storage
- Use strong passwords for key encryption
- Implement comprehensive access controls
- Regularly audit certificate issuance
- Monitor certificate usage and revocation
- Plan for CA key compromise scenarios
- Use shorter validity periods for end-entity certificates
- Implement certificate pinning where appropriate

---

## 📄 License

This project is for **educational purposes only**. 

Feel free to use, modify, and distribute this code for learning and teaching about PKI systems.

---

## 🤝 Contributing

Contributions are welcome! If you'd like to add features or improvements:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📞 Support

For questions or issues:
- Review the code comments for detailed explanations
- Check the log output in the application for debugging
- Ensure all dependencies are correctly installed

---

## 🙏 Acknowledgments

Built using:
- **Python cryptography library**: https://cryptography.io/
- **X.509 Standard**: ITU-T Recommendation X.509
- **RSA Algorithm**: Rivest–Shamir–Adleman public-key cryptosystem
- **Tkinter**: Python's standard GUI library

---

## 📚 Additional Resources

To learn more about PKI and X.509 certificates:

- **RFC 5280**: Internet X.509 Public Key Infrastructure Certificate and CRL Profile
- **cryptography library docs**: https://cryptography.io/en/latest/
- **SSL/TLS Protocol**: Understanding secure communication
- **OpenSSL**: Industry-standard PKI toolkit for reference

---

**Happy Learning! 🎓🔐**

This project demonstrates the fundamental concepts of Public Key Infrastructure that secure much of the internet today. Understanding PKI is essential for any security professional or developer working with secure systems.

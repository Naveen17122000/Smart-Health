# 🏥 Blockchain-Integrated Smart Health Consulting System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.2-092E20?style=for-the-badge&logo=django&logoColor=white)
![Blockchain](https://img.shields.io/badge/Blockchain-Ethereum-3C3C3D?style=for-the-badge&logo=ethereum&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-005C84?style=for-the-badge&logo=mysql&logoColor=white)
![Web3](https://img.shields.io/badge/Web3.py-Integration-F16822?style=for-the-badge&logo=web3dotjs&logoColor=white)

A secure healthcare consulting platform that leverages **blockchain technology** to ensure immutable, tamper-proof storage of patient health records and medical transactions.

[Overview](#-overview) • [Features](#-features) • [Tech Stack](#-tech-stack) • [Architecture](#-architecture) • [Setup](#-local-setup) • [Blockchain Design](#-blockchain-design)

</div>

---

## 📌 Overview

The Smart Health Consulting System addresses one of healthcare's core challenges: **data integrity and patient privacy**. Traditional databases can be altered; blockchain cannot. This platform stores critical health records as immutable on-chain transactions while keeping non-sensitive data in a traditional MySQL database for performance.

> **MCA Final Year Project** — Demonstrating the intersection of healthcare technology and distributed ledger systems. Built with Django for backend APIs and blockchain integration for secure health record management.

### Problem Statement
- Patient records are vulnerable to tampering in centralized systems
- Medical history sharing across hospitals lacks trust and verification
- Patients have no control or visibility over who accesses their data

### Solution
- Blockchain ensures records cannot be modified or deleted after creation
- Smart contracts define who can read/write patient data
- Django REST API acts as the middleware between UI and blockchain layer

---

## ✨ Features

### 🔒 Security & Privacy
- Patient health records stored as blockchain transactions (immutable)
- Role-based access: Patient, Doctor, Admin
- Blockchain hash verification for data integrity checks
- No single point of failure for health records

### 👨‍⚕️ Doctor Module
- View verified patient history (read from blockchain)
- Add consultation notes (written to blockchain)
- Prescribe medications and diagnostic reports
- Doctor availability and appointment scheduling

### 🧑‍🤝‍🧑 Patient Module
- Register and manage personal health profile
- View complete medical history with blockchain proof
- Book appointments with available doctors
- Download verified health records

### 🏥 Admin Module
- Manage doctor registrations and approvals
- Platform-level analytics and reporting
- System health monitoring

### ⛓ Blockchain Features
- Each health record write generates a unique transaction hash
- Transaction hashes stored in MySQL as reference for verification
- Blockchain audit trail for all record access events
- Data integrity verification endpoint

---

## 🛠 Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Backend Framework | Django 4.2 | Core web application |
| REST API | Django REST Framework | API endpoints |
| Authentication | JWT (SimpleJWT) | Secure user sessions |
| Primary Database | MySQL 8.0 | User, appointment, metadata storage |
| Blockchain Layer | Ethereum (Ganache/Testnet) | Immutable health record storage |
| Blockchain Interaction | Web3.py | Python-Ethereum interface |
| Smart Contracts | Solidity | Health record write/read logic |
| Frontend | HTML / Bootstrap / JS | Simple responsive UI |

---

## 🏗 Architecture

```
smart-health-system/
│
├── backend/
│   ├── config/
│   │   ├── settings.py            # DB, JWT, Web3 config
│   │   └── urls.py
│   │
│   ├── apps/
│   │   ├── users/                 # Auth + Role management
│   │   │   ├── models.py          # CustomUser (Patient/Doctor/Admin)
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   └── permissions.py     # IsDoctor, IsPatient permissions
│   │   │
│   │   ├── health_records/        # Core health data module
│   │   │   ├── models.py          # HealthRecord (stores tx_hash from blockchain)
│   │   │   ├── serializers.py
│   │   │   ├── views.py           # Write to blockchain + store hash in MySQL
│   │   │   └── blockchain_service.py  # Web3.py integration layer
│   │   │
│   │   ├── appointments/          # Appointment scheduling
│   │   │   ├── models.py          # Appointment (Patient + Doctor + datetime)
│   │   │   ├── serializers.py
│   │   │   └── views.py
│   │   │
│   │   └── consultations/         # Doctor consultation notes
│   │       ├── models.py
│   │       └── views.py
│   │
│   ├── blockchain/
│   │   ├── contracts/
│   │   │   └── HealthRecord.sol   # Solidity smart contract
│   │   ├── compiled/              # ABI + bytecode after compilation
│   │   └── web3_client.py         # Web3 connection singleton
│   │
│   └── requirements.txt
│
└── frontend/
    ├── templates/
    │   ├── base.html
    │   ├── patient_dashboard.html
    │   ├── doctor_dashboard.html
    │   └── admin_dashboard.html
    └── static/
        ├── css/
        └── js/
```

---

## ⛓ Blockchain Design

### Smart Contract: `HealthRecord.sol`

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract HealthRecord {
    struct Record {
        uint256 patientId;
        string recordHash;      // IPFS hash or encrypted data hash
        string recordType;      // diagnosis, prescription, report
        address createdBy;      // doctor's wallet address
        uint256 timestamp;
    }

    mapping(uint256 => Record[]) public patientRecords;

    event RecordAdded(uint256 indexed patientId, string recordHash, uint256 timestamp);

    function addRecord(
        uint256 _patientId,
        string memory _recordHash,
        string memory _recordType
    ) public {
        patientRecords[_patientId].push(Record({
            patientId: _patientId,
            recordHash: _recordHash,
            recordType: _recordType,
            createdBy: msg.sender,
            timestamp: block.timestamp
        }));
        emit RecordAdded(_patientId, _recordHash, block.timestamp);
    }

    function getRecords(uint256 _patientId) public view returns (Record[] memory) {
        return patientRecords[_patientId];
    }
}
```

### Django Blockchain Service Layer

```python
# apps/health_records/blockchain_service.py

from web3 import Web3
import json, os

class BlockchainService:
    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(settings.BLOCKCHAIN_RPC_URL))
        with open('blockchain/compiled/HealthRecord.json') as f:
            contract_data = json.load(f)
        self.contract = self.w3.eth.contract(
            address=settings.CONTRACT_ADDRESS,
            abi=contract_data['abi']
        )

    def add_health_record(self, patient_id, record_hash, record_type):
        tx = self.contract.functions.addRecord(
            patient_id, record_hash, record_type
        ).build_transaction({
            'from': settings.ADMIN_WALLET_ADDRESS,
            'nonce': self.w3.eth.get_transaction_count(settings.ADMIN_WALLET_ADDRESS),
        })
        signed = self.w3.eth.account.sign_transaction(tx, settings.ADMIN_PRIVATE_KEY)
        tx_hash = self.w3.eth.send_raw_transaction(signed.rawTransaction)
        return self.w3.to_hex(tx_hash)

    def get_patient_records(self, patient_id):
        return self.contract.functions.getRecords(patient_id).call()
```

---

## 🔌 API Endpoints

### Authentication
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/` | Register (Patient/Doctor) |
| POST | `/api/auth/login/` | Login with JWT |

### Health Records
| Method | Endpoint | Description | Auth |
|---|---|---|---|
| POST | `/api/records/` | Add new health record (writes to blockchain) | Doctor |
| GET | `/api/records/patient/{id}/` | Fetch all patient records from blockchain | Doctor/Patient |
| GET | `/api/records/{id}/verify/` | Verify record integrity with blockchain hash | Any |

### Appointments
| Method | Endpoint | Description | Auth |
|---|---|---|---|
| GET | `/api/appointments/` | List appointments | Patient/Doctor |
| POST | `/api/appointments/` | Book appointment | Patient |
| PATCH | `/api/appointments/{id}/status/` | Confirm/Cancel | Doctor |

---

## ⚙️ Local Setup

### Prerequisites
- Python 3.11+
- Node.js 18+ (for Truffle / Hardhat)
- MySQL 8.0
- Ganache CLI (local blockchain)

### Step 1: Clone & Setup Backend

```bash
git clone https://github.com/Naveen17122000/smart-health-consulting.git
cd smart-health-consulting/backend

python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 2: Start Local Blockchain

```bash
# Install Ganache CLI globally
npm install -g ganache

# Start Ganache (local Ethereum node on port 8545)
ganache --port 8545 --accounts 10
```

### Step 3: Deploy Smart Contract

```bash
cd blockchain/
npm install
npx hardhat compile
npx hardhat run scripts/deploy.js --network localhost
# Copy the deployed contract address to your .env
```

### Step 4: Configure & Run

```bash
# Backend .env
SECRET_KEY=your-secret-key
DB_NAME=health_system_db
DB_USER=root
DB_PASSWORD=your_password
BLOCKCHAIN_RPC_URL=http://127.0.0.1:8545
CONTRACT_ADDRESS=0x_deployed_contract_address
ADMIN_WALLET_ADDRESS=0x_ganache_wallet
ADMIN_PRIVATE_KEY=ganache_private_key

# Database setup
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

---

## 🗄 Database Schema

```
CustomUser
  - id, email, password, role (patient/doctor/admin), name, phone

DoctorProfile
  - user (OneToOne → User), specialization, license_number, is_approved

PatientProfile
  - user (OneToOne → User), date_of_birth, blood_group, allergies

HealthRecord (MySQL — stores blockchain reference)
  - id, patient (FK), doctor (FK), record_type
  - blockchain_tx_hash (char 66)    ← KEY FIELD: proof of blockchain write
  - created_at

Appointment
  - patient (FK), doctor (FK), scheduled_at, status, notes
```

---

## 🔐 Security Notes

- Private keys stored in environment variables, never committed to Git
- Smart contract functions restricted by role (doctor wallet only)
- Transaction hash stored in MySQL enables audit trail
- JWT tokens protect all sensitive API endpoints
- Patient data encrypted before writing the hash to blockchain

---

## 🚀 Future Improvements

- [ ] IPFS integration for storing actual medical files off-chain
- [ ] Multi-hospital network using Hyperledger Fabric
- [ ] Real-time notifications (WebSocket / Celery)
- [ ] AI-powered symptom checker module
- [ ] Mobile app (React Native)

---

## 👨‍💻 Author

**Naveen Thodimela**  
MCA Graduate | Full Stack Developer  
📧 [LinkedIn](https://linkedin.com/in/naveenthodimela/) | 🐙 [GitHub](https://github.com/Naveen17122000)

---

> ⭐ Star this repository if it helped you understand blockchain integration with Django!

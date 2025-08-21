# ⏱️ Logical Clock with gRPC – Distributed Banking System

Implements **Lamport’s Logical Clock algorithm** in a distributed banking system using **Python** and **gRPC**.  
Developed for **CSE 531: Distributed and Multiprocessor Operating Systems**.

---

## 📖 Overview

In distributed systems, processes run on different machines without access to a common clock. This can lead to **clock skew** and **causal inconsistency**, where events appear to occur in different orders depending on the observer. Such inconsistencies can cause incorrect outputs, data corruption, or even system failures.

To address this, **Lamport’s Logical Clock algorithm** provides a way to assign logical timestamps to events that reflect the **happens-before (→) relation**. The algorithm ensures that if event `a` causally precedes event `b`, then `C(a) < C(b)`, regardless of the underlying physical clocks. Each process maintains a logical clock, incrementing it on local events and updating it on message receipt using:

LC = max(local, remote) + 1

The system produces consolidated logs and validates correctness using event checkers. The outcome demonstrates how logical clocks enforce **causal ordering** in distributed systems.

The goal of this project is to extend a **gRPC-based distributed banking system** by applying Lamport’s algorithm to synchronize **customer and branch processes**. Each deposit and withdrawal request is propagated across branches with logical clock updates, preserving causal ordering. The final log (`output.json`) demonstrates that all events are recorded in a globally consistent sequence, validating the correctness of the logical clock mechanism.


---

## ✨ Key Features

- ✅ Lamport’s Logical Clock algorithm implemented in Python  
- ✅ Event synchronization across **branches** and **customers**  
- ✅ gRPC for inter-process communication  
- ✅ Debug-level logs for both customer and branch interactions  
- ✅ Validation using output checkers to ensure ordering and monotonicity  

---

## 🖼️ Screenshots

**System Architecture – Distributed Banking Setup**  
<img src="./assets/Distributed Banking System.png" alt="Distributed Banking System" width="600"/>  
_Overall architecture of the distributed banking system showing customers and branches communicating over gRPC._

---

**Logical Clock Propagation Across Branches**  
<img src="./assets/Branch propagation.png" alt="Logical Clock Propagation" width="600"/>  
_Illustrates how Lamport’s logical clock values propagate between branches during synchronization._

---

**BranchService gRPC Stubs**  
<img src="./assets/branchservice stubs screenshot.jpg" alt="BranchService Stubs" width="600"/>  
_Shows the generated gRPC stubs for the Branch service, enabling remote branch-to-branch communication._

---

**Customer gRPC Stubs**  
<img src="./assets/customer stubs screenshot.jpg" alt="Customer Stubs" width="600"/>  
_Stub generation for customers to send requests (deposit/withdraw) to branches over gRPC._

---

**Customer Stub Debugging**  
<img src="./assets/customer stubs.png" alt="Customer Stub Debugging" width="600"/>  
_Console output verifying customer stubs sending events with logical clock timestamps._

---

**Customer-to-Branch Communication Debug Logs**  
<img src="./assets/Debugging to console-customer-to-branch-gRPC-comm.png" alt="Customer-to-Branch Debugging" width="600"/>  
_Shows debug messages exchanged between customers and branches, confirming gRPC connectivity and logical clock updates._

---

**Branch Execution & Logical Clock Synchronization**  
<img src="./assets/Execution and Verification of Branch Process-Logical Clock Sync.png" alt="Branch Execution Verification" width="600"/>  
_Output demonstrating how branch processes update and synchronize logical clocks correctly across events._

---

**Verification & Validation of Output Events**  
<img src="./assets/Verification and Validation of Output Events.png" alt="Verification" width="600"/>  
_Validation ensuring events are ordered according to Lamport’s logical clock algorithm._

---

**Final Results – Consolidated Events Log**  
<img src="./assets/Events results.png" alt="Events Results" width="600"/>  
_Final output showing globally ordered events across the system, validated against the logical clock rules._

---

## 🛠️ Technologies Used

- **Python 3**  
- **gRPC** (`grpcio`, `grpcio-tools`)  
- **Protobuf** (for service definitions)  
- **JSON** (for input/output event configuration)  
- **PyCharm IDE** (development)

## 📂 Project Structure

This repository contains the following key Python modules:

- **`server.py`** – Initializes branch servers and handles incoming gRPC requests from customers and other branches. Responsible for managing accounts and updating logical clocks.

- **`client.py`** – Acts as the entry point for customer requests. Sends deposit and withdraw operations to branches using gRPC, and logs responses.

- **`branch.py`** – Defines the Branch process logic. Each branch maintains its own balance, processes incoming requests, updates its logical clock, and communicates with other branches.

- **`customer.py`** – Implements the Customer process logic. Issues transactions to branches and ensures timestamps are attached to each event.

- **`banks_pb2_grpc.py`** – Auto-generated gRPC service stubs from the `.proto` file. Provides RPC bindings for client-server communication.

- **`checker_part_1.py`**, **`checker_part_2.py`**, **`checker_part_3.py`** – Validation scripts used to verify that logical clock synchronization and causal ordering are correctly maintained across all events.

---


## ⚙️ How to Build and Run

### 1. Install dependencies
```bash
pip install grpcio grpcio-tools
```

### 2. Start branch servers
```bash
python server.py input.json
```

### 3. Run the client to send customer requests
```bash
python client.py input.json
```

### 4. Check generated output
```bash
Logs written to output.json
```

### 5. Run checkers to validate logical clocks
```bash
python checker_part_1.py test_1.json
python checker_part_2.py test_2.json
python checker_part_3.py test_3.json
```

---

## ⚠️ Important Notes

- Logical clock update rules:
  - Increment by **1** on each local event  
  - Set to **max(local, remote) + 1** on message receipt  

- Each branch runs on a unique port (5001, 5002, …).  

- Events are consolidated using the `GetEvents` RPC call.  

- Validation ensures:
  - Logical clock monotonicity  
  - Causal ordering preserved across branches  

---

## 📄 License

This project is licensed under the **MIT License**.


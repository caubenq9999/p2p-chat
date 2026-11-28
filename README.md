<div align="center">

# P2P Chat

**Peer-to-peer messaging and file sharing over a local network.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
![Transport](https://img.shields.io/badge/Transport-TCP%20%2F%20UDP-475569)
![Interface](https://img.shields.io/badge/Interface-Web%20%2F%20Desktop-475569)

[Features](#features) · [Architecture](#architecture) · [Getting Started](#getting-started) · [Testing](#testing)

</div>

## Overview

P2P Chat is a Python-based LAN communication application that enables devices to discover one another, exchange messages, and share files directly without a centralized messaging server. It provides both a browser-based interface and a native Tkinter desktop client using the same networking layer.

## Features

| Feature | Description |
| --- | --- |
| Peer discovery | Automatically discover available peers using UDP broadcast. |
| Direct messaging | Exchange messages over TCP connections with multiple peers. |
| File sharing | Accept, decline, or cancel transfers with SHA-256 integrity verification. |
| Web client | Browser interface with image previews and file downloads; uploads up to 16 MiB. |
| Desktop client | Native Tkinter interface with integrated messaging and file sharing. |
| Interoperability | Web and desktop peers communicate using the same application protocol. |

## Architecture

```mermaid
graph LR
    subgraph PeerA [Peer A]
        UIA["Web or Desktop UI"] --- CA["Python Controller"]
        CA --- DA["UDP Discovery"]
        CA --- TA["TCP Transport"]
        CA --- FA["File Transfer"]
    end

    subgraph PeerB [Peer B]
        UIB["Web or Desktop UI"] --- CB["Python Controller"]
        CB --- DB["UDP Discovery"]
        CB --- TB["TCP Transport"]
        CB --- FB["File Transfer"]
    end

    DA ---|Presence broadcast| DB
    TA ---|Messages and file packets| TB
```

Each application instance acts as an independent peer. UDP handles presence discovery, while TCP carries framed messages and file-transfer packets. The web interface communicates with its local Python backend through HTTP polling; communication between peers remains direct TCP/UDP.

## Getting Started

### Prerequisites

- Python 3.10 or later
- Devices on the same local network for multi-device communication
- Tkinter for the desktop client

### Installation

```bash
git clone https://github.com/caubenq9999/p2p-chat.git
cd p2p-chat
python -m pip install -r requirements.txt
```

### Run the web client

Start two peers in separate terminals:

```bash
# Terminal 1
python web_app.py --name Alice --port 5001 --web-port 8000

# Terminal 2
python web_app.py --name Bob --port 5002 --web-port 8001
```

Open [localhost:8000](http://127.0.0.1:8000) and [localhost:8001](http://127.0.0.1:8001) in your browser. Each Python process represents one peer.

### Run the desktop client

```bash
# Terminal 1
python main.py --name Alice --port 5001

# Terminal 2
python main.py --name Bob --port 5002
```

Select a discovered peer to start chatting or sharing files.

### Run across multiple devices

Start one instance on each device connected to the same LAN. For web clients, open the local browser address on each device.

- All peers must use the same UDP discovery port (default: `9999`).
- Instances on the same machine require distinct TCP ports and, for web clients, distinct HTTP ports.
- Allow Python through the local firewall if discovery or connections fail.

## Project Structure

```text
p2p-chat/
├── assets/             # Shared UI resources
├── tests/              # Automated tests
├── main.py             # Desktop application entry point
├── web_app.py          # Web application backend
├── chat.py             # TCP connections and messaging
├── discovery.py        # UDP peer discovery
├── file_transfer.py    # File-transfer lifecycle
├── protocol.py         # Packet encoding and framing
├── models.py           # Shared data models
├── ui.py               # Tkinter interface
├── index.html          # Web interface
├── app.js              # Frontend logic
├── styles.css          # Frontend styling
└── requirements.txt    # Python dependencies
```

## Testing

```bash
python -m unittest discover -s tests -v
```

The test suite covers protocol framing, concurrent messaging, connection management, peer discovery, file integrity, and selected UI behavior. Integration tests exercise multiple peers on a single machine.

## Scope & Limitations

This project is designed for trusted local networks and educational use. Peer authentication and transport encryption are not implemented. Web chat history is session-based, and multi-device LAN testing remains to be completed.

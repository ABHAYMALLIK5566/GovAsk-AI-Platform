# GovAsk – AI-Powered Government Knowledge Platform

> An MVP of an AI-powered Government Knowledge Platform that enables citizens to access government information through Retrieval-Augmented Generation (RAG).

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![Next.js](https://img.shields.io/badge/Next.js-Frontend-black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-pgvector-blue)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED)
![License](https://img.shields.io/badge/Status-MVP-orange)

---

## Overview

GovAsk is a Retrieval-Augmented Generation (RAG) platform designed to simplify citizen access to government services.

Instead of navigating multiple government portals, users can ask natural language questions and receive context-aware answers grounded in official government documents.

This repository represents the **Minimum Viable Product (MVP)** of the platform.

Currently supported departments:

- Police
- Chief District Office (CDO)
- Municipality
- Ward Office

The architecture has been designed to scale to additional departments without major changes.

---

# Features

### Citizen Portal

- User Registration & Login
- Secure Authentication
- AI-powered conversational search
- Document-grounded responses
- Session history
- Citation support
- Theme switching

---

### Admin Portal

- Dashboard
- User Management
- Department Management
- Document Upload
- Audit Logs
- Settings

---

### AI Backend

- Retrieval-Augmented Generation (RAG)
- Semantic Search
- Document Chunking
- OCR Pipeline
- Document Structure Extraction
- Intelligent Retrieval
- Conversation Memory
- Response Caching
- Embedding Pipeline
- Reranking Support

---

### Infrastructure

- FastAPI Backend
- Next.js Frontend
- PostgreSQL + pgvector
- Docker
- Docker Compose
- Nginx Reverse Proxy

---

# Architecture

```
                    +----------------------+
                    |   Citizen Portal     |
                    +----------+-----------+
                               |
                    +----------v-----------+
                    |      FastAPI API     |
                    +----------+-----------+
                               |
          +--------------------+-------------------+
          |                                        |
+---------v----------+                  +----------v----------+
| Authentication     |                  | RAG Pipeline        |
| JWT                |                  | Retrieval           |
| RBAC               |                  | Memory              |
+---------+----------+                  +----------+----------+
          |                                        |
          +--------------------+-------------------+
                               |
                    +----------v-----------+
                    | PostgreSQL +         |
                    | pgvector             |
                    +----------------------+
```

---

# Technology Stack

## Backend

- Python
- FastAPI
- PostgreSQL
- pgvector
- Docker
- JWT Authentication

---

## AI Stack

- OpenAI API
- LangChain
- Embedding Models
- Cross-Encoder Reranker
- Retrieval-Augmented Generation (RAG)

---

## Frontend

- Next.js
- React
- TypeScript
- Tailwind CSS

---

## DevOps

- Docker Compose
- Nginx

---

# Project Structure

```
govask/
│
├── backend/
│   ├── routes/
│   ├── services/
│   ├── rag/
│   ├── providers/
│   ├── database/
│   ├── schemas/
│   └── models/
│
├── frontend/
│   ├── citizen-portal/
│   └── admin-portal/
│
├── postgres/
├── nginx/
└── docker-compose.yml
```

---

# Current MVP Scope

This release currently supports four government departments:

- Police
- Chief District Office (CDO)
- Municipality
- Ward Office

The system architecture is modular and designed to support additional departments in future releases.

---

# Planned Features

- Multi-language support
- Voice interaction
- OCR improvements
- Agentic workflows
- Multi-model LLM routing
- Streaming responses
- Advanced analytics dashboard
- Fine-grained access control
- Government workflow automation
- Mobile application

---

# Getting Started

Clone the repository

```bash
git clone https://github.com/ABHAYMALLIK5566/GovAsk-AI-Platform.git
```

Navigate into the project

```bash
cd GovAsk-AI-Platform
```

Start the application

```bash
docker compose up --build
```

---

# Screenshots

> Screenshots of the Citizen Portal, Admin Dashboard, and RAG workflow will be added soon.

---

# Status

**Project Stage:** MVP

This project is under active development and serves as the foundation for a scalable AI-powered government knowledge platform.

---

# Author

**Abhay Mallik**

Machine Learning Engineer | AI Engineer

GitHub:
https://github.com/ABHAYMALLIK5566

LinkedIn:
https://www.linkedin.com/in/abhay-mallik-92718022a/

---

## License

This repository is released for educational and research purposes.

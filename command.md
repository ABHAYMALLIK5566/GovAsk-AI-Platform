# Operating Commands Reference

This document lists the essential commands required to manage, run, and troubleshoot the Gov AI Knowledge Platform system.

## Running the System

### Start all services
```bash
docker compose up -d
```
Starts all containers (Postgres, Redis, Backend, Citizen Portal, Admin Portal, Nginx) in the background.

### Stop all services
```bash
docker compose down
```
Stops and removes all running containers and networks for the application.

### Rebuild and start all services
```bash
docker compose up -d --build
```
Rebuilds the container images (necessary after making source code edits) and restarts all services in the background.

---

## Status and Logs

### View running containers and health status
```bash
docker compose ps
```
Lists all active containers, their ports, and their current health status.

### Follow logs from all services
```bash
docker compose logs -f
```
Streams and follows runtime console outputs and log messages from all running services.

### View logs for a specific service
```bash
docker compose logs -f <service_name>
```
Streams logs specifically for the selected service container (e.g., `backend`, `citizen-frontend`, `admin-frontend`, `nginx`).

---

## Maintenance and Debugging

### Restart a specific service
```bash
docker compose restart <service_name>
```
Restarts a single running service container without affecting other active services.

### Check database readiness
```bash
docker compose exec postgres pg_isready -U postgres
```
Checks if the PostgreSQL database service is fully initialized and ready to accept connections.

---

## Database Access and Administration

### Access database console directly (psql)
```bash
docker compose exec postgres psql -U postgres -d gov_ai_platform
```
Connects to the interactive PostgreSQL terminal (`psql`) as the superuser (`postgres`) inside the running database container.

### Common SQL Commands for Administration & Analysis

#### List all registered users
```sql
SELECT uid, name, email, role, is_active, created_at FROM users;
```

#### Change user role (e.g., promote a user to super admin)
```sql
UPDATE users SET role = 'super_admin' WHERE email = 'user@example.com';
```

#### Activate/Deactivate a user account
```sql
UPDATE users SET is_active = FALSE WHERE email = 'user@example.com';
```

#### View document upload count by department
```sql
SELECT d.name AS department, COUNT(doc.document_id) AS doc_count
FROM departments d
LEFT JOIN documents doc ON d.department_id = doc.department_id
GROUP BY d.name
ORDER BY doc_count DESC;
```

#### View audit log history
```sql
SELECT a.created_at, u.email, a.action, a.resource
FROM audit_logs a
LEFT JOIN users u ON a.uid = u.uid
ORDER BY a.created_at DESC
LIMIT 20;
```

#### View low confidence AI responses
```sql
SELECT q.content AS query, r.content AS response, r.confidence_score
FROM responses r
JOIN queries q ON r.qid = q.qid
WHERE r.confidence_score < 0.35
ORDER BY r.confidence_score ASC;
```

---

## Exploring the Database Schema (psql shortcuts)

When connected to the interactive `psql` console, use these meta-commands to explore the schema:

- **List all tables**: `\dt`
- **List all views**: `\dv`
- **Show columns/types of a table (e.g., users)**: `\d users`
- **List all databases**: `\l`
- **Show all indices**: `\di`
- **Toggle clean/expanded format (useful for long text content)**: `\x`
- **Exit psql**: `\q`

---

## Advanced Developer Analytics & RAG Diagnostics

Use these queries to monitor RAG performance, check data health, and optimize AI models.

### 1. RAG & Vector Search Diagnostics

#### Get vector chunks count and average chunk size
```sql
SELECT COUNT(*) AS total_chunks, AVG(LENGTH(content)) AS avg_chunk_length FROM document_chunks;
```

#### Find document chunks for a specific document
```sql
SELECT chunk_id, chunk_index, LEFT(content, 100) AS preview
FROM document_chunks
WHERE document_id = 1
ORDER BY chunk_index ASC;
```

#### Test Vector Similarity (Cosine Distance Operator `<=>`)
*Note: Replace the array with actual 1536-dimension float values to check raw search performance.*
```sql
SELECT chunk_id, document_id, LEFT(content, 150) AS snippet,
       1 - (embedding <=> '[0.015, -0.02, ...]'::vector) AS similarity
FROM document_chunks
ORDER BY embedding <=> '[0.015, -0.02, ...]'::vector
LIMIT 5;
```

### 2. User Engagement & Session Analytics

#### Top users by interaction count
```sql
SELECT u.name, u.email, COUNT(q.qid) AS query_count
FROM users u
JOIN queries q ON u.uid = q.uid
GROUP BY u.uid, u.name, u.email
ORDER BY query_count DESC;
```

#### Count active sessions per user
```sql
SELECT u.email, COUNT(s.session_id) AS total_sessions, MAX(s.last_activity) AS last_active
FROM users u
LEFT JOIN sessions s ON u.uid = s.uid
GROUP BY u.uid, u.email
ORDER BY total_sessions DESC;
```

### 3. LLM Cost, Usage, & Performance Tracking

#### Total token consumption and accumulated costs
```sql
SELECT SUM(token_count) AS total_prompt_tokens,
       SUM(tokens_generated) AS total_completion_tokens,
       SUM(cost) AS total_cost_usd
FROM responses r
JOIN queries q ON r.qid = q.qid;
```

#### Average latency and generation length by LLM provider
```sql
SELECT provider,
       model_name,
       AVG(latency_ms) AS avg_latency_ms,
       AVG(tokens_generated) AS avg_tokens_generated,
       COUNT(*) AS request_count
FROM responses r
JOIN queries q ON r.qid = q.qid
GROUP BY provider, model_name;
```

### 4. Database Integrity & Health Checks

#### Check for orphaned vector chunks (chunks pointing to deleted documents)
```sql
SELECT COUNT(*) AS orphaned_chunks
FROM document_chunks
WHERE document_id NOT IN (SELECT document_id FROM documents);
```

#### Identify documents pending administrator review
```sql
SELECT document_id, filename, version, uploaded_at
FROM documents
WHERE approval_status = 'pending'
ORDER BY uploaded_at ASC;
```



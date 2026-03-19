-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Agent states
CREATE TABLE agent_states (
    id SERIAL PRIMARY KEY,
    agent_id VARCHAR(10) UNIQUE NOT NULL,
    agent_name VARCHAR(100) NOT NULL,
    layer VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'IDLE',
    current_task TEXT,
    started_at TIMESTAMPTZ,
    last_heartbeat TIMESTAMPTZ,
    error_count INT DEFAULT 0,
    tasks_completed INT DEFAULT 0,
    metadata JSONB DEFAULT '{}'
);

-- Message traces
CREATE TABLE message_traces (
    id SERIAL PRIMARY KEY,
    trace_id VARCHAR(50) UNIQUE NOT NULL,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    from_agent VARCHAR(10) NOT NULL,
    to_agent VARCHAR(10) NOT NULL,
    message_type VARCHAR(30) NOT NULL,
    summary TEXT,
    payload_size_kb FLOAT,
    context_tokens INT,
    status VARCHAR(20) DEFAULT 'delivered'
);

-- Context documents (3-tier: relational)
CREATE TABLE context_documents (
    id SERIAL PRIMARY KEY,
    doc_id VARCHAR(50) UNIQUE NOT NULL,
    doc_type VARCHAR(30) NOT NULL,
    module VARCHAR(50),
    version INT DEFAULT 1,
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    created_by VARCHAR(10)
);

-- Context embeddings (vector tier)
CREATE TABLE context_embeddings (
    id SERIAL PRIMARY KEY,
    doc_id VARCHAR(50) REFERENCES context_documents(doc_id),
    chunk_index INT DEFAULT 0,
    content_chunk TEXT NOT NULL,
    embedding vector(1536),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create index for vector similarity search
CREATE INDEX ON context_embeddings USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- Interventions log
CREATE TABLE interventions (
    id SERIAL PRIMARY KEY,
    intervention_id VARCHAR(50) UNIQUE,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    action VARCHAR(30),
    target_agent VARCHAR(10),
    reason TEXT,
    initiated_by VARCHAR(30),
    result TEXT
);

-- Alerts
CREATE TABLE alerts (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    level VARCHAR(10) NOT NULL,
    agent_id VARCHAR(10),
    title TEXT,
    description TEXT,
    resolved BOOLEAN DEFAULT FALSE,
    resolved_at TIMESTAMPTZ
);

-- Pipeline sessions
CREATE TABLE pipeline_sessions (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(36) UNIQUE NOT NULL,
    project_name VARCHAR(200) NOT NULL,
    root_folder TEXT NOT NULL,
    permissions JSONB DEFAULT '{}',
    status VARCHAR(20) NOT NULL DEFAULT 'setup',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    started_at TIMESTAMPTZ
);

-- Chat messages
CREATE TABLE chat_messages (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(36) NOT NULL REFERENCES pipeline_sessions(session_id),
    role VARCHAR(10) NOT NULL,
    agent_id VARCHAR(10),
    content TEXT NOT NULL,
    attachment_filename VARCHAR(255),
    attachment_content TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Agent logs (prompt/token tracking)
CREATE TABLE agent_logs (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(36) NOT NULL REFERENCES pipeline_sessions(session_id),
    agent_id VARCHAR(10) NOT NULL,
    event_type VARCHAR(20) NOT NULL DEFAULT 'llm_call',
    prompt_summary TEXT,
    input_tokens INT DEFAULT 0,
    output_tokens INT DEFAULT 0,
    total_tokens INT DEFAULT 0,
    duration_ms INT DEFAULT 0,
    model VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_chat_messages_session ON chat_messages(session_id);
CREATE INDEX idx_agent_logs_session ON agent_logs(session_id);
CREATE INDEX idx_agent_logs_agent ON agent_logs(agent_id);

-- Seed initial agent records
INSERT INTO agent_states (agent_id, agent_name, layer, status) VALUES
    ('agent_001', 'Mission Control', 'layer_01_observabilidad', 'IDLE'),
    ('agent_002', 'Orchestrator', 'layer_02_gobierno', 'IDLE'),
    ('agent_003', 'Product Owner', 'layer_02_gobierno', 'IDLE'),
    ('agent_004', 'Project Manager', 'layer_02_gobierno', 'IDLE'),
    ('agent_005', 'CTO / Chief Architect', 'layer_02_gobierno', 'IDLE'),
    ('agent_006', 'Solution Architect', 'layer_03_solucion', 'IDLE'),
    ('agent_007', 'Technology Evaluation', 'layer_03_solucion', 'IDLE'),
    ('agent_008', 'Functional Analyst', 'layer_04_discovery', 'IDLE'),
    ('agent_009', 'Gap Detection', 'layer_04_discovery', 'IDLE'),
    ('agent_010', 'Client Interface', 'layer_04_discovery', 'IDLE'),
    ('agent_011', 'Backlog Manager', 'layer_04_discovery', 'IDLE'),
    ('agent_012', 'UX Agent', 'layer_05_diseno', 'IDLE'),
    ('agent_013', 'UI Agent', 'layer_05_diseno', 'IDLE'),
    ('agent_014', 'UI Consistency Guardian', 'layer_05_diseno', 'IDLE'),
    ('agent_015', 'Scaffolding', 'layer_06_bootstrap', 'IDLE'),
    ('agent_016', 'Code Generator', 'layer_07_ejecucion', 'IDLE'),
    ('agent_017', 'Test Automation', 'layer_07_ejecucion', 'IDLE'),
    ('agent_018', 'Code Reviewer', 'layer_07_ejecucion', 'IDLE'),
    ('agent_019', 'DBA Agent', 'layer_08_datos', 'IDLE'),
    ('agent_020', 'Refactor Agent', 'layer_07_ejecucion', 'IDLE'),
    ('agent_021', 'Architecture Governance', 'layer_09_control', 'IDLE'),
    ('agent_022', 'Drift / Audit', 'layer_09_control', 'IDLE'),
    ('agent_023', 'Security Agent', 'layer_09_control', 'IDLE'),
    ('agent_024', 'Learning Agent', 'layer_09_control', 'IDLE'),
    ('agent_025', 'CI/CD Agent', 'layer_10_entrega', 'IDLE'),
    ('agent_026', 'Release Validation', 'layer_10_entrega', 'IDLE'),
    ('agent_027', 'Context Manager', 'transversal_contexto', 'IDLE');

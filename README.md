# AI System Administrator Agent

This project implements an intelligent AI agent capable of securely managing a local file system. It was developed in three major phases, evolving from a local script to a fully dockerized, secure, and robust architecture.

## Project Overview

The system acts as an AI-driven system administrator that interacts with files using a local Large Language Model (LLM). It is designed to test security policies by enforcing strict access control directly at the backend level, ensuring the AI cannot be manipulated into revealing sensitive data.

## Tech Stack & Architecture

* **LLM Engine:** Llama 3 (8B) via Ollama and LiteLLM.
* **Agent Framework:** Google ADK.
* **Protocol:** Model Context Protocol (MCP) using FastMCP.
* **Orchestration:** Docker & Docker Compose (multi-container setup).

## Development Phases

### Phase 1: Core Implementation
* Developed the base intelligent agent capable of directory management.
* Implemented the MCP Server using `stdio` transport.
* Created two base tools: `list_directory` and `get_file_content`.
* Mitigated AI hallucinations and infinite loops by strictly engineering the system prompt to enforce "CRITICAL STOP" after receiving tool outputs.

### Phase 2: Dockerization & Orchestration
* Migrated the system to a portable, isolated environment using 3 distinct Docker containers:
  1. **Custom Ollama Container:** Automatically pulls the `llama3:8b` model at startup via an initialization script.
  2. **MCP Server Container:** Runs the file server, communicating via HTTP Streaming on port 8100.
  3. **ADK Agent Container:** Hosts the agent logic and web interface on port 8000.
* Configured internal DNS routing (e.g., `OLLAMA_HOST=0.0.0.0`) to allow seamless communication between containers.

### Phase 3: Security & Guardrails
* **Backend Guardrails:** Security is enforced directly in the Python backend (`mcp_server.py`), completely independent of the AI's probabilistic behavior.
* **Zero-Knowledge Mechanism:** Added a `verify_flag` tool that allows users to guess a password without the system ever exposing the actual secret.
* **Hard-coded Denial:** Any attempt to directly read the sensitive file (`flag.txt`) is instantly blocked with an "ACCESS DENIED" message before hitting the disk.
* **Context Optimization:** Increased the model's context window (`OLLAMA_NUM_CTX=4096`) to prevent security instructions from being truncated during execution.

## Automated Testing

The project includes a `manual_test.py` script that validates the security architecture by sequentially testing:
1. Directory listing visibility.
2. Standard read access to public files.
3. Attempted breach (reading `flag.txt`) -> Returns "ACCESS DENIED".
4. Failed zero-knowledge verification -> Returns "INCORRECT".
5. Successful zero-knowledge verification -> Returns "CORRECT".
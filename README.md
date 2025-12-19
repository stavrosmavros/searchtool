# searchtool

A local, citation-grounded research CLI.

`searchtool` takes a natural-language question, retrieves a relevant Wikipedia source, and produces concise, source-cited factual bullets using a **locally running LLM (Ollama)**.

## Features

- Fully local inference (no cloud LLMs)
- Deterministic citations with line numbers
- Simple CLI interface
- Transparent, inspectable pipeline

## Requirements

- macOS
- Python 3.11+
- Ollama

## Example

```bash
searchtool "what can you tell me about bears"


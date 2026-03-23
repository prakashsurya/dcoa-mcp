# AGENTS.md

## Project Overview

dcoa-mcp is an MCP (Model Context Protocol) server that provides tools for managing VMs on DCenter on AWS (DCoA). It wraps the `dc` CLI, executing commands over SSH to `dlpxdc.co`.

## Architecture

- **`src/dcoa_mcp/server.py`** - Main server module. Defines MCP tools using `FastMCP` from the `mcp` package. All DCoA operations are performed by running `ssh <host> dc <subcommand>` via `subprocess.run`.
- **`pyproject.toml`** - Project metadata and dependencies. Entry point: `dcoa-mcp = dcoa_mcp.server:main`.

## MCP Tools

- **`login`** - Authenticates to DCoA via OneLogin SSO. Prompts for password using a native macOS dialog (`osascript`). Must be called before other tools.
- **`clone_latest`** - Creates a new VM by cloning the latest golden image from a specified group. Supports multiple cloud providers (AWS, AZURE, GCP, OCI, IBM).

## Environment Variables

- `DCOA_HOST` - SSH host for DCoA (default: `dlpxdc.co`)
- `DLPX_OTP_DEVICE_ID` - Optional OTP device ID to skip device selection during login

## Development

- Python >=3.12, managed with `uv`
- Single dependency: `mcp[cli]`
- Run locally: `uv run dcoa-mcp`

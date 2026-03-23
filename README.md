# dcoa-mcp

An MCP (Model Context Protocol) server for managing VMs on DCenter on AWS (DCoA).

## Tools

- **login** - Authenticate to DCoA via OneLogin SSO
- **clone_latest** - Create a new VM by cloning the latest golden image from a group

## Setup

Requires Python >=3.12 and [uv](https://github.com/astral-sh/uv).

1. Copy `.mcp.json.example` to `.mcp.json` and update with your paths and credentials
2. Run `uv run dcoa-mcp` to start the server

## Configuration

| Environment Variable | Description | Default |
|---|---|---|
| `DCOA_HOST` | SSH host for DCoA | `dlpxdc.co` |
| `DLPX_DC_USER` | OneLogin username | — |
| `DLPX_OTP_DEVICE_ID` | OTP device ID (skips device selection) | — |

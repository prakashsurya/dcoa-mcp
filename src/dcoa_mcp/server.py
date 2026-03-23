import os
import subprocess

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("dcoa")

DEFAULT_HOST = "dlpxdc.co"


def _get_host():
    return os.environ.get("DCOA_HOST", DEFAULT_HOST)


def _ssh_cmd(*dc_args, batch_mode=True):
    host = _get_host()
    cmd = ["ssh"]
    if batch_mode:
        cmd.extend(["-o", "BatchMode=yes"])
    cmd.append(host)
    cmd.extend(["dc", *dc_args])
    return cmd


def _prompt_secret(title: str, message: str) -> str:
    """Show a native macOS secure input dialog and return the entered text."""
    script = (
        f'display dialog "{message}" with title "{title}" '
        f'default answer "" with hidden answer'
    )
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if result.returncode != 0:
        raise ValueError("Dialog was cancelled or failed.")
    # osascript returns "button returned:OK, text returned:<value>"
    return result.stdout.strip().split("text returned:")[-1]


@mcp.tool()
def login(username: str, otp_code: str) -> str:
    """
    Authenticate to DCenter on AWS via OneLogin SSO.

    Must be called before other dc commands. A secure macOS dialog will
    prompt for the password.

    Args:
        username: OneLogin username (e.g. first.last@delphix.com).
        otp_code: One-time password from authenticator app.
    """
    try:
        password = _prompt_secret(
            "DCoA Login", "Enter your OneLogin password:"
        )
    except (ValueError, subprocess.TimeoutExpired):
        return "Error: Password prompt was cancelled or timed out."

    cmd = _ssh_cmd("login", "--username", username, batch_mode=False)

    # Set OTP device ID if configured to skip device selection prompt
    env = os.environ.copy()
    otp_device_id = os.environ.get("DLPX_OTP_DEVICE_ID")
    if otp_device_id:
        env["DLPX_OTP_DEVICE_ID"] = otp_device_id

    try:
        result = subprocess.run(
            cmd,
            input=f"{password}\n{otp_code}\n",
            capture_output=True,
            text=True,
            timeout=60,
            env=env,
        )
        output = ""
        if result.stdout:
            output += result.stdout
        if result.stderr:
            output += "\n[stderr]\n" + result.stderr
        if result.returncode != 0:
            return f"Login failed (exit code {result.returncode}).\n{output}".strip()
        return output.strip() or "Login successful."
    except subprocess.TimeoutExpired:
        return "Error: Login timed out after 60 seconds."
    except FileNotFoundError:
        return "Error: 'ssh' command not found."
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def list_groups(cloud: str = "AWS") -> str:
    """
    List available golden image groups.

    Requires a successful `login` first.

    Args:
        cloud: Cloud provider to list groups for (AWS, AZURE, GCP, OCI, IBM). Defaults to AWS.
    """
    cmd = _ssh_cmd("groups", "list", "--cloud", cloud, "-H")

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,
        )
        output = ""
        if result.stdout:
            output += result.stdout
        if result.stderr:
            output += "\n[stderr]\n" + result.stderr
        if result.returncode != 0:
            return f"Failed to list groups (exit code {result.returncode}).\n{output}".strip()
        return output.strip() or "No groups found."
    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 30 seconds."
    except FileNotFoundError:
        return "Error: 'ssh' command not found."
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def clone_latest(
    group: str,
    name: str,
    cloud: str = "AWS",
    wait: bool = True,
    wait_timeout_m: int = 60,
    size: str | None = None,
) -> str:
    """
    Create a new VM by cloning the latest golden image from a group.

    Requires a successful `login` first.

    Args:
        group: The golden image group name (e.g. "dlpx-develop").
        name: The name for the new VM.
        cloud: Cloud provider (AWS, AZURE, GCP, OCI, IBM). Defaults to AWS.
        wait: Wait for the instance to boot. Defaults to True.
        wait_timeout_m: Minutes to wait for boot timeout. Defaults to 60.
        size: Override default instance size (optional).
    """
    args = ["clone-latest"]
    if wait:
        args.append("--wait")
        args.extend(["--wait-timeout-m", str(wait_timeout_m)])
    args.extend(["--cloud", cloud])
    if size:
        args.extend(["--size", size])
    args.extend([group, name])

    cmd = _ssh_cmd(*args)
    timeout = wait_timeout_m * 60 + 120 if wait else 120

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        output = ""
        if result.stdout:
            output += result.stdout
        if result.stderr:
            output += "\n[stderr]\n" + result.stderr
        if result.returncode != 0:
            return f"Clone failed (exit code {result.returncode}).\n{output}".strip()
        return output.strip() or "Clone completed successfully."
    except subprocess.TimeoutExpired:
        return f"Error: Command timed out after {timeout} seconds."
    except FileNotFoundError:
        return "Error: 'ssh' command not found."
    except Exception as e:
        return f"Error: {e}"


def main():
    mcp.run()

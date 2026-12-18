"""Esegue comandi sulla macchina da valutare.

Due modalita':
- LocalRunner: esegue i comandi sulla macchina stessa (shell locale).
- SSHRunner: si collega a una macchina remota via SSH ed esegue li' i comandi.

Entrambi espongono lo stesso metodo run(cmd) -> (rc, stdout, stderr),
cosi' i collector non sanno (e non devono sapere) dove stanno girando.
"""
from __future__ import annotations
import shlex
import subprocess
from dataclasses import dataclass


@dataclass
class CommandResult:
    rc: int
    out: str
    err: str

    @property
    def ok(self) -> bool:
        return self.rc == 0


class LocalRunner:
    kind = "local"

    def __init__(self, timeout: int = 600):
        self.timeout = timeout

    def run(self, cmd: str) -> CommandResult:
        try:
            p = subprocess.run(
                cmd, shell=True, capture_output=True, text=True, timeout=self.timeout
            )
            return CommandResult(p.returncode, p.stdout, p.stderr)
        except subprocess.TimeoutExpired:
            return CommandResult(124, "", f"timeout dopo {self.timeout}s")
        except Exception as e:  # noqa: BLE001
            return CommandResult(1, "", str(e))

    def which(self, tool: str) -> bool:
        return self.run(f"command -v {shlex.quote(tool)}").ok

    def close(self):
        pass


class SSHRunner:
    """Richiede 'paramiko' (pip install paramiko). Import pigro: serve solo
    quando si usa davvero la modalita' remota."""
    kind = "ssh"

    def __init__(self, host: str, user: str, password: str | None = None,
                 key_filename: str | None = None, port: int = 22, timeout: int = 600):
        import paramiko  # import pigro
        self.timeout = timeout
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.client.connect(
            hostname=host, port=port, username=user,
            password=password, key_filename=key_filename, timeout=30,
        )
        self.target = f"{user}@{host}"

    def run(self, cmd: str) -> CommandResult:
        try:
            _in, out, err = self.client.exec_command(cmd, timeout=self.timeout)
            rc = out.channel.recv_exit_status()
            return CommandResult(rc, out.read().decode(errors="replace"),
                                 err.read().decode(errors="replace"))
        except Exception as e:  # noqa: BLE001
            return CommandResult(1, "", str(e))

    def which(self, tool: str) -> bool:
        return self.run(f"command -v {shlex.quote(tool)}").ok

    def close(self):
        try:
            self.client.close()
        except Exception:  # noqa: BLE001
            pass

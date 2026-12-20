import docker
from docker.errors import DockerException, NotFound
from curb.executions.base import ExecutionEnvironment
from curb.executions.models import ExecutionResult


class DockerEnvironment(ExecutionEnvironment):
    def __init__(
        self,
        user_id: str,
        image: str = "python:3.14-slim",
        memory_limit: str = "512m",
        cpu_limit: float = 1.0,
    ):
        self.client = docker.from_env()
        self.container_name = f"crisenta-{user_id}"
        self.volume_name = f"crisenta-workspace-{user_id}"
        self.image = image
        self.memory_limit = memory_limit
        self.cpu_limit = cpu_limit
        self.container = None

    def _get_container(self):
        try:
            return self.client.containers.get(self.container_name)
        except NotFound:
            return None

    def _get_or_create_volume(self):
        try:
            return self.client.volumes.get(self.volume_name)
        except NotFound:
            return self.client.volumes.create(name=self.volume_name)

    def _prepare_workspace(self):
        helper = self.client.containers.create(
        image=self.image,
        command=[
            "sh",
            "-c",
            "chown -R 1000:1000 /workspace",
        ],
        volumes={
            self.volume_name: {
                "bind": "/workspace",
                "mode": "rw",
            }
        },
        user="0:0",
    )
        try:
            helper.start()
            result = helper.wait(timeout=30)

            if result["StatusCode"] != 0:
                logs = helper.logs().decode(errors="replace")
                raise RuntimeError(
                    f"Workspace initialization failed: {logs}"
                )
        finally:
            helper.remove(force=True)

    def _create_container(self):
        self.client.images.pull(self.image)
        self._get_or_create_volume()
        self._prepare_workspace()

        self.container = self.client.containers.create(
            image=self.image,
            name=self.container_name,
            command=["sleep", "infinity"],
            working_dir="/workspace",
            volumes={
                self.volume_name: {
                    "bind": "/workspace",
                    "mode": "rw",
                }
            },
            mem_limit=self.memory_limit,
            nano_cpus=int(self.cpu_limit * 1_000_000_000),
            pids_limit=128,
            user="1000:1000",
            cap_drop=["ALL"],
            security_opt=["no-new-privileges"],
        )

    def start(self) -> None:
        self.container = self._get_container()

        if self.container is None:
            self._create_container()

        self.container.reload()

        if self.container.status != "running":
            self.container.start()

    def stop(self) -> None:
        self.container = self._get_container()

        if self.container is not None:
            self.container.reload()

            if self.container.status == "running":
                self.container.stop(timeout=10)

    def execute(
        self,
        command: str,
        cwd: str = "/workspace",
        timeout: float = 30.0,
    ) -> ExecutionResult:

        if timeout <= 0:
            raise ValueError("Timeout must be greater than zero.")

        self.start()

        try:
            result = self.container.exec_run(
                cmd=[
                    "timeout",
                    "--signal=TERM",
                    "--kill-after=2s",
                    f"{timeout}s",
                    "sh",
                    "-c",
                    command,
                ],
                workdir=cwd,
                user="1000:1000",
                demux=True,
            )

            stdout, stderr = result.output

            return ExecutionResult(
                stdout=(stdout or b"").decode(errors="replace"),
                stderr=(stderr or b"").decode(errors="replace"),
                exit_code=result.exit_code,
                timed_out=result.exit_code == 124,
            )

        except DockerException as e:
            return ExecutionResult(
                stdout="",
                stderr=str(e),
                exit_code=1,
            )

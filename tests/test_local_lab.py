import json
import subprocess
import unittest

import local_lab


class FakeDocker:
    def __init__(self, network_exists=False, image_exists=True, container=None):
        self.calls = []
        self.network_exists = network_exists
        self.image_exists = image_exists
        self.container = container

    def __call__(self, command, **kwargs):
        self.calls.append(command)

        if command[:3] == ["docker", "image", "inspect"]:
            if self.image_exists:
                return subprocess.CompletedProcess(command, 0, "[]", "")
            return subprocess.CompletedProcess(
                command, 1, "", "Error response from daemon: No such image"
            )

        if command[:3] == ["docker", "network", "inspect"]:
            if self.network_exists:
                network = {
                    "Internal": True,
                    "Labels": {local_lab.LABEL_KEY: "true"},
                }
                return subprocess.CompletedProcess(
                    command, 0, json.dumps([network]), ""
                )
            if any(call[:3] == ["docker", "network", "create"] for call in self.calls):
                network = {
                    "Internal": True,
                    "Labels": {local_lab.LABEL_KEY: "true"},
                }
                return subprocess.CompletedProcess(
                    command, 0, json.dumps([network]), ""
                )
            return subprocess.CompletedProcess(
                command,
                1,
                "",
                "Error response from daemon: network "
                + local_lab.NETWORK
                + " not found",
            )

        if command[:3] == ["docker", "network", "create"]:
            return subprocess.CompletedProcess(command, 0, "network-id", "")

        if command[:3] == ["docker", "container", "inspect"]:
            if self.container is not None:
                return subprocess.CompletedProcess(
                    command, 0, json.dumps([self.container]), ""
                )
            return subprocess.CompletedProcess(
                command, 1, "", "Error: No such container: " + local_lab.CONTAINER
            )

        if command[:2] == ["docker", "run"]:
            self.container = managed_container()
            return subprocess.CompletedProcess(command, 0, "container-id", "")

        if command[:2] == ["docker", "rm"]:
            self.container = None
            return subprocess.CompletedProcess(command, 0, local_lab.CONTAINER, "")

        if command[:2] == ["docker", "stop"]:
            self.container["State"]["Status"] = "exited"
            return subprocess.CompletedProcess(command, 0, local_lab.CONTAINER, "")

        if command[:2] == ["docker", "start"]:
            self.container["State"]["Status"] = "running"
            return subprocess.CompletedProcess(command, 0, "container-id", "")

        self.fail("Unexpected Docker command: " + repr(command))


def managed_container(state="running", managed=True):
    return {
        "Config": {
            "Image": local_lab.IMAGE,
            "Labels": {local_lab.LABEL_KEY: "true" if managed else "false"},
        },
        "HostConfig": {
            "PortBindings": {
                local_lab.PORT + "/tcp": [
                    {"HostIp": "127.0.0.1", "HostPort": local_lab.PORT}
                ]
            },
            "NetworkMode": local_lab.NETWORK,
            "Privileged": False,
            "Binds": None,
            "CapDrop": ["ALL"],
            "PidsLimit": 128,
            "SecurityOpt": ["no-new-privileges:true"],
        },
        "NetworkSettings": {"Networks": {local_lab.NETWORK: {}}},
        "State": {"Status": state},
    }


class LocalLabTests(unittest.TestCase):
    def test_start_uses_only_fixed_local_isolated_container(self):
        docker = FakeDocker()

        result = local_lab.run_local_lab("start", runner=docker)

        run_command = next(command for command in docker.calls if command[:2] == ["docker", "run"])
        self.assertIn("--network", run_command)
        self.assertIn(local_lab.NETWORK, run_command)
        self.assertIn("--internal", docker.calls[1] + docker.calls[2])
        self.assertIn("127.0.0.1:" + local_lab.PORT + ":" + local_lab.PORT, run_command)
        self.assertIn("--cap-drop", run_command)
        self.assertIn("--security-opt", run_command)
        self.assertIn(local_lab.IMAGE, run_command)
        self.assertIn(local_lab.LAB_URL, result)
        self.assertFalse(any("--volume" in command or "-v" in command for command in docker.calls))

    def test_refuses_to_use_unmanaged_or_external_network(self):
        docker = FakeDocker(network_exists=True)
        docker.network_exists = False

        def external_network_runner(command, **kwargs):
            docker.calls.append(command)
            if command[:3] == ["docker", "image", "inspect"]:
                return subprocess.CompletedProcess(command, 0, "[]", "")
            if command[:3] == ["docker", "network", "inspect"]:
                network = {"Internal": False, "Labels": {}}
                return subprocess.CompletedProcess(command, 0, json.dumps([network]), "")
            self.fail("An unsafe network must stop the operation.")

        with self.assertRaises(local_lab.LabOperationError):
            local_lab.run_local_lab("start", runner=external_network_runner)
        self.assertFalse(any(command[:2] == ["docker", "run"] for command in docker.calls))

    def test_missing_image_fails_without_pulling(self):
        docker = FakeDocker(image_exists=False)

        with self.assertRaisesRegex(local_lab.LabOperationError, "does not pull images"):
            local_lab.run_local_lab("start", runner=docker)
        self.assertEqual(len(docker.calls), 1)

    def test_reset_removes_only_managed_container_and_recreates_it(self):
        docker = FakeDocker(
            network_exists=True,
            container=managed_container(state="exited"),
        )

        result = local_lab.run_local_lab("reset", runner=docker)

        self.assertIn(["docker", "rm", "--force", local_lab.CONTAINER], docker.calls)
        run_command = next(command for command in docker.calls if command[:2] == ["docker", "run"])
        self.assertEqual(run_command[-1], local_lab.IMAGE)
        self.assertIn("reset", result)

    def test_reset_refuses_to_remove_unmanaged_container(self):
        docker = FakeDocker(
            network_exists=True,
            container=managed_container(managed=False),
        )

        with self.assertRaises(local_lab.LabOperationError):
            local_lab.run_local_lab("reset", runner=docker)

        self.assertFalse(any(command[:2] == ["docker", "rm"] for command in docker.calls))
        self.assertFalse(any(command[:2] == ["docker", "run"] for command in docker.calls))

    def test_stop_requires_managed_container_and_stops_it(self):
        docker = FakeDocker(
            network_exists=True,
            container=managed_container(),
        )

        result = local_lab.run_local_lab("stop", runner=docker)

        self.assertIn(["docker", "stop", local_lab.CONTAINER], docker.calls)
        self.assertIn("stopped", result)

    def test_rejects_unknown_operations(self):
        with self.assertRaises(ValueError):
            local_lab.run_local_lab("exec")


if __name__ == "__main__":
    unittest.main()

"""Approval-gated lifecycle management for a loopback-only training lab."""

import json
import subprocess


IMAGE = (
    "bkimminich/juice-shop@"
    "sha256:9e437b456e444ff001d1663e4f6f05c796fe02f1058dd2651d6791a15b43dfeb"
)
CONTAINER = "darkbros-juice-shop"
NETWORK = "darkbros-local-lab"
PORT = "3000"
LAB_URL = "http://127.0.0.1:3000"
LABEL_KEY = "darkbros.managed"


class LabOperationError(Exception):
    """Raised when a local lab operation cannot safely continue."""


def operation_plan(operation):
    plans = {
        "start": [
            "docker image inspect " + IMAGE,
            "docker network inspect " + NETWORK,
            "(if missing) docker network create --internal --label "
            + LABEL_KEY
            + "=true "
            + NETWORK,
            "docker container inspect " + CONTAINER,
            "(if missing) docker run --detach --name "
            + CONTAINER
            + " --label "
            + LABEL_KEY
            + "=true --network "
            + NETWORK
            + " --publish 127.0.0.1:"
            + PORT
            + ":"
            + PORT
            + " --cap-drop ALL --security-opt no-new-privileges:true "
            "--pids-limit 128 --memory 1g --cpus 1 --restart no "
            + IMAGE,
            "(if stopped) docker start " + CONTAINER,
        ],
        "status": [
            "docker container inspect " + CONTAINER,
            "(if present) docker network inspect " + NETWORK,
        ],
        "stop": [
            "docker container inspect " + CONTAINER,
            "(if present) docker network inspect " + NETWORK,
            "(if running) docker stop " + CONTAINER,
        ],
        "reset": [
            "docker image inspect " + IMAGE,
            "docker network inspect " + NETWORK,
            "(if missing) docker network create --internal --label "
            + LABEL_KEY
            + "=true "
            + NETWORK,
            "docker container inspect " + CONTAINER,
            "(if present and managed by Darkbros) docker rm --force "
            + CONTAINER,
            "docker run --detach --name "
            + CONTAINER
            + " --label "
            + LABEL_KEY
            + "=true --network "
            + NETWORK
            + " --publish 127.0.0.1:"
            + PORT
            + ":"
            + PORT
            + " --cap-drop ALL --security-opt no-new-privileges:true "
            "--pids-limit 128 --memory 1g --cpus 1 --restart no "
            + IMAGE,
        ],
    }
    if operation not in plans:
        raise ValueError("Unsupported local lab operation.")
    return plans[operation]


def _run(command, runner):
    try:
        result = runner(
            command,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except FileNotFoundError as error:
        raise LabOperationError(
            "Docker CLI was not found. Install Docker Desktop or Docker Engine "
            "and make sure the docker command is available."
        ) from error
    except subprocess.TimeoutExpired as error:
        raise LabOperationError("Docker did not respond within 30 seconds.") from error
    except OSError as error:
        raise LabOperationError("Could not run Docker: " + str(error)) from error

    if result.returncode:
        detail = (result.stderr or result.stdout or "").strip()
        if not detail:
            detail = "Docker returned exit code " + str(result.returncode) + "."
        raise LabOperationError(detail[:2000])
    return result.stdout.strip()


def _inspect_container(runner, verify_network=True):
    try:
        output = _run(["docker", "container", "inspect", CONTAINER], runner)
    except LabOperationError as error:
        message = str(error).lower()
        if "no such container" in message or "no such object" in message:
            return None
        raise

    try:
        containers = json.loads(output)
        container = containers[0]
    except (ValueError, IndexError, TypeError) as error:
        raise LabOperationError("Docker returned invalid container metadata.") from error

    if verify_network:
        _validate_network(runner)

    config = container.get("Config") or {}
    labels = config.get("Labels") or {}
    host_config = container.get("HostConfig") or {}
    port_bindings = host_config.get("PortBindings") or {}
    binding = (port_bindings.get(PORT + "/tcp") or [{}])[0]
    networks = (container.get("NetworkSettings") or {}).get("Networks") or {}
    network_names = set(networks)
    security_options = host_config.get("SecurityOpt") or []

    if (
        labels.get(LABEL_KEY) != "true"
        or config.get("Image") != IMAGE
        or host_config.get("NetworkMode") != NETWORK
        or host_config.get("Privileged")
        or host_config.get("Binds")
        or host_config.get("CapDrop") != ["ALL"]
        or host_config.get("PidsLimit") != 128
        or "no-new-privileges:true" not in security_options
        or binding.get("HostIp") != "127.0.0.1"
        or binding.get("HostPort") != PORT
        or network_names != {NETWORK}
    ):
        raise LabOperationError(
            "The named container does not match Darkbros' isolated lab settings; "
            "it was left untouched."
        )

    return container


def _ensure_image(runner):
    try:
        _run(["docker", "image", "inspect", IMAGE], runner)
    except LabOperationError as error:
        if "no such image" in str(error).lower() or "image not found" in str(error).lower():
            raise LabOperationError(
                "The local training image is missing. Obtain the official "
                + IMAGE
                + " image first; Darkbros does not pull images automatically."
            ) from error
        raise


def _check_network_metadata(output):
    try:
        networks = json.loads(output)
        network = networks[0]
    except (ValueError, IndexError, TypeError) as error:
        raise LabOperationError("Docker returned invalid network metadata.") from error

    if (
        not network.get("Internal")
        or (network.get("Labels") or {}).get(LABEL_KEY) != "true"
    ):
        raise LabOperationError(
            "The named Docker network is not Darkbros-managed and internal; "
            "it was left untouched."
        )


def _validate_network(runner):
    output = _run(["docker", "network", "inspect", NETWORK], runner)
    _check_network_metadata(output)


def _ensure_network(runner):
    try:
        output = _run(["docker", "network", "inspect", NETWORK], runner)
    except LabOperationError as error:
        message = str(error).lower()
        if "no such network" not in message and "network " + NETWORK + " not found" not in message:
            raise
        _run(
            [
                "docker",
                "network",
                "create",
                "--internal",
                "--label",
                LABEL_KEY + "=true",
                NETWORK,
            ],
            runner,
        )
        output = _run(["docker", "network", "inspect", NETWORK], runner)
    _check_network_metadata(output)


def _start_container(runner):
    _run(
        [
            "docker",
            "run",
            "--detach",
            "--name",
            CONTAINER,
            "--label",
            LABEL_KEY + "=true",
            "--network",
            NETWORK,
            "--publish",
            "127.0.0.1:" + PORT + ":" + PORT,
            "--cap-drop",
            "ALL",
            "--security-opt",
            "no-new-privileges:true",
            "--pids-limit",
            "128",
            "--memory",
            "1g",
            "--cpus",
            "1",
            "--restart",
            "no",
            IMAGE,
        ],
        runner,
    )


def run_local_lab(operation, runner=subprocess.run):
    """Run one fixed Docker lifecycle operation; never accepts commands or targets."""
    if operation not in {"start", "status", "stop", "reset"}:
        raise ValueError("Unsupported local lab operation.")

    if operation == "status":
        container = _inspect_container(runner)
        if container is None:
            return "The local training lab has not been created."
        state = (container.get("State") or {}).get("Status", "unknown")
        if state == "running":
            return "The local training lab is running at " + LAB_URL
        return "The local training lab exists but is " + state + "."

    if operation == "stop":
        container = _inspect_container(runner)
        if container is None:
            return "The local training lab is not running."
        if (container.get("State") or {}).get("Status") != "running":
            return "The local training lab is already stopped."
        _run(["docker", "stop", CONTAINER], runner)
        return "The local training lab was stopped."

    _ensure_image(runner)
    _ensure_network(runner)
    container = _inspect_container(runner, verify_network=False)

    if operation == "start":
        if container is None:
            _start_container(runner)
            return "The local training lab is running at " + LAB_URL
        if (container.get("State") or {}).get("Status") == "running":
            return "The local training lab is already running at " + LAB_URL
        _run(["docker", "start", CONTAINER], runner)
        return "The local training lab is running at " + LAB_URL

    if container is not None:
        _run(["docker", "rm", "--force", CONTAINER], runner)
    _start_container(runner)
    return (
        "The local training lab was reset and is running at "
        + LAB_URL
        + ". Its previous container data was discarded."
    )

import socket
import paramiko
import logging
import time 
import os
import threading

from database import create_database, save_attempt

logging.basicConfig(
    filename="logs/honeypot.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

paramiko.util.log_to_file(
    "logs/paramiko-debug.log",
    level="DEBUG"
)


class HoneypotSSHServer(paramiko.ServerInterface):

    def __init__(self,client_ip):
        self.client_ip = client_ip

    def check_auth_password(self, username, password):

        logging.warning(
            "SSH login attempt | IP: %s | Username: %s",
            self.client_ip,
            username
        )

        save_attempt(self.client_ip, username)

        return paramiko.AUTH_FAILED

    def get_allowed_auths(self, username):
        return "password"


# 2. Generate SSH host key
def generate_host_key():

    key_path = "server.key"

    if os.path.exists(key_path):
        host_key = paramiko.RSAKey.from_private_key_file(key_path)

    else:
        host_key = paramiko.RSAKey.generate(2048)
        host_key.write_private_key_file(key_path)

    return host_key



def start_honeypot():

    host = "127.0.0.1"
    port = 2222

    host_key = generate_host_key()

    server_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server_socket.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server_socket.bind((host, port))
    server_socket.listen(5)

    print(f"SSH Honeypot listening on {host}:{port}")

    while True:

        client_socket, client_address = server_socket.accept()

        print(f"Connection received from {client_address[0]}")

        handle_client(
            client_socket,
            client_address,
            host_key
        )



def handle_client(client_socket, client_address, host_key):

    client_ip = client_address[0]

    transport = paramiko.Transport(client_socket)
    transport.add_server_key(host_key)

    server = HoneypotSSHServer(client_ip)

    try:
        # Step 1: Start SSH negotiation
        negotiation_event = threading.Event()

        transport.start_server(
            event=negotiation_event,
            server=server
        )

        # Step 2: Wait maximum 10 seconds for negotiation
        if not negotiation_event.wait(timeout=10):
            logging.warning(
                "SSH negotiation timed out from %s",
                client_ip
            )
            return

        # Step 3: Check whether SSH connection is active
        if not transport.is_active():
            return

        # Step 4: Give the client maximum 60 seconds
        deadline = time.monotonic() + 60

        while (
            transport.is_active()
            and not transport.is_authenticated()
            and time.monotonic() < deadline
        ):
            time.sleep(0.5)

        if time.monotonic() >= deadline:
            logging.warning(
                "Authentication session timed out from %s",
                client_ip
            )

    except paramiko.SSHException:
        logging.warning(
            "SSH negotiation failed from %s",
            client_ip
        )

    finally:
        transport.close()


if __name__ == "__main__":

    create_database()

    start_honeypot()
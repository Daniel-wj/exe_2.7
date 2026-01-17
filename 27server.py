"""
Author: Daniel Waiss Jospe
Date: 17/01/2026
Description: The server takes commands and does: dir, delete, copy, execute, screenshot

"""

import logging
import socket

from funcs import dir_r, delete_e, copy_y, execute_e, send_photo, length_str, take_screenshot

MAX_PACKET = 1024
QUEUE_LEN = 1
IP = '0.0.0.0'
PORT = 8820
FAILURE = "failed"
SUCCESS = "success"
DIR_NOT = "dir does not exist"
EXE_NOT = "execute does not exist"
EXITED = "client exited"
UNKNOWN = "not a command"


def protocol_send(sock, confirmation, data):
    """
    Send response back to the client.
    :param sock: Client socket.
    :param confirmation: success/fail.
    :param data: data to send (bytes).
    :return: None
    """
    msg = confirmation.encode() + b',' + data
    final_length = length_str(msg).encode()
    final_msg = final_length + b',' + msg
    sock.sendall(final_msg)


def protocol_receive(sock):
    """
    Receive a message from the client and return (confirmation, data).
    :param sock: Client socket to read.
    :return: Tuple of (confirmation: str, data: bytes)
    """
    receive = 0
    received = b""
    while receive < 7:
        byts = sock.recv(7 - receive)
        if byts == b'':
            raise ConnectionError
        receive += len(byts)
        received += byts

    length_msg = received.decode()
    length_msg = length_msg[:-1]
    length_msg = int(length_msg)

    receive = 0
    received = b""
    while receive < length_msg:
        byts = sock.recv(length_msg - receive)
        if byts == b'':
            raise ConnectionError
        receive += len(byts)
        received += byts

    comma = received.find(b',')
    confirmation = received[:comma]
    data = received[comma + 1:]
    confirmation = confirmation.decode()

    return confirmation, data


def main():
    """
    the function connects the client to the server and returns answers according to the client's request
    :return: according to request
    """
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server_socket.bind(('0.0.0.0', 8820))
        server_socket.listen(QUEUE_LEN)
        logging.info("Server is up and waiting for clients...")

        while True:
            client_socket, client_address = server_socket.accept()
            logging.info("New client connected: " + str(client_address))

            try:
                while True:
                    client_req, data = protocol_receive(client_socket)
                    request = client_req.strip().upper()

                    if not request or request == 'EXIT':
                        protocol_send(client_socket, SUCCESS, EXITED.encode())
                        break

                    if request == 'DIR':
                        pathh = data.decode()
                        confirmation, data = dir_r(pathh)
                        response = dir_r(pathh)
                        client_socket.send(response.encode())

                    elif request == 'DELETE':
                        pathh = data.decode()
                        confirmation, data = delete_e(pathh)
                        response = delete_e(pathh)
                        client_socket.send(response.encode())

                    elif request == 'COPY':
                        path1, path2 = data.decode().split(',')
                        confirmation, data = copy_y(path1, path2)
                        data = data.encode()
                        protocol_send(client_socket, confirmation, data)

                    elif request == 'EXECUTE':
                        pathh = data.decode()
                        confirmation, data = execute_e(pathh)
                        data = data.encode()
                        protocol_send(client_socket, confirmation, data)

                    elif request == 'SEND_PHOTO':
                        confirmation, data = send_photo()
                        protocol_send(client_socket, confirmation, data)

                    elif request == 'SCREENSHOT':
                        confirmation, data = take_screenshot()
                        protocol_send(client_socket, confirmation, data)

                    else:
                        protocol_send(client_socket, FAILURE, EXITED.encode())

            except socket.error as error:
                logging.error("Socket error during conversation: " + str(error))

    except socket.error as error:
        logging.critical("Server socket error: " + str(error))
    finally:
        logging.info("Client connection closed.")
        server_socket.close()


if __name__ == "__main__":
    logging.basicConfig(filename='funcs.log', level=logging.INFO,
                        format='%(asctime)s %(name)s - %(levelname)s - %(message)s')
    logging.info('server started successfully')

    main()
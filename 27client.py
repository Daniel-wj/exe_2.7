"""
Author: Daniel Waiss Jospe
Date: 17/01/2026
Description:connects this client socket to the server and sends commands. The client gets answers according to the commands.
"""

import socket
import logging
import os


MAX_PACKET = 1024
IP = '127.0.0.1'
PORT = 8820

def length_str(msg):
    """
    :param msg: String to measure.
    :return:  length string to 6 characters.
    """
    return str(len(msg)).zfill(6)

def protocol_send(sock, confirmation, data):
    """
    Send response back to the client.
    :param sock: Client socket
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
    my_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        my_socket.connect((IP, PORT))
        logging.info("Connected")

        while True:
            request = input('Enter command (DIR, DELETE, COPY, EXECUTE, SCREENSHOT, SEND_PHOTO, EXIT): \n').strip().upper()

            my_socket.send(request.encode())

            if request == 'EXIT':
                protocol_send(my_socket, request, b'')
                response = protocol_receive(my_socket)
                print(response)
                break

            elif request == 'SEND_PHOTO':
                path = input('Enter a file path to save : \n')
                protocol_send(my_socket, request, b'')
                response, byts = protocol_receive(my_socket)
                if os.path.isdir(path):
                    save_path = os.path.join(path, "screen.jpg")
                    with open(save_path, 'wb') as f:
                        f.write(byts)

            elif request == 'DIR':
                path = input('Enter a directory path: \n')
                protocol_send(my_socket, request, path.encode())
                response = protocol_receive(my_socket)
                print(response)

            elif request == 'DELETE':
                path = input('Enter a file path to delete: \n')
                protocol_send(my_socket, request, path.encode())
                response = protocol_receive(my_socket)
                print(response)

            elif request == 'COPY':
                from_path = input('Enter path from: \n')
                to_path = input('Enter path to: \n')
                paths = f'{from_path},{to_path}'
                protocol_send(my_socket, request, paths.encode())
                response = protocol_receive(my_socket)
                print(response)

            elif request == 'EXECUTE':
                path = input('Enter an app path to open: \n')
                protocol_send(my_socket, request, path.encode())
                response = protocol_receive(my_socket)
                print(response)

            else:
                protocol_send(my_socket, request, b'')
                response = protocol_receive(my_socket)
                print(response)

    except socket.error as err:
        print('Socket error: ' + str(err))
        logging.error('received socket error ' + str(err))
    finally:
        my_socket.close()
        logging.info('Client socket closed.')
        print("Connection closed.")


if __name__ == '__main__':
    main()
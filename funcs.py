"""
Author: Daniel Waiss Jospe
Date: 17/01/2026
Description: functions
"""


import os
import logging
import glob
import shutil
import subprocess
import pyautogui


MAX_PACKET = 1024
QUEUE_LEN = 1
FAILURE = "failed"
SUCCESS = "success"
DIR_NOT = "dir does not exist"
EXE_NOT = "execute does not exist"



def dir_r(pathh):
    logging.info('path = ' + pathh)
    try:
        if '*' not in pathh and not pathh.endswith(('\\', '/')):
            pathh += '\\*'
        files_list = glob.glob(pathh)
        if not files_list:
            return "No files found or dir does not exist."
        return "\n".join(files_list)
    except Exception as errorr:
        return "Error: " + str(errorr)


def delete_e(pathh):
    logging.info('Trying to delete file: ' + pathh)
    try:
        if not os.path.exists(pathh):
            return "Error: File not found."
        os.remove(pathh)
        logging.info('File deleted: ' + pathh)
        return "File deleted."
    except PermissionError:
        return "Error: Permission denied (file might be in use)."
    except Exception as errorr:
        return "Error: " + str(errorr)


def copy_y(source, dest):
    source = source.strip()
    dest = dest.strip()
    logging.info('Trying to copy from ' + source + ' to ' + dest)
    try:
        if not os.path.exists(source):
            return "Error: Source file not found."
        shutil.copy(source, dest)
        logging.info('File copied.')
        return "File copied."
    except PermissionError:
        return "Error: Permission denied (check if file is in use or protected)."
    except Exception as errorr:
        return "Error: " + str(errorr)


def execute_e(pathh):
    logging.info('Trying to execute ' + pathh)
    try:
        if not os.path.exists(pathh):
            return "Error: program not found."
        subprocess.Popen(pathh)
        return "Program executed."
    except PermissionError:
        return "Error: Permission denied (check if file is in use or protected)."
    except Exception as errorr:
        return "Error: " + str(errorr)


def take_screenshot():
    logging.info('take screenshot.')
    try:
        image = pyautogui.screenshot()
        save_path = 'screenshot.jpg'
        image.save(save_path)
        logging.info('Screenshot saved as ' + save_path)
        return save_path
    except Exception as errorr:
        logging.error('Failed to take screenshot: ' + str(errorr))
        return "Error: Could not take screenshot."


def send_photo():
    logging.info('Send photo')
    pat_h = take_screenshot()
    try:
        if not os.path.exists(pat_h):
            return None
        with open(pat_h, 'rb') as file:
            photo_bytes = file.read()
        return photo_bytes
    except Exception as errorr:
        logging.error('Failed to send photo: ' + str(errorr))
        return "Error: Could not send photo."


def exits(client_socket):
    try:
        logging.info("Closing connection with client.")
        client_socket.send("Closing connection...".encode())
        client_socket.close()
    except Exception as errorr:
        logging.error("Error while closing socket: " + str(errorr))

def length_str(msg):
    return str(len(msg)).zfill(6)

if __name__ == "__main__":
    logging.basicConfig(filename='funcs.log', level=logging.INFO,
                        format='%(asctime)s %(name)s - %(levelname)s - %(message)s')

    # asserts for dir_r
    cont_status, cont = dir_r(r'C:\Users\USER\PycharmProjects')
    # assert ('PythonProject' in cont)

    returned = dir_r('no')
    assert returned == (FAILURE, DIR_NOT)

    # assert for copy
    copy_status, copy_msg = copy_y(r"C:\Users\USER\Downloads\stam.py", r"C:\Users\USER\PycharmProjects\PythonProject")
    assert copy_status == SUCCESS

    # asserts for take_screenshot
    image = pyautogui.screenshot()
    image.save(r'screen.jpg')
    data = open("screen.jpg", "rb").read()
    # take_screenshot now returns the file path string
    assert take_screenshot() == 'screen.jpg'

    # asserts for send screenshot
    send_status, send_data = send_photo()
    assert send_status == SUCCESS

    # assert for execute
    exec_status, exec_msg = execute_e(r"C:\\fakeKee\ ")
    assert exec_status == FAILURE and exec_msg == EXE_NOT

    # asserts for delete
    del_status1, del_msg1 = delete_e(r"C:\Users\USER\Downloads\stam.py")
    assert del_status1 == SUCCESS

    del_status2, del_msg2 = delete_e(" fake ")
    assert del_status2 == FAILURE

    logging.info('function asserts passed')
    print('asserts passed')

